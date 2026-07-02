"""
referral_data.py
================

Complete Bangladesh healthcare referral directory for Mago Referral.

Structure::

    DIVISIONS = ["Dhaka", "Chattogram", ...]                 # 8 divisions
    DISTRICTS = { division: [ {en, bn, division}, ... ] }     # 64 districts
    HOSPITALS = { district_en: [ {name, name_bn, type, upazila,
                                  upazila_bn, phone}, ... ] }

Each of the 64 districts lists multiple facilities (district / medical-college
hospital + upazila health complexes). Phone numbers are illustrative dummy
values for this MVP.

Helper API:
    * ``districts_for(division)``      -> list of district dicts
    * ``all_district_names()``         -> flat list of English district names
    * ``hospitals_for(district)``      -> list of facility dicts
    * ``division_of(district)``        -> the division a district belongs to
    * ``suggest_nearest(district, place)`` -> best-match facility for a place
"""

from __future__ import annotations

from typing import Dict, List, Optional

# --------------------------------------------------------------------------- #
# Divisions (8)
# --------------------------------------------------------------------------- #
DIVISIONS: List[str] = [
    "Dhaka", "Chattogram", "Rajshahi", "Khulna",
    "Sylhet", "Barishal", "Rangpur", "Mymensingh",
]

DIVISION_BN: Dict[str, str] = {
    "Dhaka": "ঢাকা", "Chattogram": "চট্টগ্রাম", "Rajshahi": "রাজশাহী",
    "Khulna": "খুলনা", "Sylhet": "সিলেট", "Barishal": "বরিশাল",
    "Rangpur": "রংপুর", "Mymensingh": "ময়মনসিংহ",
}


def _d(en: str, bn: str, division: str) -> Dict[str, str]:
    """Build a district entry."""
    return {"en": en, "bn": bn, "division": division}


# --------------------------------------------------------------------------- #
# 64 districts grouped by division
# --------------------------------------------------------------------------- #
DISTRICTS: Dict[str, List[Dict[str, str]]] = {
    "Dhaka": [
        _d("Dhaka", "ঢাকা", "Dhaka"),
        _d("Gazipur", "গাজীপুর", "Dhaka"),
        _d("Narayanganj", "নারায়ণগঞ্জ", "Dhaka"),
        _d("Tangail", "টাঙ্গাইল", "Dhaka"),
        _d("Kishoreganj", "কিশোরগঞ্জ", "Dhaka"),
        _d("Manikganj", "মানিকগঞ্জ", "Dhaka"),
        _d("Munshiganj", "মুন্সিগঞ্জ", "Dhaka"),
        _d("Narsingdi", "নরসিংদী", "Dhaka"),
        _d("Faridpur", "ফরিদপুর", "Dhaka"),
        _d("Gopalganj", "গোপালগঞ্জ", "Dhaka"),
        _d("Madaripur", "মাদারীপুর", "Dhaka"),
        _d("Rajbari", "রাজবাড়ী", "Dhaka"),
        _d("Shariatpur", "শরীয়তপুর", "Dhaka"),
    ],
    "Chattogram": [
        _d("Chattogram", "চট্টগ্রাম", "Chattogram"),
        _d("Cox's Bazar", "কক্সবাজার", "Chattogram"),
        _d("Cumilla", "কুমিল্লা", "Chattogram"),
        _d("Brahmanbaria", "ব্রাহ্মণবাড়িয়া", "Chattogram"),
        _d("Chandpur", "চাঁদপুর", "Chattogram"),
        _d("Feni", "ফেনী", "Chattogram"),
        _d("Lakshmipur", "লক্ষ্মীপুর", "Chattogram"),
        _d("Noakhali", "নোয়াখালী", "Chattogram"),
        _d("Khagrachhari", "খাগড়াছড়ি", "Chattogram"),
        _d("Rangamati", "রাঙ্গামাটি", "Chattogram"),
        _d("Bandarban", "বান্দরবান", "Chattogram"),
    ],
    "Rajshahi": [
        _d("Rajshahi", "রাজশাহী", "Rajshahi"),
        _d("Bogura", "বগুড়া", "Rajshahi"),
        _d("Pabna", "পাবনা", "Rajshahi"),
        _d("Sirajganj", "সিরাজগঞ্জ", "Rajshahi"),
        _d("Natore", "নাটোর", "Rajshahi"),
        _d("Naogaon", "নওগাঁ", "Rajshahi"),
        _d("Joypurhat", "জয়পুরহাট", "Rajshahi"),
        _d("Chapainawabganj", "চাঁপাইনবাবগঞ্জ", "Rajshahi"),
    ],
    "Khulna": [
        _d("Khulna", "খুলনা", "Khulna"),
        _d("Jashore", "যশোর", "Khulna"),
        _d("Satkhira", "সাতক্ষীরা", "Khulna"),
        _d("Bagerhat", "বাগেরহাট", "Khulna"),
        _d("Jhenaidah", "ঝিনাইদহ", "Khulna"),
        _d("Magura", "মাগুরা", "Khulna"),
        _d("Narail", "নড়াইল", "Khulna"),
        _d("Kushtia", "কুষ্টিয়া", "Khulna"),
        _d("Chuadanga", "চুয়াডাঙ্গা", "Khulna"),
        _d("Meherpur", "মেহেরপুর", "Khulna"),
    ],
    "Sylhet": [
        _d("Sylhet", "সিলেট", "Sylhet"),
        _d("Moulvibazar", "মৌলভীবাজার", "Sylhet"),
        _d("Habiganj", "হবিগঞ্জ", "Sylhet"),
        _d("Sunamganj", "সুনামগঞ্জ", "Sylhet"),
    ],
    "Barishal": [
        _d("Barishal", "বরিশাল", "Barishal"),
        _d("Patuakhali", "পটুয়াখালী", "Barishal"),
        _d("Bhola", "ভোলা", "Barishal"),
        _d("Pirojpur", "পিরোজপুর", "Barishal"),
        _d("Barguna", "বরগুনা", "Barishal"),
        _d("Jhalokati", "ঝালকাঠি", "Barishal"),
    ],
    "Rangpur": [
        _d("Rangpur", "রংপুর", "Rangpur"),
        _d("Dinajpur", "দিনাজপুর", "Rangpur"),
        _d("Gaibandha", "গাইবান্ধা", "Rangpur"),
        _d("Kurigram", "কুড়িগ্রাম", "Rangpur"),
        _d("Lalmonirhat", "লালমনিরহাট", "Rangpur"),
        _d("Nilphamari", "নীলফামারী", "Rangpur"),
        _d("Panchagarh", "পঞ্চগড়", "Rangpur"),
        _d("Thakurgaon", "ঠাকুরগাঁও", "Rangpur"),
    ],
    "Mymensingh": [
        _d("Mymensingh", "ময়মনসিংহ", "Mymensingh"),
        _d("Jamalpur", "জামালপুর", "Mymensingh"),
        _d("Netrokona", "নেত্রকোনা", "Mymensingh"),
        _d("Sherpur", "শেরপুর", "Mymensingh"),
    ],
}


def _h(name: str, name_bn: str, htype: str, upazila: str, upazila_bn: str,
       phone: str) -> Dict[str, str]:
    """Build a hospital/facility entry."""
    return {
        "name": name, "name_bn": name_bn, "type": htype,
        "upazila": upazila, "upazila_bn": upazila_bn, "phone": phone,
    }


# Facility types (for display / filtering).
TYPE_MEDICAL = "Medical College Hospital"
TYPE_DISTRICT = "District / Sadar Hospital"
TYPE_UPAZILA = "Upazila Health Complex"


# --------------------------------------------------------------------------- #
# Hospitals per district.  Keyed by English district name.
# Every district lists a main hospital + 1–2 upazila complexes.
# Phone numbers are illustrative.
# --------------------------------------------------------------------------- #
HOSPITALS: Dict[str, List[Dict[str, str]]] = {
    # ---- Dhaka division ----
    "Dhaka": [
        _h("Dhaka Medical College Hospital", "ঢাকা মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Ramna", "রমনা", "+880-2-55165088"),
        _h("Sir Salimullah Medical College Mitford Hospital",
           "স্যার সলিমুল্লাহ মেডিকেল কলেজ মিটফোর্ড হাসপাতাল",
           TYPE_MEDICAL, "Kotwali", "কোতোয়ালি", "+880-2-7319002"),
        _h("Dhanmondi Upazila Health Complex",
           "ধানমন্ডি উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Dhanmondi", "ধানমন্ডি", "+880-1700-100101"),
        _h("Savar Upazila Health Complex", "সাভার উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Savar", "সাভার", "+880-1700-100102"),
    ],
    "Gazipur": [
        _h("Shaheed Tajuddin Ahmad Medical College Hospital",
           "শহীদ তাজউদ্দীন আহমদ মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Gazipur Sadar", "গাজীপুর সদর", "+880-1700-110011"),
        _h("Kaliakair Upazila Health Complex",
           "কালিয়াকৈর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Kaliakair", "কালিয়াকৈর", "+880-1700-110012"),
        _h("Sreepur Upazila Health Complex", "শ্রীপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Sreepur", "শ্রীপুর", "+880-1700-110013"),
    ],
    "Narayanganj": [
        _h("Narayanganj 300 Bed Hospital", "নারায়ণগঞ্জ ৩০০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Narayanganj Sadar", "নারায়ণগঞ্জ সদর", "+880-1700-120011"),
        _h("Rupganj Upazila Health Complex", "রূপগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Rupganj", "রূপগঞ্জ", "+880-1700-120012"),
    ],
    "Tangail": [
        _h("Tangail Medical College Hospital", "টাঙ্গাইল মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Tangail Sadar", "টাঙ্গাইল সদর", "+880-1700-130011"),
        _h("Mirzapur Upazila Health Complex", "মির্জাপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Mirzapur", "মির্জাপুর", "+880-1700-130012"),
    ],
    "Kishoreganj": [
        _h("Kishoreganj 250 Bed Hospital", "কিশোরগঞ্জ ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Kishoreganj Sadar", "কিশোরগঞ্জ সদর", "+880-1700-140011"),
        _h("Bhairab Upazila Health Complex", "ভৈরব উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Bhairab", "ভৈরব", "+880-1700-140012"),
    ],
    "Manikganj": [
        _h("Manikganj 250 Bed Sadar Hospital", "মানিকগঞ্জ ২৫০ শয্যা সদর হাসপাতাল",
           TYPE_DISTRICT, "Manikganj Sadar", "মানিকগঞ্জ সদর", "+880-1700-150011"),
        _h("Singair Upazila Health Complex", "সিংগাইর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Singair", "সিংগাইর", "+880-1700-150012"),
    ],
    "Munshiganj": [
        _h("Munshiganj General Hospital", "মুন্সিগঞ্জ জেনারেল হাসপাতাল",
           TYPE_DISTRICT, "Munshiganj Sadar", "মুন্সিগঞ্জ সদর", "+880-1700-160011"),
        _h("Sreenagar Upazila Health Complex", "শ্রীনগর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Sreenagar", "শ্রীনগর", "+880-1700-160012"),
    ],
    "Narsingdi": [
        _h("Narsingdi District Hospital", "নরসিংদী জেলা হাসপাতাল",
           TYPE_DISTRICT, "Narsingdi Sadar", "নরসিংদী সদর", "+880-1700-170011"),
        _h("Raipura Upazila Health Complex", "রায়পুরা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Raipura", "রায়পুরা", "+880-1700-170012"),
    ],
    "Faridpur": [
        _h("Faridpur Medical College Hospital", "ফরিদপুর মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Faridpur Sadar", "ফরিদপুর সদর", "+880-1700-180011"),
        _h("Bhanga Upazila Health Complex", "ভাঙ্গা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Bhanga", "ভাঙ্গা", "+880-1700-180012"),
    ],
    "Gopalganj": [
        _h("Gopalganj 250 Bed Hospital", "গোপালগঞ্জ ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Gopalganj Sadar", "গোপালগঞ্জ সদর", "+880-1700-190011"),
        _h("Tungipara Upazila Health Complex", "টুঙ্গিপাড়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Tungipara", "টুঙ্গিপাড়া", "+880-1700-190012"),
    ],
    "Madaripur": [
        _h("Madaripur Sadar Hospital", "মাদারীপুর সদর হাসপাতাল",
           TYPE_DISTRICT, "Madaripur Sadar", "মাদারীপুর সদর", "+880-1700-200011"),
        _h("Shibchar Upazila Health Complex", "শিবচর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Shibchar", "শিবচর", "+880-1700-200012"),
    ],
    "Rajbari": [
        _h("Rajbari Sadar Hospital", "রাজবাড়ী সদর হাসপাতাল",
           TYPE_DISTRICT, "Rajbari Sadar", "রাজবাড়ী সদর", "+880-1700-210011"),
        _h("Pangsha Upazila Health Complex", "পাংশা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Pangsha", "পাংশা", "+880-1700-210012"),
    ],
    "Shariatpur": [
        _h("Shariatpur Sadar Hospital", "শরীয়তপুর সদর হাসপাতাল",
           TYPE_DISTRICT, "Shariatpur Sadar", "শরীয়তপুর সদর", "+880-1700-220011"),
        _h("Naria Upazila Health Complex", "নড়িয়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Naria", "নড়িয়া", "+880-1700-220012"),
    ],

    # ---- Chattogram division ----
    "Chattogram": [
        _h("Chittagong Medical College Hospital", "চট্টগ্রাম মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Kotwali", "কোতোয়ালি", "+880-31-630335"),
        _h("Patiya Upazila Health Complex", "পটিয়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Patiya", "পটিয়া", "+880-1700-230011"),
        _h("Sitakunda Upazila Health Complex", "সীতাকুণ্ড উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Sitakunda", "সীতাকুণ্ড", "+880-1700-230012"),
    ],
    "Cox's Bazar": [
        _h("Cox's Bazar Medical College Hospital", "কক্সবাজার মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Cox's Bazar Sadar", "কক্সবাজার সদর", "+880-1700-240011"),
        _h("Ramu Upazila Health Complex", "রামু উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Ramu", "রামু", "+880-1700-240012"),
        _h("Teknaf Upazila Health Complex", "টেকনাফ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Teknaf", "টেকনাফ", "+880-1700-240013"),
    ],
    "Cumilla": [
        _h("Cumilla Medical College Hospital", "কুমিল্লা মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Cumilla Sadar", "কুমিল্লা সদর", "+880-1700-250011"),
        _h("Laksam Upazila Health Complex", "লাকসাম উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Laksam", "লাকসাম", "+880-1700-250012"),
    ],
    "Brahmanbaria": [
        _h("Brahmanbaria 250 Bed Hospital", "ব্রাহ্মণবাড়িয়া ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Brahmanbaria Sadar", "ব্রাহ্মণবাড়িয়া সদর", "+880-1700-260011"),
        _h("Ashuganj Upazila Health Complex", "আশুগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Ashuganj", "আশুগঞ্জ", "+880-1700-260012"),
    ],
    "Chandpur": [
        _h("Chandpur Sadar Hospital", "চাঁদপুর সদর হাসপাতাল",
           TYPE_DISTRICT, "Chandpur Sadar", "চাঁদপুর সদর", "+880-1700-270011"),
        _h("Hajiganj Upazila Health Complex", "হাজীগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Hajiganj", "হাজীগঞ্জ", "+880-1700-270012"),
    ],
    "Feni": [
        _h("Feni 250 Bed Sadar Hospital", "ফেনী ২৫০ শয্যা সদর হাসপাতাল",
           TYPE_DISTRICT, "Feni Sadar", "ফেনী সদর", "+880-1700-280011"),
        _h("Chhagalnaiya Upazila Health Complex",
           "ছাগলনাইয়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Chhagalnaiya", "ছাগলনাইয়া", "+880-1700-280012"),
    ],
    "Lakshmipur": [
        _h("Lakshmipur Sadar Hospital", "লক্ষ্মীপুর সদর হাসপাতাল",
           TYPE_DISTRICT, "Lakshmipur Sadar", "লক্ষ্মীপুর সদর", "+880-1700-290011"),
        _h("Raipur Upazila Health Complex", "রায়পুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Raipur", "রায়পুর", "+880-1700-290012"),
    ],
    "Noakhali": [
        _h("Abdul Malek Ukil Medical College Hospital",
           "আব্দুল মালেক উকিল মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Noakhali Sadar", "নোয়াখালী সদর", "+880-1700-300011"),
        _h("Begumganj Upazila Health Complex", "বেগমগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Begumganj", "বেগমগঞ্জ", "+880-1700-300012"),
    ],
    "Khagrachhari": [
        _h("Khagrachhari Sadar Hospital", "খাগড়াছড়ি সদর হাসপাতাল",
           TYPE_DISTRICT, "Khagrachhari Sadar", "খাগড়াছড়ি সদর", "+880-1700-310011"),
        _h("Dighinala Upazila Health Complex", "দীঘিনালা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Dighinala", "দীঘিনালা", "+880-1700-310012"),
    ],
    "Rangamati": [
        _h("Rangamati General Hospital", "রাঙ্গামাটি জেনারেল হাসপাতাল",
           TYPE_DISTRICT, "Rangamati Sadar", "রাঙ্গামাটি সদর", "+880-1700-320011"),
        _h("Kaptai Upazila Health Complex", "কাপ্তাই উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Kaptai", "কাপ্তাই", "+880-1700-320012"),
    ],
    "Bandarban": [
        _h("Bandarban Sadar Hospital", "বান্দরবান সদর হাসপাতাল",
           TYPE_DISTRICT, "Bandarban Sadar", "বান্দরবান সদর", "+880-1700-330011"),
        _h("Lama Upazila Health Complex", "লামা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Lama", "লামা", "+880-1700-330012"),
    ],

    # ---- Rajshahi division ----
    "Rajshahi": [
        _h("Rajshahi Medical College Hospital", "রাজশাহী মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Boalia", "বোয়ালিয়া", "+880-721-772150"),
        _h("Paba Upazila Health Complex", "পবা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Paba", "পবা", "+880-1700-340011"),
        _h("Godagari Upazila Health Complex", "গোদাগাড়ী উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Godagari", "গোদাগাড়ী", "+880-1700-340012"),
    ],
    "Bogura": [
        _h("Shaheed Ziaur Rahman Medical College Hospital",
           "শহীদ জিয়াউর রহমান মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Bogura Sadar", "বগুড়া সদর", "+880-1700-350011"),
        _h("Sherpur Upazila Health Complex", "শেরপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Sherpur", "শেরপুর", "+880-1700-350012"),
    ],
    "Pabna": [
        _h("Pabna Medical College Hospital", "পাবনা মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Pabna Sadar", "পাবনা সদর", "+880-1700-360011"),
        _h("Ishwardi Upazila Health Complex", "ঈশ্বরদী উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Ishwardi", "ঈশ্বরদী", "+880-1700-360012"),
    ],
    "Sirajganj": [
        _h("Sirajganj 250 Bed Hospital", "সিরাজগঞ্জ ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Sirajganj Sadar", "সিরাজগঞ্জ সদর", "+880-1700-370011"),
        _h("Shahjadpur Upazila Health Complex", "শাহজাদপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Shahjadpur", "শাহজাদপুর", "+880-1700-370012"),
    ],
    "Natore": [
        _h("Natore Sadar Hospital", "নাটোর সদর হাসপাতাল",
           TYPE_DISTRICT, "Natore Sadar", "নাটোর সদর", "+880-1700-380011"),
        _h("Singra Upazila Health Complex", "সিংড়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Singra", "সিংড়া", "+880-1700-380012"),
    ],
    "Naogaon": [
        _h("Naogaon Sadar Hospital", "নওগাঁ সদর হাসপাতাল",
           TYPE_DISTRICT, "Naogaon Sadar", "নওগাঁ সদর", "+880-1700-390011"),
        _h("Mahadebpur Upazila Health Complex", "মহাদেবপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Mahadebpur", "মহাদেবপুর", "+880-1700-390012"),
    ],
    "Joypurhat": [
        _h("Joypurhat 250 Bed Hospital", "জয়পুরহাট ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Joypurhat Sadar", "জয়পুরহাট সদর", "+880-1700-400011"),
        _h("Akkelpur Upazila Health Complex", "আক্কেলপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Akkelpur", "আক্কেলপুর", "+880-1700-400012"),
    ],
    "Chapainawabganj": [
        _h("Chapainawabganj Sadar Hospital", "চাঁপাইনবাবগঞ্জ সদর হাসপাতাল",
           TYPE_DISTRICT, "Chapainawabganj Sadar", "চাঁপাইনবাবগঞ্জ সদর", "+880-1700-410011"),
        _h("Shibganj Upazila Health Complex", "শিবগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Shibganj", "শিবগঞ্জ", "+880-1700-410012"),
    ],

    # ---- Khulna division ----
    "Khulna": [
        _h("Khulna Medical College Hospital", "খুলনা মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Khulna Sadar", "খুলনা সদর", "+880-41-760350"),
        _h("Dumuria Upazila Health Complex", "ডুমুরিয়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Dumuria", "ডুমুরিয়া", "+880-1700-420011"),
    ],
    "Jashore": [
        _h("Jashore Medical College Hospital", "যশোর মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Jashore Sadar", "যশোর সদর", "+880-1700-430011"),
        _h("Jhikargacha Upazila Health Complex", "ঝিকরগাছা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Jhikargacha", "ঝিকরগাছা", "+880-1700-430012"),
    ],
    "Satkhira": [
        _h("Satkhira Medical College Hospital", "সাতক্ষীরা মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Satkhira Sadar", "সাতক্ষীরা সদর", "+880-1700-440011"),
        _h("Kaliganj Upazila Health Complex", "কালিগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Kaliganj", "কালিগঞ্জ", "+880-1700-440012"),
    ],
    "Bagerhat": [
        _h("Bagerhat Sadar Hospital", "বাগেরহাট সদর হাসপাতাল",
           TYPE_DISTRICT, "Bagerhat Sadar", "বাগেরহাট সদর", "+880-1700-450011"),
        _h("Mongla Upazila Health Complex", "মোংলা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Mongla", "মোংলা", "+880-1700-450012"),
    ],
    "Jhenaidah": [
        _h("Jhenaidah Sadar Hospital", "ঝিনাইদহ সদর হাসপাতাল",
           TYPE_DISTRICT, "Jhenaidah Sadar", "ঝিনাইদহ সদর", "+880-1700-460011"),
        _h("Kaliganj Upazila Health Complex", "কালীগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Kaliganj", "কালীগঞ্জ", "+880-1700-460012"),
    ],
    "Magura": [
        _h("Magura 250 Bed Hospital", "মাগুরা ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Magura Sadar", "মাগুরা সদর", "+880-1700-470011"),
        _h("Shalikha Upazila Health Complex", "শালিখা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Shalikha", "শালিখা", "+880-1700-470012"),
    ],
    "Narail": [
        _h("Narail Sadar Hospital", "নড়াইল সদর হাসপাতাল",
           TYPE_DISTRICT, "Narail Sadar", "নড়াইল সদর", "+880-1700-480011"),
        _h("Lohagara Upazila Health Complex", "লোহাগড়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Lohagara", "লোহাগড়া", "+880-1700-480012"),
    ],
    "Kushtia": [
        _h("Kushtia Medical College Hospital", "কুষ্টিয়া মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Kushtia Sadar", "কুষ্টিয়া সদর", "+880-1700-490011"),
        _h("Kumarkhali Upazila Health Complex", "কুমারখালী উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Kumarkhali", "কুমারখালী", "+880-1700-490012"),
    ],
    "Chuadanga": [
        _h("Chuadanga Sadar Hospital", "চুয়াডাঙ্গা সদর হাসপাতাল",
           TYPE_DISTRICT, "Chuadanga Sadar", "চুয়াডাঙ্গা সদর", "+880-1700-500011"),
        _h("Damurhuda Upazila Health Complex", "দামুড়হুদা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Damurhuda", "দামুড়হুদা", "+880-1700-500012"),
    ],
    "Meherpur": [
        _h("Meherpur 250 Bed Hospital", "মেহেরপুর ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Meherpur Sadar", "মেহেরপুর সদর", "+880-1700-510011"),
        _h("Gangni Upazila Health Complex", "গাংনী উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Gangni", "গাংনী", "+880-1700-510012"),
    ],

    # ---- Sylhet division ----
    "Sylhet": [
        _h("Sylhet MAG Osmani Medical College Hospital",
           "সিলেট এম এ জি ওসমানী মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Sylhet Sadar", "সিলেট সদর", "+880-821-713667"),
        _h("Beanibazar Upazila Health Complex", "বিয়ানীবাজার উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Beanibazar", "বিয়ানীবাজার", "+880-1700-520011"),
    ],
    "Moulvibazar": [
        _h("Moulvibazar 250 Bed Sadar Hospital", "মৌলভীবাজার ২৫০ শয্যা সদর হাসপাতাল",
           TYPE_DISTRICT, "Moulvibazar Sadar", "মৌলভীবাজার সদর", "+880-1700-530011"),
        _h("Sreemangal Upazila Health Complex", "শ্রীমঙ্গল উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Sreemangal", "শ্রীমঙ্গল", "+880-1700-530012"),
    ],
    "Habiganj": [
        _h("Habiganj Sadar Hospital", "হবিগঞ্জ সদর হাসপাতাল",
           TYPE_DISTRICT, "Habiganj Sadar", "হবিগঞ্জ সদর", "+880-1700-540011"),
        _h("Madhabpur Upazila Health Complex", "মাধবপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Madhabpur", "মাধবপুর", "+880-1700-540012"),
    ],
    "Sunamganj": [
        _h("Sunamganj 250 Bed Hospital", "সুনামগঞ্জ ২৫০ শয্যা হাসপাতাল",
           TYPE_DISTRICT, "Sunamganj Sadar", "সুনামগঞ্জ সদর", "+880-1700-550011"),
        _h("Chhatak Upazila Health Complex", "ছাতক উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Chhatak", "ছাতক", "+880-1700-550012"),
    ],

    # ---- Barishal division ----
    "Barishal": [
        _h("Sher-e-Bangla Medical College Hospital",
           "শের-ই-বাংলা মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Barishal Sadar", "বরিশাল সদর", "+880-431-2173504"),
        _h("Bakerganj Upazila Health Complex", "বাকেরগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Bakerganj", "বাকেরগঞ্জ", "+880-1700-560011"),
    ],
    "Patuakhali": [
        _h("Patuakhali Medical College Hospital", "পটুয়াখালী মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Patuakhali Sadar", "পটুয়াখালী সদর", "+880-1700-570011"),
        _h("Galachipa Upazila Health Complex", "গলাচিপা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Galachipa", "গলাচিপা", "+880-1700-570012"),
    ],
    "Bhola": [
        _h("Bhola Sadar Hospital", "ভোলা সদর হাসপাতাল",
           TYPE_DISTRICT, "Bhola Sadar", "ভোলা সদর", "+880-1700-580011"),
        _h("Charfasson Upazila Health Complex", "চরফ্যাশন উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Charfasson", "চরফ্যাশন", "+880-1700-580012"),
    ],
    "Pirojpur": [
        _h("Pirojpur Sadar Hospital", "পিরোজপুর সদর হাসপাতাল",
           TYPE_DISTRICT, "Pirojpur Sadar", "পিরোজপুর সদর", "+880-1700-590011"),
        _h("Mathbaria Upazila Health Complex", "মঠবাড়িয়া উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Mathbaria", "মঠবাড়িয়া", "+880-1700-590012"),
    ],
    "Barguna": [
        _h("Barguna Sadar Hospital", "বরগুনা সদর হাসপাতাল",
           TYPE_DISTRICT, "Barguna Sadar", "বরগুনা সদর", "+880-1700-600011"),
        _h("Patharghata Upazila Health Complex", "পাথরঘাটা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Patharghata", "পাথরঘাটা", "+880-1700-600012"),
    ],
    "Jhalokati": [
        _h("Jhalokati Sadar Hospital", "ঝালকাঠি সদর হাসপাতাল",
           TYPE_DISTRICT, "Jhalokati Sadar", "ঝালকাঠি সদর", "+880-1700-610011"),
        _h("Nalchity Upazila Health Complex", "নলছিটি উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Nalchity", "নলছিটি", "+880-1700-610012"),
    ],

    # ---- Rangpur division ----
    "Rangpur": [
        _h("Rangpur Medical College Hospital", "রংপুর মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Rangpur Sadar", "রংপুর সদর", "+880-521-62303"),
        _h("Mithapukur Upazila Health Complex", "মিঠাপুকুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Mithapukur", "মিঠাপুকুর", "+880-1700-620011"),
    ],
    "Dinajpur": [
        _h("Dinajpur M Abdur Rahim Medical College Hospital",
           "দিনাজপুর এম আব্দুর রহিম মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Dinajpur Sadar", "দিনাজপুর সদর", "+880-1700-630011"),
        _h("Birampur Upazila Health Complex", "বিরামপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Birampur", "বিরামপুর", "+880-1700-630012"),
    ],
    "Gaibandha": [
        _h("Gaibandha Sadar Hospital", "গাইবান্ধা সদর হাসপাতাল",
           TYPE_DISTRICT, "Gaibandha Sadar", "গাইবান্ধা সদর", "+880-1700-640011"),
        _h("Gobindaganj Upazila Health Complex", "গোবিন্দগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Gobindaganj", "গোবিন্দগঞ্জ", "+880-1700-640012"),
    ],
    "Kurigram": [
        _h("Kurigram Sadar Hospital", "কুড়িগ্রাম সদর হাসপাতাল",
           TYPE_DISTRICT, "Kurigram Sadar", "কুড়িগ্রাম সদর", "+880-1700-650011"),
        _h("Ulipur Upazila Health Complex", "উলিপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Ulipur", "উলিপুর", "+880-1700-650012"),
    ],
    "Lalmonirhat": [
        _h("Lalmonirhat Sadar Hospital", "লালমনিরহাট সদর হাসপাতাল",
           TYPE_DISTRICT, "Lalmonirhat Sadar", "লালমনিরহাট সদর", "+880-1700-660011"),
        _h("Patgram Upazila Health Complex", "পাটগ্রাম উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Patgram", "পাটগ্রাম", "+880-1700-660012"),
    ],
    "Nilphamari": [
        _h("Nilphamari Sadar Hospital", "নীলফামারী সদর হাসপাতাল",
           TYPE_DISTRICT, "Nilphamari Sadar", "নীলফামারী সদর", "+880-1700-670011"),
        _h("Saidpur Upazila Health Complex", "সৈয়দপুর উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Saidpur", "সৈয়দপুর", "+880-1700-670012"),
    ],
    "Panchagarh": [
        _h("Panchagarh Sadar Hospital", "পঞ্চগড় সদর হাসপাতাল",
           TYPE_DISTRICT, "Panchagarh Sadar", "পঞ্চগড় সদর", "+880-1700-680011"),
        _h("Boda Upazila Health Complex", "বোদা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Boda", "বোদা", "+880-1700-680012"),
    ],
    "Thakurgaon": [
        _h("Thakurgaon Sadar Hospital", "ঠাকুরগাঁও সদর হাসপাতাল",
           TYPE_DISTRICT, "Thakurgaon Sadar", "ঠাকুরগাঁও সদর", "+880-1700-690011"),
        _h("Pirganj Upazila Health Complex", "পীরগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Pirganj", "পীরগঞ্জ", "+880-1700-690012"),
    ],

    # ---- Mymensingh division ----
    "Mymensingh": [
        _h("Mymensingh Medical College Hospital", "ময়মনসিংহ মেডিকেল কলেজ হাসপাতাল",
           TYPE_MEDICAL, "Mymensingh Sadar", "ময়মনসিংহ সদর", "+880-91-66063"),
        _h("Trishal Upazila Health Complex", "ত্রিশাল উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Trishal", "ত্রিশাল", "+880-1700-700011"),
    ],
    "Jamalpur": [
        _h("Jamalpur General Hospital", "জামালপুর জেনারেল হাসপাতাল",
           TYPE_DISTRICT, "Jamalpur Sadar", "জামালপুর সদর", "+880-1700-710011"),
        _h("Sarishabari Upazila Health Complex", "সরিষাবাড়ী উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Sarishabari", "সরিষাবাড়ী", "+880-1700-710012"),
    ],
    "Netrokona": [
        _h("Netrokona Sadar Hospital", "নেত্রকোনা সদর হাসপাতাল",
           TYPE_DISTRICT, "Netrokona Sadar", "নেত্রকোনা সদর", "+880-1700-720011"),
        _h("Mohanganj Upazila Health Complex", "মোহনগঞ্জ উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Mohanganj", "মোহনগঞ্জ", "+880-1700-720012"),
    ],
    "Sherpur": [
        _h("Sherpur District Hospital", "শেরপুর জেলা হাসপাতাল",
           TYPE_DISTRICT, "Sherpur Sadar", "শেরপুর সদর", "+880-1700-730011"),
        _h("Nakla Upazila Health Complex", "নকলা উপজেলা স্বাস্থ্য কমপ্লেক্স",
           TYPE_UPAZILA, "Nakla", "নকলা", "+880-1700-730012"),
    ],
}


# --------------------------------------------------------------------------- #
# Upazilas (sub-districts) per district.  Keyed by English district name.
# Used by the registration form's dependent Upazila dropdown.
# --------------------------------------------------------------------------- #
UPAZILAS: Dict[str, List[str]] = {
    # ---- Dhaka division ----
    "Dhaka": ["Dhamrai", "Dohar", "Keraniganj", "Nawabganj", "Savar"],
    "Gazipur": ["Gazipur Sadar", "Kaliakair", "Kaliganj", "Kapasia", "Sreepur"],
    "Narayanganj": ["Araihazar", "Bandar", "Narayanganj Sadar", "Rupganj",
                    "Sonargaon"],
    "Tangail": ["Tangail Sadar", "Basail", "Bhuapur", "Delduar", "Ghatail",
                "Gopalpur", "Kalihati", "Madhupur", "Mirzapur", "Nagarpur",
                "Sakhipur", "Dhanbari"],
    "Kishoreganj": ["Kishoreganj Sadar", "Austagram", "Bajitpur", "Bhairab",
                    "Hossainpur", "Itna", "Karimganj", "Katiadi", "Kuliarchar",
                    "Mithamain", "Nikli", "Pakundia", "Tarail"],
    "Manikganj": ["Manikganj Sadar", "Daulatpur", "Ghior", "Harirampur",
                  "Saturia", "Shibalaya", "Singair"],
    "Munshiganj": ["Munshiganj Sadar", "Gazaria", "Lohajang", "Sirajdikhan",
                   "Sreenagar", "Tongibari"],
    "Narsingdi": ["Narsingdi Sadar", "Belabo", "Monohardi", "Palash", "Raipura",
                  "Shibpur"],
    "Faridpur": ["Faridpur Sadar", "Alfadanga", "Bhanga", "Boalmari",
                 "Charbhadrasan", "Madhukhali", "Nagarkanda", "Sadarpur",
                 "Saltha"],
    "Gopalganj": ["Gopalganj Sadar", "Kashiani", "Kotalipara", "Muksudpur",
                  "Tungipara"],
    "Madaripur": ["Madaripur Sadar", "Kalkini", "Rajoir", "Shibchar"],
    "Rajbari": ["Rajbari Sadar", "Baliakandi", "Goalandaghat", "Pangsha",
                "Kalukhali"],
    "Shariatpur": ["Shariatpur Sadar", "Bhedarganj", "Damudya", "Gosairhat",
                   "Naria", "Zanjira"],

    # ---- Chattogram division ----
    "Chattogram": ["Anwara", "Banshkhali", "Boalkhali", "Chandanaish",
                   "Fatikchhari", "Hathazari", "Karnaphuli", "Lohagara",
                   "Mirsharai", "Patiya", "Rangunia", "Raozan", "Sandwip",
                   "Satkania", "Sitakunda"],
    "Cox's Bazar": ["Cox's Bazar Sadar", "Chakaria", "Kutubdia", "Maheshkhali",
                    "Pekua", "Ramu", "Teknaf", "Ukhia"],
    "Cumilla": ["Cumilla Adarsha Sadar", "Barura", "Brahmanpara", "Burichang",
                "Chandina", "Chauddagram", "Daudkandi", "Debidwar", "Homna",
                "Laksam", "Meghna", "Monohorgonj", "Muradnagar", "Nangalkot",
                "Titas"],
    "Brahmanbaria": ["Brahmanbaria Sadar", "Akhaura", "Ashuganj", "Bancharampur",
                     "Bijoynagar", "Kasba", "Nabinagar", "Nasirnagar", "Sarail"],
    "Chandpur": ["Chandpur Sadar", "Faridganj", "Haimchar", "Haziganj",
                 "Kachua", "Matlab Dakshin", "Matlab Uttar", "Shahrasti"],
    "Feni": ["Feni Sadar", "Chhagalnaiya", "Daganbhuiyan", "Fulgazi",
             "Parshuram", "Sonagazi"],
    "Lakshmipur": ["Lakshmipur Sadar", "Kamalnagar", "Raipur", "Ramganj",
                   "Ramgati"],
    "Noakhali": ["Noakhali Sadar", "Begumganj", "Chatkhil", "Companiganj",
                 "Hatiya", "Kabirhat", "Senbagh", "Sonaimuri", "Subarnachar"],
    "Khagrachhari": ["Khagrachhari Sadar", "Dighinala", "Lakshmichhari",
                     "Mahalchhari", "Manikchhari", "Matiranga", "Panchhari",
                     "Ramgarh"],
    "Rangamati": ["Rangamati Sadar", "Baghaichhari", "Barkal", "Belaichhari",
                  "Juraichhari", "Kaptai", "Kawkhali", "Langadu", "Naniarchar",
                  "Rajasthali"],
    "Bandarban": ["Bandarban Sadar", "Alikadam", "Lama", "Naikhongchhari",
                  "Rowangchhari", "Ruma", "Thanchi"],

    # ---- Rajshahi division ----
    "Rajshahi": ["Bagha", "Bagmara", "Charghat", "Durgapur", "Godagari",
                 "Mohanpur", "Paba", "Puthia", "Tanore"],
    "Bogura": ["Bogura Sadar", "Adamdighi", "Dhunat", "Dhupchanchia", "Gabtali",
               "Kahaloo", "Nandigram", "Sariakandi", "Shajahanpur", "Sherpur",
               "Shibganj", "Sonatola"],
    "Pabna": ["Pabna Sadar", "Atgharia", "Bera", "Bhangura", "Chatmohar",
              "Faridpur", "Ishwardi", "Santhia", "Sujanagar"],
    "Sirajganj": ["Sirajganj Sadar", "Belkuchi", "Chauhali", "Kamarkhanda",
                  "Kazipur", "Raiganj", "Shahjadpur", "Tarash", "Ullahpara"],
    "Natore": ["Natore Sadar", "Bagatipara", "Baraigram", "Gurudaspur",
               "Lalpur", "Naldanga", "Singra"],
    "Naogaon": ["Naogaon Sadar", "Atrai", "Badalgachhi", "Dhamoirhat",
                "Manda", "Mahadebpur", "Niamatpur", "Patnitala", "Porsha",
                "Raninagar", "Sapahar"],
    "Joypurhat": ["Joypurhat Sadar", "Akkelpur", "Kalai", "Khetlal",
                  "Panchbibi"],
    "Chapainawabganj": ["Chapainawabganj Sadar", "Bholahat", "Gomastapur",
                        "Nachole", "Shibganj"],

    # ---- Khulna division ----
    "Khulna": ["Khulna Sadar", "Batiaghata", "Dacope", "Dighalia", "Dumuria",
               "Koyra", "Paikgachha", "Phultala", "Rupsa", "Terokhada"],
    "Jashore": ["Jashore Sadar", "Abhaynagar", "Bagherpara", "Chaugachha",
                "Jhikargachha", "Keshabpur", "Manirampur", "Sharsha"],
    "Satkhira": ["Satkhira Sadar", "Assasuni", "Debhata", "Kalaroa",
                 "Kaliganj", "Shyamnagar", "Tala"],
    "Bagerhat": ["Bagerhat Sadar", "Chitalmari", "Fakirhat", "Kachua",
                 "Mollahat", "Mongla", "Morrelganj", "Rampal", "Sarankhola"],
    "Jhenaidah": ["Jhenaidah Sadar", "Harinakunda", "Kaliganj", "Kotchandpur",
                  "Maheshpur", "Shailkupa"],
    "Magura": ["Magura Sadar", "Mohammadpur", "Shalikha", "Sreepur"],
    "Narail": ["Narail Sadar", "Kalia", "Lohagara"],
    "Kushtia": ["Kushtia Sadar", "Bheramara", "Daulatpur", "Khoksa",
                "Kumarkhali", "Mirpur"],
    "Chuadanga": ["Chuadanga Sadar", "Alamdanga", "Damurhuda", "Jibannagar"],
    "Meherpur": ["Meherpur Sadar", "Gangni", "Mujibnagar"],

    # ---- Sylhet division ----
    "Sylhet": ["Sylhet Sadar", "Balaganj", "Beanibazar", "Bishwanath",
               "Companiganj", "Dakshin Surma", "Fenchuganj", "Golapganj",
               "Gowainghat", "Jaintiapur", "Kanaighat", "Osmani Nagar",
               "Zakiganj"],
    "Moulvibazar": ["Moulvibazar Sadar", "Barlekha", "Juri", "Kamalganj",
                    "Kulaura", "Rajnagar", "Sreemangal"],
    "Habiganj": ["Habiganj Sadar", "Ajmiriganj", "Bahubal", "Baniyachong",
                 "Chunarughat", "Lakhai", "Madhabpur", "Nabiganj",
                 "Shayestaganj"],
    "Sunamganj": ["Sunamganj Sadar", "Bishwambarpur", "Chhatak", "Derai",
                  "Dharampasha", "Dowarabazar", "Jagannathpur", "Jamalganj",
                  "Sulla", "Tahirpur", "Madhyanagar", "Sadar South"],

    # ---- Barishal division ----
    "Barishal": ["Barishal Sadar", "Agailjhara", "Babuganj", "Bakerganj",
                 "Banaripara", "Gaurnadi", "Hizla", "Mehendiganj", "Muladi",
                 "Wazirpur"],
    "Patuakhali": ["Patuakhali Sadar", "Bauphal", "Dashmina", "Dumki",
                   "Galachipa", "Kalapara", "Mirzaganj", "Rangabali"],
    "Bhola": ["Bhola Sadar", "Burhanuddin", "Char Fasson", "Daulatkhan",
              "Lalmohan", "Manpura", "Tazumuddin"],
    "Pirojpur": ["Pirojpur Sadar", "Bhandaria", "Kawkhali", "Mathbaria",
                 "Nazirpur", "Nesarabad", "Zianagar"],
    "Barguna": ["Barguna Sadar", "Amtali", "Bamna", "Betagi", "Patharghata",
                "Taltali"],
    "Jhalokati": ["Jhalokati Sadar", "Kathalia", "Nalchity", "Rajapur"],

    # ---- Rangpur division ----
    "Rangpur": ["Rangpur Sadar", "Badarganj", "Gangachara", "Kaunia",
                "Mithapukur", "Pirgachha", "Pirganj", "Taraganj"],
    "Dinajpur": ["Dinajpur Sadar", "Birampur", "Birganj", "Biral", "Bochaganj",
                 "Chirirbandar", "Phulbari", "Ghoraghat", "Hakimpur",
                 "Kaharole", "Khansama", "Nawabganj", "Parbatipur"],
    "Gaibandha": ["Gaibandha Sadar", "Phulchhari", "Gobindaganj", "Palashbari",
                  "Sadullapur", "Saghata", "Sundarganj"],
    "Kurigram": ["Kurigram Sadar", "Bhurungamari", "Char Rajibpur",
                 "Chilmari", "Phulbari", "Nageshwari", "Rajarhat",
                 "Raumari", "Ulipur"],
    "Lalmonirhat": ["Lalmonirhat Sadar", "Aditmari", "Hatibandha", "Kaliganj",
                    "Patgram"],
    "Nilphamari": ["Nilphamari Sadar", "Dimla", "Domar", "Jaldhaka",
                   "Kishoreganj", "Saidpur"],
    "Panchagarh": ["Panchagarh Sadar", "Atwari", "Boda", "Debiganj",
                   "Tetulia"],
    "Thakurgaon": ["Thakurgaon Sadar", "Baliadangi", "Haripur", "Pirganj",
                   "Ranisankail"],

    # ---- Mymensingh division ----
    "Mymensingh": ["Mymensingh Sadar", "Bhaluka", "Dhobaura", "Fulbaria",
                   "Gaffargaon", "Gauripur", "Haluaghat", "Ishwarganj",
                   "Muktagachha", "Nandail", "Phulpur", "Trishal", "Tarakanda"],
    "Jamalpur": ["Jamalpur Sadar", "Baksiganj", "Dewanganj", "Islampur",
                 "Madarganj", "Melandaha", "Sarishabari"],
    "Netrokona": ["Netrokona Sadar", "Atpara", "Barhatta", "Durgapur",
                  "Khaliajuri", "Kalmakanda", "Kendua", "Madan", "Mohanganj",
                  "Purbadhala"],
    "Sherpur": ["Sherpur Sadar", "Jhenaigati", "Nakla", "Nalitabari",
                "Sreebardi"],
}


# --------------------------------------------------------------------------- #
# Helper API
# --------------------------------------------------------------------------- #
def upazilas_for(district: str) -> List[str]:
    """Return the list of upazilas for a district (empty if unknown)."""
    return UPAZILAS.get(district, [])


def districts_for(division: str) -> List[Dict[str, str]]:
    """Return the list of district dicts for a division."""
    return DISTRICTS.get(division, [])


def district_names_for(division: str) -> List[str]:
    """Return English district names for a division."""
    return [d["en"] for d in districts_for(division)]


def all_district_names() -> List[str]:
    """Return a flat, alphabetically sorted list of all 64 district names."""
    names = [d["en"] for ds in DISTRICTS.values() for d in ds]
    return sorted(names)


def district_bn(district: str) -> str:
    """Return the Bangla name of a district (falls back to the English name)."""
    for ds in DISTRICTS.values():
        for d in ds:
            if d["en"] == district:
                return d["bn"]
    return district


def division_of(district: str) -> Optional[str]:
    """Return the division an English district name belongs to."""
    for division, ds in DISTRICTS.items():
        if any(d["en"] == district for d in ds):
            return division
    return None


def hospitals_for(district: str) -> List[Dict[str, str]]:
    """Return all facilities for a district (empty list if unknown)."""
    return HOSPITALS.get(district, [])


def suggest_nearest(district: str, place: str = "") -> Optional[Dict[str, str]]:
    """Suggest the most relevant facility for a place within a district.

    Matching strategy (best-effort, offline):
        1. If ``place`` text matches an upazila name (en or bn), return that
           upazila health complex.
        2. Otherwise return the district's main hospital (first entry).

    Args:
        district: English district name.
        place: Free-text location/place the user entered.

    Returns:
        The chosen facility dict, or ``None`` if the district is unknown.
    """
    facilities = hospitals_for(district)
    if not facilities:
        return None

    place_l = (place or "").strip().lower()
    if place_l:
        for f in facilities:
            if (place_l in f["upazila"].lower()
                    or place_l in f["name"].lower()
                    or place_l in f.get("upazila_bn", "")
                    or place_l in f.get("name_bn", "")):
                return f

    # Default: the main (first-listed) hospital of the district.
    return facilities[0]
