"""
services/db_service.py
======================

Data-access layer for Mago-AI's patient care system.

Primary backend is **Supabase (PostgreSQL)** via the official ``supabase-py``
client. If Supabase credentials are absent (or the client fails to initialise),
the layer transparently falls back to a local **SQLite** file at
``data/mago.db`` so the app still runs end-to-end for local demos.

Both backends expose the same Python API (this module's public functions), so
the rest of the app never needs to know which one is active.

Tables: ``patients``, ``contacts``, ``checkins``, ``alerts`` (see ``schema.sql``).
"""

from __future__ import annotations

import secrets
import sqlite3
import threading
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import config
from utils.logger import get_logger

log = get_logger(__name__)

_SQLITE_PATH = Path(__file__).resolve().parent.parent / "data" / "mago.db"
_sqlite_lock = threading.Lock()


# --------------------------------------------------------------------------- #
# Backend selection
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=1)
def _supabase():
    """Return a cached Supabase client, or ``None`` if unavailable."""
    if not config.has_supabase():
        return None
    try:
        from supabase import create_client

        client = create_client(config.get_supabase_url(), config.get_supabase_key())

        # Force HTTP/1.1 on the PostgREST transport: Supabase's default HTTP/2
        # connection drops ("RemoteProtocolError / ConnectionTerminated") on
        # flaky networks and some proxies. HTTP/1.1 is far more tolerant. We
        # swap the underlying httpx client on the already-built postgrest client.
        try:
            import httpx

            client.postgrest.session = httpx.Client(
                base_url=client.postgrest.session.base_url,
                headers=client.postgrest.session.headers,
                http2=False,
                timeout=20,
            )
        except Exception as swap_exc:  # pragma: no cover - best effort
            log.warning("Could not force HTTP/1.1 (%s); continuing.", swap_exc)

        # Touch a table to confirm connectivity + schema presence.
        client.table("patients").select("id").limit(1).execute()
        log.info("Database backend: Supabase (PostgreSQL).")
        return client
    except Exception as exc:
        msg = str(exc)
        if "Could not find the table" in msg or "PGRST205" in msg:
            log.error(
                "Supabase connected but tables are missing. "
                "Run schema.sql in the Supabase SQL editor."
            )
        else:
            log.error("Supabase init failed (%s); using SQLite fallback.", msg[:160])
        return None


def _sb_execute(query_builder, retries: int = 2):
    """Run a Supabase query with a small retry on transient network errors.

    Supabase uses HTTP/2; a flaky connection can raise ``RemoteProtocolError``
    or similar mid-request. We retry a couple of times before giving up so a
    momentary blip does not crash a page.

    Args:
        query_builder: A callable returning the executed response, e.g.
            ``lambda: client.table("patients").select("*").execute()``.
        retries: Number of attempts.

    Returns:
        The query response.

    Raises:
        The last exception if every attempt fails.
    """
    import time

    last_exc: Exception | None = None
    for attempt in range(retries):
        try:
            return query_builder()
        except Exception as exc:  # noqa: BLE001 - we re-raise after retries
            last_exc = exc
            log.warning("Supabase query failed (attempt %d): %s",
                        attempt + 1, str(exc)[:120])
            time.sleep(0.6)
    raise last_exc  # type: ignore[misc]


def backend_name() -> str:
    """Return a human-readable name of the active backend."""
    return "Supabase (PostgreSQL)" if _supabase() is not None else "SQLite (local)"


def using_supabase() -> bool:
    """Return True when the Supabase backend is active."""
    return _supabase() is not None


# --------------------------------------------------------------------------- #
# SQLite fallback helpers
# --------------------------------------------------------------------------- #
def _sqlite_conn() -> sqlite3.Connection:
    """Open (and lazily initialise) the local SQLite database."""
    _SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(_SQLITE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    _sqlite_init(conn)
    return conn


def _sqlite_init(conn: sqlite3.Connection) -> None:
    """Create the SQLite tables if they do not yet exist."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            pin TEXT NOT NULL,
            age INTEGER,
            division TEXT,
            district TEXT,
            upazila TEXT,
            place TEXT,
            pregnancy_week INTEGER DEFAULT 1,
            blood_group TEXT,
            history TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            relation TEXT,
            phone TEXT,
            email TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
            pregnancy_week INTEGER,
            systolic INTEGER,
            diastolic INTEGER,
            glucose REAL,
            weight_gain REAL,
            fetal_movements INTEGER,
            symptoms TEXT,
            risk_level TEXT,
            note TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
            reason TEXT,
            message TEXT,
            sent_to TEXT,
            delivered INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            blood_type TEXT NOT NULL,
            phone TEXT NOT NULL,
            district TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
            kind TEXT,
            icon TEXT,
            detail TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        """
    )
    conn.commit()


def _sqlite_rows(cursor: sqlite3.Cursor) -> List[Dict[str, Any]]:
    """Convert a SQLite cursor's rows to a list of dicts."""
    return [dict(row) for row in cursor.fetchall()]


# --------------------------------------------------------------------------- #
# Patient code generation
# --------------------------------------------------------------------------- #
def _new_code() -> str:
    """Generate a short, friendly patient code like ``MAGO-4821``."""
    return f"MAGO-{secrets.randbelow(9000) + 1000}"


# --------------------------------------------------------------------------- #
# Public API — patients
# --------------------------------------------------------------------------- #
def phone_exists(phone: str) -> bool:
    """Return True if a patient with this phone is already registered."""
    return get_patient_by_phone(phone) is not None


def create_patient(data: Dict[str, Any], contacts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create a patient record plus their family contacts.

    Args:
        data: Patient fields (name, phone, pin, age, division, district,
            pregnancy_week, blood_group, history).
        contacts: List of contact dicts (name, relation, phone, email).

    Returns:
        The created patient record (including its ``id`` and ``code``).

    Raises:
        ValueError: If the phone number is already registered.
    """
    if phone_exists(data["phone"]):
        raise ValueError("phone_exists")

    record = {**data, "code": _new_code()}
    client = _supabase()

    if client is not None:
        res = _sb_execute(
            lambda: client.table("patients").insert(record).execute()
        )
        patient = res.data[0]
        for c in contacts:
            if c.get("name"):
                client.table("contacts").insert(
                    {**c, "patient_id": patient["id"]}
                ).execute()
        return patient

    # SQLite path
    with _sqlite_lock:
        conn = _sqlite_conn()
        cur = conn.execute(
            """INSERT INTO patients
               (code, name, phone, pin, age, division, district, upazila, place,
                pregnancy_week, blood_group, history)
               VALUES (:code, :name, :phone, :pin, :age, :division, :district,
                       :upazila, :place, :pregnancy_week, :blood_group, :history)""",
            {
                "age": None, "division": None, "district": None,
                "upazila": None, "place": None,
                "pregnancy_week": 1, "blood_group": None, "history": None,
                **record,
            },
        )
        pid = cur.lastrowid
        for c in contacts:
            if c.get("name"):
                conn.execute(
                    """INSERT INTO contacts (patient_id, name, relation, phone, email)
                       VALUES (?, ?, ?, ?, ?)""",
                    (pid, c.get("name"), c.get("relation"), c.get("phone"),
                     c.get("email")),
                )
        conn.commit()
        row = conn.execute("SELECT * FROM patients WHERE id = ?", (pid,)).fetchone()
        conn.close()
        return dict(row)


def get_patient_by_phone(phone: str) -> Optional[Dict[str, Any]]:
    """Look up a single patient by phone number."""
    client = _supabase()
    if client is not None:
        res = _sb_execute(
            lambda: client.table("patients").select("*")
            .eq("phone", phone).limit(1).execute()
        )
        return res.data[0] if res.data else None

    with _sqlite_lock:
        conn = _sqlite_conn()
        row = conn.execute(
            "SELECT * FROM patients WHERE phone = ?", (phone,)
        ).fetchone()
        conn.close()
        return dict(row) if row else None


def authenticate(phone: str, pin: str) -> Optional[Dict[str, Any]]:
    """Return the patient record if phone + PIN match, else ``None``."""
    patient = get_patient_by_phone(phone)
    if patient and str(patient.get("pin")) == str(pin):
        return patient
    return None


def verify_identity(phone: str, name: str, district: str) -> Optional[Dict[str, Any]]:
    """Verify a patient's identity for PIN recovery.

    Matches on phone plus a case-insensitive name and district. Used by the
    "Forgot PIN" flow so a mother who forgot her PIN can prove who she is
    without a password.

    Args:
        phone: Registered phone number.
        name: Registered full name.
        district: Registered district.

    Returns:
        The patient record if all three match, otherwise ``None``.
    """
    patient = get_patient_by_phone(phone)
    if not patient:
        return None
    name_ok = (patient.get("name") or "").strip().lower() == name.strip().lower()
    dist_ok = (patient.get("district") or "").strip().lower() == district.strip().lower()
    return patient if (name_ok and dist_ok) else None


def reset_pin(patient_id: int, new_pin: str) -> None:
    """Set a new PIN for a patient (used after identity verification)."""
    update_patient(patient_id, {"pin": str(new_pin).strip()})


def update_patient(patient_id: int, fields: Dict[str, Any]) -> None:
    """Update mutable patient fields (e.g. pregnancy_week)."""
    client = _supabase()
    if client is not None:
        client.table("patients").update(fields).eq("id", patient_id).execute()
        return

    with _sqlite_lock:
        conn = _sqlite_conn()
        sets = ", ".join(f"{k} = ?" for k in fields)
        conn.execute(
            f"UPDATE patients SET {sets} WHERE id = ?",
            (*fields.values(), patient_id),
        )
        conn.commit()
        conn.close()


def list_patients() -> List[Dict[str, Any]]:
    """Return all patients (newest first) — used by the admin dashboard."""
    client = _supabase()
    if client is not None:
        res = _sb_execute(
            lambda: client.table("patients").select("*")
            .order("created_at", desc=True).execute()
        )
        return res.data or []

    with _sqlite_lock:
        conn = _sqlite_conn()
        rows = _sqlite_rows(
            conn.execute("SELECT * FROM patients ORDER BY created_at DESC")
        )
        conn.close()
        return rows


# --------------------------------------------------------------------------- #
# Public API — contacts
# --------------------------------------------------------------------------- #
def get_contacts(patient_id: int) -> List[Dict[str, Any]]:
    """Return all family/emergency contacts for a patient."""
    client = _supabase()
    if client is not None:
        res = _sb_execute(
            lambda: client.table("contacts").select("*")
            .eq("patient_id", patient_id).execute()
        )
        return res.data or []

    with _sqlite_lock:
        conn = _sqlite_conn()
        rows = _sqlite_rows(
            conn.execute("SELECT * FROM contacts WHERE patient_id = ?", (patient_id,))
        )
        conn.close()
        return rows


def set_contacts(patient_id: int, contacts: List[Dict[str, Any]]) -> None:
    """Replace a patient's family contacts with a new list.

    Deletes the patient's existing contacts and inserts the provided ones. This
    makes the edit form a simple "current state wins" operation (add / edit /
    remove all in one save).

    Args:
        patient_id: The patient's id.
        contacts: List of ``{name, relation, phone, email}`` dicts. Entries
            without a name are skipped.
    """
    clean = [
        {
            "patient_id": patient_id,
            "name": c.get("name", "").strip(),
            "relation": c.get("relation", "").strip(),
            "phone": c.get("phone", "").strip(),
            "email": c.get("email", "").strip(),
        }
        for c in contacts
        if c.get("name", "").strip()
    ]

    client = _supabase()
    if client is not None:
        _sb_execute(
            lambda: client.table("contacts").delete()
            .eq("patient_id", patient_id).execute()
        )
        if clean:
            _sb_execute(lambda: client.table("contacts").insert(clean).execute())
        return

    with _sqlite_lock:
        conn = _sqlite_conn()
        conn.execute("DELETE FROM contacts WHERE patient_id = ?", (patient_id,))
        for c in clean:
            conn.execute(
                """INSERT INTO contacts (patient_id, name, relation, phone, email)
                   VALUES (?, ?, ?, ?, ?)""",
                (patient_id, c["name"], c["relation"], c["phone"], c["email"]),
            )
        conn.commit()
        conn.close()


# --------------------------------------------------------------------------- #
# Public API — check-ins
# --------------------------------------------------------------------------- #
def add_checkin(patient_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    """Insert a check-in (vitals/symptoms/risk) for a patient."""
    record = {"patient_id": patient_id, **data}
    client = _supabase()
    if client is not None:
        res = client.table("checkins").insert(record).execute()
        return res.data[0]

    with _sqlite_lock:
        conn = _sqlite_conn()
        cols = ", ".join(record.keys())
        ph = ", ".join("?" for _ in record)
        cur = conn.execute(
            f"INSERT INTO checkins ({cols}) VALUES ({ph})", tuple(record.values())
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM checkins WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        conn.close()
        return dict(row)


def get_checkins(patient_id: int) -> List[Dict[str, Any]]:
    """Return a patient's check-ins, oldest first (for trend charts)."""
    client = _supabase()
    if client is not None:
        res = _sb_execute(
            lambda: client.table("checkins").select("*")
            .eq("patient_id", patient_id)
            .order("created_at", desc=False).execute()
        )
        return res.data or []

    with _sqlite_lock:
        conn = _sqlite_conn()
        rows = _sqlite_rows(
            conn.execute(
                "SELECT * FROM checkins WHERE patient_id = ? ORDER BY created_at ASC",
                (patient_id,),
            )
        )
        conn.close()
        return rows


# --------------------------------------------------------------------------- #
# Public API — alerts
# --------------------------------------------------------------------------- #
def add_alert(
    patient_id: int, reason: str, message: str, sent_to: str, delivered: bool
) -> None:
    """Log an emergency alert that was raised for a patient."""
    record = {
        "patient_id": patient_id,
        "reason": reason,
        "message": message,
        "sent_to": sent_to,
        "delivered": delivered,
    }
    client = _supabase()
    if client is not None:
        client.table("alerts").insert(record).execute()
        return

    with _sqlite_lock:
        conn = _sqlite_conn()
        conn.execute(
            """INSERT INTO alerts (patient_id, reason, message, sent_to, delivered)
               VALUES (?, ?, ?, ?, ?)""",
            (patient_id, reason, message, sent_to, int(delivered)),
        )
        conn.commit()
        conn.close()


def list_alerts() -> List[Dict[str, Any]]:
    """Return all alerts (newest first) — used by the admin dashboard."""
    client = _supabase()
    if client is not None:
        res = _sb_execute(
            lambda: client.table("alerts").select("*")
            .order("created_at", desc=True).execute()
        )
        return res.data or []

    with _sqlite_lock:
        conn = _sqlite_conn()
        rows = _sqlite_rows(
            conn.execute("SELECT * FROM alerts ORDER BY created_at DESC")
        )
        conn.close()
        return rows


# --------------------------------------------------------------------------- #
# Public API — blood donors
# --------------------------------------------------------------------------- #
def add_donor(name: str, blood_type: str, phone: str, district: str) -> Dict[str, Any]:
    """Register a blood donor.

    Args:
        name: Donor's name.
        blood_type: Blood group (e.g. ``"O+"``).
        phone: Contact phone number.
        district: Donor's district.

    Returns:
        The created donor record.
    """
    record = {
        "name": name, "blood_type": blood_type,
        "phone": phone, "district": district,
    }
    client = _supabase()
    if client is not None:
        res = _sb_execute(lambda: client.table("donors").insert(record).execute())
        return res.data[0]

    with _sqlite_lock:
        conn = _sqlite_conn()
        cur = conn.execute(
            """INSERT INTO donors (name, blood_type, phone, district)
               VALUES (?, ?, ?, ?)""",
            (name, blood_type, phone, district),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM donors WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        conn.close()
        return dict(row)


def search_donors(
    blood_type: str | None = None, district: str | None = None
) -> List[Dict[str, Any]]:
    """Search donors, optionally filtered by blood type and/or district.

    Args:
        blood_type: Blood group filter, or ``None`` for any.
        district: District filter, or ``None`` for any.

    Returns:
        Matching donor records (newest first).
    """
    client = _supabase()
    if client is not None:
        def _q():
            q = client.table("donors").select("*")
            if blood_type:
                q = q.eq("blood_type", blood_type)
            if district:
                q = q.eq("district", district)
            return q.order("created_at", desc=True).execute()

        res = _sb_execute(_q)
        return res.data or []

    with _sqlite_lock:
        conn = _sqlite_conn()
        sql = "SELECT * FROM donors WHERE 1=1"
        params: list = []
        if blood_type:
            sql += " AND blood_type = ?"
            params.append(blood_type)
        if district:
            sql += " AND district = ?"
            params.append(district)
        sql += " ORDER BY created_at DESC"
        rows = _sqlite_rows(conn.execute(sql, tuple(params)))
        conn.close()
        return rows


def count_donors() -> int:
    """Return the total number of registered donors (for the admin KPIs)."""
    try:
        client = _supabase()
        if client is not None:
            res = _sb_execute(
                lambda: client.table("donors").select("id").execute()
            )
            return len(res.data or [])
        with _sqlite_lock:
            conn = _sqlite_conn()
            n = conn.execute("SELECT COUNT(*) FROM donors").fetchone()[0]
            conn.close()
            return int(n)
    except Exception:
        return 0


# --------------------------------------------------------------------------- #
# Public API — patient health timeline events
# --------------------------------------------------------------------------- #
def add_event(patient_id: int, kind: str, icon: str, detail: str) -> None:
    """Append an event to a patient's chronological health timeline.

    Args:
        patient_id: The patient's id.
        kind: Event category (``register``, ``checkin``, ``risk``, ``referral``,
            ``ai``, ``summary``, ``improved`` …).
        icon: A short emoji shown beside the event.
        detail: Human-readable description.
    """
    record = {
        "patient_id": patient_id, "kind": kind,
        "icon": icon, "detail": detail,
    }
    try:
        client = _supabase()
        if client is not None:
            _sb_execute(lambda: client.table("events").insert(record).execute())
            return
        with _sqlite_lock:
            conn = _sqlite_conn()
            conn.execute(
                """INSERT INTO events (patient_id, kind, icon, detail)
                   VALUES (?, ?, ?, ?)""",
                (patient_id, kind, icon, detail),
            )
            conn.commit()
            conn.close()
    except Exception as exc:  # timeline is best-effort; never break the flow
        log.warning("Could not log timeline event: %s", exc)


def get_events(patient_id: int) -> List[Dict[str, Any]]:
    """Return a patient's timeline events (oldest first)."""
    try:
        client = _supabase()
        if client is not None:
            res = _sb_execute(
                lambda: client.table("events").select("*")
                .eq("patient_id", patient_id)
                .order("created_at", desc=False).execute()
            )
            return res.data or []
        with _sqlite_lock:
            conn = _sqlite_conn()
            rows = _sqlite_rows(
                conn.execute(
                    "SELECT * FROM events WHERE patient_id = ? "
                    "ORDER BY created_at ASC",
                    (patient_id,),
                )
            )
            conn.close()
            return rows
    except Exception as exc:
        log.warning("Could not load timeline events: %s", exc)
        return []
