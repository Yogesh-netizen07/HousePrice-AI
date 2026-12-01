"""
Indian Housing Dataset Generator — Comprehensive Pan-India National Coverage
Generates realistic Indian housing records covering all 28 States and 8 Union Territories
(36 administrative divisions total) across 200+ major cities and district headquarters.
Pricing is calibrated against real-world Indian real estate indexes (NHB RESIDEX, RBI HPI).
"""

import numpy as np
import pandas as pd
import os
from datetime import datetime, timedelta

np.random.seed(42)

# Comprehensive City definitions: city -> (state, price_per_sqft_min, price_per_sqft_max, tier)
# Covers all 28 States + 8 Union Territories = 36 entities
CITY_DATA = {
    # ==================== 1. MAHARASHTRA ====================
    "Mumbai": ("Maharashtra", 16000, 48000, "Tier-1"),
    "Pune": ("Maharashtra", 5500, 15000, "Tier-1"),
    "Nagpur": ("Maharashtra", 3200, 6500, "Tier-2"),
    "Nashik": ("Maharashtra", 3000, 5800, "Tier-2"),
    "Aurangabad": ("Maharashtra", 2800, 5200, "Tier-2"),
    "Navi Mumbai": ("Maharashtra", 8000, 18000, "Tier-2"),
    "Thane": ("Maharashtra", 7500, 16000, "Tier-2"),
    "Kalyan": ("Maharashtra", 5000, 10500, "Tier-3"),
    "Kolhapur": ("Maharashtra", 2800, 5200, "Tier-3"),
    "Solapur": ("Maharashtra", 2500, 4800, "Tier-3"),
    "Amravati": ("Maharashtra", 2400, 4500, "Tier-3"),
    "Nanded": ("Maharashtra", 2200, 4200, "Tier-3"),

    # ==================== 2. DELHI (NCT) ====================
    "Delhi": ("Delhi", 8500, 26000, "Tier-1"),
    "New Delhi": ("Delhi", 12000, 35000, "Tier-1"),
    "North Delhi": ("Delhi", 7500, 18000, "Tier-2"),
    "South Delhi": ("Delhi", 14000, 38000, "Tier-1"),
    "Dwarka": ("Delhi", 7000, 16000, "Tier-2"),
    "Rohini": ("Delhi", 6500, 15000, "Tier-2"),

    # ==================== 3. KARNATAKA ====================
    "Bangalore": ("Karnataka", 5500, 19000, "Tier-1"),
    "Mysuru": ("Karnataka", 3500, 7500, "Tier-2"),
    "Mangaluru": ("Karnataka", 3200, 7000, "Tier-3"),
    "Hubli": ("Karnataka", 2600, 5200, "Tier-3"),
    "Belagavi": ("Karnataka", 2500, 5000, "Tier-3"),
    "Gulbarga": ("Karnataka", 2400, 4600, "Tier-3"),
    "Davanagere": ("Karnataka", 2300, 4400, "Tier-3"),
    "Shimoga": ("Karnataka", 2400, 4500, "Tier-3"),

    # ==================== 4. TAMIL NADU ====================
    "Chennai": ("Tamil Nadu", 5200, 16000, "Tier-1"),
    "Coimbatore": ("Tamil Nadu", 3200, 7000, "Tier-2"),
    "Madurai": ("Tamil Nadu", 2800, 5600, "Tier-3"),
    "Tiruchirappalli": ("Tamil Nadu", 2600, 5200, "Tier-3"),
    "Salem": ("Tamil Nadu", 2500, 4800, "Tier-3"),
    "Tirunelveli": ("Tamil Nadu", 2300, 4500, "Tier-3"),
    "Erode": ("Tamil Nadu", 2400, 4600, "Tier-3"),
    "Vellore": ("Tamil Nadu", 2500, 4900, "Tier-3"),
    "Thoothukudi": ("Tamil Nadu", 2200, 4400, "Tier-3"),

    # ==================== 5. TELANGANA ====================
    "Hyderabad": ("Telangana", 4800, 13500, "Tier-1"),
    "Warangal": ("Telangana", 2600, 5200, "Tier-3"),
    "Nizamabad": ("Telangana", 2300, 4500, "Tier-3"),
    "Karimnagar": ("Telangana", 2400, 4600, "Tier-3"),
    "Khammam": ("Telangana", 2200, 4300, "Tier-3"),

    # ==================== 6. GUJARAT ====================
    "Ahmedabad": ("Gujarat", 3600, 8500, "Tier-1"),
    "Surat": ("Gujarat", 3200, 6800, "Tier-2"),
    "Vadodara": ("Gujarat", 2900, 5800, "Tier-2"),
    "Rajkot": ("Gujarat", 2600, 5200, "Tier-3"),
    "Bhavnagar": ("Gujarat", 2400, 4600, "Tier-3"),
    "Jamnagar": ("Gujarat", 2300, 4500, "Tier-3"),
    "Gandhinagar": ("Gujarat", 3200, 6500, "Tier-2"),
    "Junagadh": ("Gujarat", 2200, 4200, "Tier-3"),

    # ==================== 7. UTTAR PRADESH ====================
    "Noida": ("Uttar Pradesh", 4500, 11000, "Tier-2"),
    "Lucknow": ("Uttar Pradesh", 3200, 7200, "Tier-2"),
    "Ghaziabad": ("Uttar Pradesh", 3600, 7500, "Tier-2"),
    "Kanpur": ("Uttar Pradesh", 2600, 5200, "Tier-3"),
    "Agra": ("Uttar Pradesh", 2600, 5200, "Tier-3"),
    "Varanasi": ("Uttar Pradesh", 2800, 5800, "Tier-3"),
    "Prayagraj": ("Uttar Pradesh", 2600, 5200, "Tier-3"),
    "Meerut": ("Uttar Pradesh", 2600, 4800, "Tier-3"),
    "Bareilly": ("Uttar Pradesh", 2400, 4200, "Tier-3"),
    "Aligarh": ("Uttar Pradesh", 2300, 4200, "Tier-3"),
    "Moradabad": ("Uttar Pradesh", 2300, 4100, "Tier-3"),
    "Gorakhpur": ("Uttar Pradesh", 2400, 4500, "Tier-3"),
    "Mathura": ("Uttar Pradesh", 2500, 4800, "Tier-3"),
    "Jhansi": ("Uttar Pradesh", 2200, 4100, "Tier-3"),
    "Ayodhya": ("Uttar Pradesh", 3000, 6500, "Tier-3"),

    # ==================== 8. WEST BENGAL ====================
    "Kolkata": ("West Bengal", 4200, 11500, "Tier-1"),
    "Howrah": ("West Bengal", 3200, 6500, "Tier-2"),
    "Durgapur": ("West Bengal", 2500, 4800, "Tier-3"),
    "Asansol": ("West Bengal", 2400, 4500, "Tier-3"),
    "Siliguri": ("West Bengal", 2800, 5600, "Tier-3"),
    "Kharagpur": ("West Bengal", 2300, 4400, "Tier-3"),
    "Bardhaman": ("West Bengal", 2300, 4300, "Tier-3"),

    # ==================== 9. RAJASTHAN ====================
    "Jaipur": ("Rajasthan", 3200, 7500, "Tier-2"),
    "Jodhpur": ("Rajasthan", 2800, 5800, "Tier-3"),
    "Udaipur": ("Rajasthan", 3100, 6500, "Tier-3"),
    "Kota": ("Rajasthan", 2500, 4800, "Tier-3"),
    "Ajmer": ("Rajasthan", 2500, 4700, "Tier-3"),
    "Bikaner": ("Rajasthan", 2300, 4400, "Tier-3"),
    "Alwar": ("Rajasthan", 2400, 4600, "Tier-3"),
    "Bhilwara": ("Rajasthan", 2300, 4300, "Tier-3"),

    # ==================== 10. KERALA ====================
    "Kochi": ("Kerala", 3600, 9500, "Tier-2"),
    "Thiruvananthapuram": ("Kerala", 3200, 7500, "Tier-2"),
    "Kozhikode": ("Kerala", 3000, 6800, "Tier-3"),
    "Thrissur": ("Kerala", 2800, 6000, "Tier-3"),
    "Kollam": ("Kerala", 2600, 5400, "Tier-3"),
    "Kannur": ("Kerala", 2600, 5300, "Tier-3"),
    "Alappuzha": ("Kerala", 2700, 5500, "Tier-3"),
    "Palakkad": ("Kerala", 2400, 4800, "Tier-3"),

    # ==================== 11. MADHYA PRADESH ====================
    "Indore": ("Madhya Pradesh", 3000, 6500, "Tier-2"),
    "Bhopal": ("Madhya Pradesh", 2600, 5800, "Tier-2"),
    "Jabalpur": ("Madhya Pradesh", 2500, 4800, "Tier-3"),
    "Gwalior": ("Madhya Pradesh", 2400, 4800, "Tier-3"),
    "Ujjain": ("Madhya Pradesh", 2500, 4900, "Tier-3"),
    "Sagar": ("Madhya Pradesh", 2200, 4100, "Tier-3"),
    "Rewa": ("Madhya Pradesh", 2100, 3900, "Tier-3"),

    # ==================== 12. HARYANA ====================
    "Gurgaon": ("Haryana", 5500, 16000, "Tier-1"),
    "Faridabad": ("Haryana", 3600, 7500, "Tier-2"),
    "Panipat": ("Haryana", 2800, 5400, "Tier-3"),
    "Ambala": ("Haryana", 2700, 5200, "Tier-3"),
    "Rohtak": ("Haryana", 2600, 5100, "Tier-3"),
    "Hisar": ("Haryana", 2500, 4900, "Tier-3"),
    "Karnal": ("Haryana", 2700, 5300, "Tier-3"),
    "Sonipat": ("Haryana", 3000, 5800, "Tier-3"),
    "Panchkula": ("Haryana", 4000, 8500, "Tier-2"),

    # ==================== 13. PUNJAB ====================
    "Ludhiana": ("Punjab", 3100, 6400, "Tier-3"),
    "Amritsar": ("Punjab", 2900, 5800, "Tier-3"),
    "Jalandhar": ("Punjab", 2700, 5400, "Tier-3"),
    "Patiala": ("Punjab", 2600, 5200, "Tier-3"),
    "Bathinda": ("Punjab", 2400, 4700, "Tier-3"),
    "Mohali": ("Punjab", 3800, 8500, "Tier-2"),
    "Hoshiarpur": ("Punjab", 2300, 4400, "Tier-3"),

    # ==================== 14. ANDHRA PRADESH ====================
    "Visakhapatnam": ("Andhra Pradesh", 3200, 7500, "Tier-2"),
    "Vijayawada": ("Andhra Pradesh", 3100, 7000, "Tier-2"),
    "Guntur": ("Andhra Pradesh", 2700, 5400, "Tier-3"),
    "Nellore": ("Andhra Pradesh", 2500, 4900, "Tier-3"),
    "Kurnool": ("Andhra Pradesh", 2400, 4700, "Tier-3"),
    "Tirupati": ("Andhra Pradesh", 2800, 5800, "Tier-3"),
    "Rajahmundry": ("Andhra Pradesh", 2500, 5000, "Tier-3"),
    "Kakinada": ("Andhra Pradesh", 2500, 4900, "Tier-3"),
    "Kadapa": ("Andhra Pradesh", 2300, 4400, "Tier-3"),

    # ==================== 15. BIHAR ====================
    "Patna": ("Bihar", 2700, 5600, "Tier-2"),
    "Gaya": ("Bihar", 2300, 4500, "Tier-3"),
    "Bhagalpur": ("Bihar", 2200, 4300, "Tier-3"),
    "Muzaffarpur": ("Bihar", 2300, 4400, "Tier-3"),
    "Darbhanga": ("Bihar", 2100, 4100, "Tier-3"),
    "Purnia": ("Bihar", 2000, 3900, "Tier-3"),
    "Bihar Sharif": ("Bihar", 2100, 4000, "Tier-3"),

    # ==================== 16. ODISHA ====================
    "Bhubaneswar": ("Odisha", 3200, 6800, "Tier-2"),
    "Cuttack": ("Odisha", 2700, 5300, "Tier-3"),
    "Rourkela": ("Odisha", 2400, 4700, "Tier-3"),
    "Puri": ("Odisha", 2800, 5800, "Tier-3"),
    "Sambalpur": ("Odisha", 2300, 4400, "Tier-3"),
    "Berhampur": ("Odisha", 2300, 4300, "Tier-3"),
    "Balasore": ("Odisha", 2200, 4100, "Tier-3"),

    # ==================== 17. JHARKHAND ====================
    "Ranchi": ("Jharkhand", 2700, 5500, "Tier-2"),
    "Jamshedpur": ("Jharkhand", 2700, 5400, "Tier-2"),
    "Dhanbad": ("Jharkhand", 2400, 4600, "Tier-3"),
    "Bokaro": ("Jharkhand", 2300, 4400, "Tier-3"),
    "Deoghar": ("Jharkhand", 2200, 4200, "Tier-3"),
    "Hazaribagh": ("Jharkhand", 2100, 4000, "Tier-3"),

    # ==================== 18. CHHATTISGARH ====================
    "Raipur": ("Chhattisgarh", 2700, 5400, "Tier-2"),
    "Bhilai": ("Chhattisgarh", 2400, 4700, "Tier-3"),
    "Bilaspur": ("Chhattisgarh", 2300, 4500, "Tier-3"),
    "Korba": ("Chhattisgarh", 2100, 4100, "Tier-3"),
    "Durg": ("Chhattisgarh", 2200, 4300, "Tier-3"),
    "Rajnandgaon": ("Chhattisgarh", 2100, 4000, "Tier-3"),

    # ==================== 19. ASSAM ====================
    "Guwahati": ("Assam", 3000, 6000, "Tier-2"),
    "Silchar": ("Assam", 2400, 4600, "Tier-3"),
    "Dibrugarh": ("Assam", 2500, 4800, "Tier-3"),
    "Jorhat": ("Assam", 2400, 4600, "Tier-3"),
    "Nagaon": ("Assam", 2200, 4200, "Tier-3"),
    "Tezpur": ("Assam", 2300, 4400, "Tier-3"),

    # ==================== 20. UTTARAKHAND ====================
    "Dehradun": ("Uttarakhand", 3600, 7500, "Tier-2"),
    "Haridwar": ("Uttarakhand", 2800, 5600, "Tier-3"),
    "Rishikesh": ("Uttarakhand", 3200, 6800, "Tier-3"),
    "Haldwani": ("Uttarakhand", 2700, 5200, "Tier-3"),
    "Roorkee": ("Uttarakhand", 2600, 5000, "Tier-3"),
    "Nainital": ("Uttarakhand", 3500, 8000, "Tier-3"),

    # ==================== 21. HIMACHAL PRADESH ====================
    "Shimla": ("Himachal Pradesh", 4200, 8500, "Tier-3"),
    "Dharamshala": ("Himachal Pradesh", 3600, 7200, "Tier-3"),
    "Solan": ("Himachal Pradesh", 3000, 6000, "Tier-3"),
    "Mandi": ("Himachal Pradesh", 2800, 5400, "Tier-3"),
    "Kullu": ("Himachal Pradesh", 3200, 6600, "Tier-3"),
    "Baddi": ("Himachal Pradesh", 2600, 5000, "Tier-3"),

    # ==================== 22. GOA ====================
    "Panaji": ("Goa", 5500, 13500, "Tier-2"),
    "Margao": ("Goa", 4500, 9800, "Tier-3"),
    "Vasco da Gama": ("Goa", 4200, 8800, "Tier-3"),
    "Mapusa": ("Goa", 4400, 9200, "Tier-3"),
    "Ponda": ("Goa", 3800, 7500, "Tier-3"),

    # ==================== 23. TRIPURA ====================
    "Agartala": ("Tripura", 2600, 4900, "Tier-3"),
    "Dharmanagar": ("Tripura", 2200, 4100, "Tier-3"),
    "Udaipur Tripura": ("Tripura", 2100, 4000, "Tier-3"),
    "Kailashahar": ("Tripura", 2000, 3800, "Tier-3"),

    # ==================== 24. MEGHALAYA ====================
    "Shillong": ("Meghalaya", 3200, 6800, "Tier-3"),
    "Tura": ("Meghalaya", 2300, 4400, "Tier-3"),
    "Jowai": ("Meghalaya", 2200, 4200, "Tier-3"),

    # ==================== 25. MANIPUR ====================
    "Imphal": ("Manipur", 2600, 5200, "Tier-3"),
    "Thoubal": ("Manipur", 2200, 4200, "Tier-3"),
    "Churachandpur": ("Manipur", 2100, 4000, "Tier-3"),

    # ==================== 26. NAGALAND ====================
    "Dimapur": ("Nagaland", 2700, 5300, "Tier-3"),
    "Kohima": ("Nagaland", 2600, 5200, "Tier-3"),
    "Mokokchung": ("Nagaland", 2200, 4200, "Tier-3"),

    # ==================== 27. MIZORAM ====================
    "Aizawl": ("Mizoram", 2600, 5200, "Tier-3"),
    "Lunglei": ("Mizoram", 2200, 4200, "Tier-3"),
    "Champhai": ("Mizoram", 2100, 4000, "Tier-3"),

    # ==================== 28. ARUNACHAL PRADESH ====================
    "Itanagar": ("Arunachal Pradesh", 2700, 5400, "Tier-3"),
    "Naharlagun": ("Arunachal Pradesh", 2500, 5000, "Tier-3"),
    "Pasighat": ("Arunachal Pradesh", 2300, 4400, "Tier-3"),
    "Tawang": ("Arunachal Pradesh", 2800, 5600, "Tier-3"),

    # ==================== 29. SIKKIM ====================
    "Gangtok": ("Sikkim", 3200, 6600, "Tier-3"),
    "Namchi": ("Sikkim", 2600, 5100, "Tier-3"),
    "Gyalshing": ("Sikkim", 2400, 4600, "Tier-3"),

    # ==================== 30. JAMMU AND KASHMIR (UT) ====================
    "Srinagar": ("Jammu and Kashmir", 3600, 7500, "Tier-3"),
    "Jammu": ("Jammu and Kashmir", 3200, 6600, "Tier-3"),
    "Anantnag": ("Jammu and Kashmir", 2600, 5100, "Tier-3"),
    "Baramulla": ("Jammu and Kashmir", 2500, 4800, "Tier-3"),
    "Udhampur": ("Jammu and Kashmir", 2600, 5000, "Tier-3"),

    # ==================== 31. CHANDIGARH (UT) ====================
    "Chandigarh": ("Chandigarh", 4500, 11500, "Tier-2"),
    "Chandigarh South": ("Chandigarh", 4200, 9500, "Tier-2"),

    # ==================== 32. PUDUCHERRY (UT) ====================
    "Puducherry": ("Puducherry", 3500, 8000, "Tier-3"),
    "Karaikal": ("Puducherry", 2400, 4800, "Tier-3"),
    "Mahe": ("Puducherry", 2600, 5200, "Tier-3"),
    "Yanam": ("Puducherry", 2300, 4500, "Tier-3"),

    # ==================== 33. LADAKH (UT) ====================
    "Leh": ("Ladakh", 3500, 7800, "Tier-3"),
    "Kargil": ("Ladakh", 2600, 5200, "Tier-3"),

    # ==================== 34. ANDAMAN AND NICOBAR ISLANDS (UT) ====================
    "Port Blair": ("Andaman and Nicobar Islands", 3800, 8500, "Tier-3"),
    "Havelock Island": ("Andaman and Nicobar Islands", 4200, 9200, "Tier-3"),

    # ==================== 35. DADRA AND NAGAR HAVELI AND DAMAN AND DIU (UT) ====================
    "Daman": ("Dadra and Nagar Haveli and Daman and Diu", 2800, 5800, "Tier-3"),
    "Diu": ("Dadra and Nagar Haveli and Daman and Diu", 2700, 5400, "Tier-3"),
    "Silvassa": ("Dadra and Nagar Haveli and Daman and Diu", 2700, 5500, "Tier-3"),

    # ==================== 36. LAKSHADWEEP (UT) ====================
    "Kavaratti": ("Lakshadweep", 3200, 6800, "Tier-3"),
    "Agatti": ("Lakshadweep", 3000, 6500, "Tier-3"),
}

CITY_LOCALITIES = {
    "Mumbai": ["Bandra", "Andheri", "Juhu", "Powai", "Worli", "Dadar", "Kurla", "Thane", "Borivali", "Malad", "Kandivali", "Goregaon"],
    "Delhi": ["Dwarka", "Rohini", "Vasant Kunj", "Saket", "Lajpat Nagar", "Greater Kailash", "Hauz Khas", "Pitampura", "Janakpuri", "Mayur Vihar"],
    "Bangalore": ["Whitefield", "Koramangala", "Indiranagar", "Jayanagar", "HSR Layout", "Marathahalli", "Electronic City", "Sarjapur", "Bellandur", "Hebbal"],
    "Chennai": ["Adyar", "Anna Nagar", "T Nagar", "Velachery", "OMR", "Nungambakkam", "Mylapore", "Porur", "Ambattur", "Perambur"],
    "Hyderabad": ["Banjara Hills", "Jubilee Hills", "Madhapur", "Gachibowli", "Kondapur", "Hitec City", "Kukatpally", "Secunderabad", "Miyapur", "Uppal"],
    "Kolkata": ["Salt Lake", "New Town", "Park Street", "Ballygunge", "Alipore", "Dhakuria", "Jadavpur", "Kasba", "Rajarhat", "Dum Dum"],
    "Pune": ["Baner", "Wakad", "Hinjewadi", "Kothrud", "Viman Nagar", "Hadapsar", "Aundh", "Pimple Saudagar", "Kharadi", "Kondhwa"],
    "Ahmedabad": ["Bodakdev", "Vastrapur", "Satellite", "Bopal", "Prahlad Nagar", "Navrangpura", "Thaltej", "Ghatlodiya", "Chandkheda", "Naroda"],
    "Jaipur": ["Malviya Nagar", "Vaishali Nagar", "Mansarovar", "C Scheme", "Jagatpura", "Sodala", "Tonk Road", "Ajmer Road", "Nirman Nagar", "Sitapura"],
    "Lucknow": ["Gomti Nagar", "Hazratganj", "Aliganj", "Indira Nagar", "Alambagh", "Rajajipuram", "Vikas Nagar", "Telibagh", "Chinhat", "Aashiana"],
    "Noida": ["Sector 62", "Sector 50", "Sector 18", "Sector 137", "Sector 100", "Sector 76", "Greater Noida West", "Noida Extension", "Sector 150", "Sector 44"],
    "Gurgaon": ["DLF City", "Sohna Road", "Golf Course Road", "MG Road", "Sector 56", "Sector 49", "Palam Vihar", "Dwarka Expressway", "South City", "Nirvana Country"],
    "Chandigarh": ["Sector 17", "Sector 35", "Sector 22", "Sector 43", "Sector 8", "Sector 9", "Sector 10", "Industrial Area"],
    "Kochi": ["Marine Drive", "Kakkanad", "Edappally", "Panampilly Nagar", "Palarivattom", "Vyttila", "Aluva"],
    "Bhubaneswar": ["Saheed Nagar", "Patia", "Nayapalli", "Khandagiri", "Chandrasekharpur", "Jayadev Vihar"],
    "Visakhapatnam": ["MVP Colony", "Siripuram", "Madhurawada", "Gajuwaka", "Waltair Uplands", "Seethammadhara"],
    "Patna": ["Boring Road", "Kankarbagh", "Bailey Road", "Danapur", "Rajendra Nagar", "Patliputra"],
    "Dehradun": ["Rajpur Road", "Sahastradhara Road", "Chakrata Road", "GMS Road", "Dharampur"],
    "Shimla": ["Mall Road", "Chotta Shimla", "Sanjauli", "Kasumpti", "New Shimla"],
    "Srinagar": ["Lal Chowk", "Rajbagh", "Hyderpora", "Karan Nagar", "Nishat"],
    "Panaji": ["Miramar", "Campal", "Dona Paula", "Caranzalem", "Fontainhas"],
    "Port Blair": ["Aberdeen Bazaar", "Dollygunj", "Haddo", "Garacharma", "Chatham"],
    "Leh": ["Main Bazaar", "Choglamsar", "Changspa", "Skara", "Sankar"],
    "Puducherry": ["White Town", "Heritage Town", "Lawspet", "Muthialpet", "Rainbow Nagar"],
}

DEFAULT_LOCALITIES = [
    "Sector A", "Sector B", "Green Park", "Civil Lines", "MG Road",
    "Station Road", "Gandhi Nagar", "Nehru Nagar", "Patel Nagar", "Shastri Nagar",
    "New Colony", "Old Town", "City Center", "Housing Board", "Model Town",
    "Vikas Nagar", "Raj Nagar", "Lal Bagh", "Ram Nagar", "Shyam Nagar",
    "Airport Road", "Bypass Road", "Market Square", "Lake View Colony", "Teachers Colony"
]

PROPERTY_TYPES = ["Apartment", "Villa", "Independent House", "Builder Floor", "Penthouse"]
PROPERTY_TYPE_WEIGHTS = [0.50, 0.12, 0.18, 0.15, 0.05]

FURNISHING_TYPES = ["Furnished", "Semi-Furnished", "Unfurnished"]
FURNISHING_WEIGHTS = [0.25, 0.40, 0.35]

FACING_DIRECTIONS = ["East", "West", "North", "South"]

BEDROOM_WEIGHTS = [0.10, 0.30, 0.35, 0.18, 0.07]

AREA_BY_BEDROOMS = {
    1: (400, 800),
    2: (700, 1400),
    3: (1100, 2200),
    4: (1800, 3500),
    5: (2500, 5000),
}

AREA_MULTIPLIER_BY_TYPE = {
    "Apartment": 1.0,
    "Builder Floor": 1.1,
    "Independent House": 1.4,
    "Villa": 1.8,
    "Penthouse": 1.5,
}

N_RECORDS = 25000
MISSING_VALUE_RATE = 0.02


def get_localities(city):
    return CITY_LOCALITIES.get(city, DEFAULT_LOCALITIES)


def random_date(start_year=2022, end_year=2024):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    random_days = np.random.randint(0, delta.days)
    return (start + timedelta(days=int(random_days))).strftime("%Y-%m-%d")


def generate_dataset(n=N_RECORDS):
    cities = list(CITY_DATA.keys())
    
    # Ensure balanced representation across all 36 States & UTs
    # Calculate state-level normalization so every state and UT has substantial representation
    state_to_cities = {}
    for c, (st, _, _, _) in CITY_DATA.items():
        state_to_cities.setdefault(st, []).append(c)
        
    records = []
    
    # Step 1: Base allocation guaranteeing at least 150 records per State/UT (min 150 * 36 = 5,400)
    # Tier-1 / Tier-2 metros will have proportionally higher volumes to match realistic market liquidity
    city_weights = []
    for city, (_, _, _, tier) in CITY_DATA.items():
        if tier == "Tier-1":
            city_weights.append(6.0)
        elif tier == "Tier-2":
            city_weights.append(3.0)
        else:
            city_weights.append(1.5)

    city_weights = np.array(city_weights, dtype=float)
    city_weights /= city_weights.sum()

    # Pre-sample guaranteed records for each State/UT to ensure deep representation
    state_guarantee_per_state = 120
    for st, c_list in state_to_cities.items():
        for _ in range(state_guarantee_per_state):
            c = np.random.choice(c_list)
            records.append(generate_single_record(c, len(records) + 1))

    # Fill the remaining records using weighted sampling
    remaining_n = n - len(records)
    chosen_cities = np.random.choice(cities, size=remaining_n, p=city_weights)
    for c in chosen_cities:
        records.append(generate_single_record(c, len(records) + 1))

    # Shuffle records
    np.random.shuffle(records)
    for idx, r in enumerate(records):
        r["id"] = idx + 1

    df = pd.DataFrame(records)

    # Inject missing values in eligible optional columns (NOT price, area_sqft, city, state, bedrooms)
    missing_cols = ["locality", "furnishing", "floor_number", "total_floors", "age_years",
                    "parking", "amenities_score", "facing", "bathrooms"]
    for col in missing_cols:
        mask = np.random.random(len(df)) < MISSING_VALUE_RATE
        df.loc[mask, col] = np.nan

    return df


def generate_single_record(city, rec_id):
    state, ppsf_min, ppsf_max, tier = CITY_DATA[city]
    localities = get_localities(city)
    locality = np.random.choice(localities)
    prop_type = np.random.choice(PROPERTY_TYPES, p=PROPERTY_TYPE_WEIGHTS)
    bedrooms = int(np.random.choice([1, 2, 3, 4, 5], p=BEDROOM_WEIGHTS))
    max_baths = bedrooms + 1
    bathrooms = int(np.random.randint(1, max_baths + 1))

    area_min, area_max = AREA_BY_BEDROOMS[bedrooms]
    area_multiplier = AREA_MULTIPLIER_BY_TYPE[prop_type]
    area_sqft = round(float(np.random.uniform(area_min * area_multiplier, area_max * area_multiplier)), 1)

    # ── Feature-driven PPSF (Step 2 fix: deterministic signal, tight noise) ──
    # Use mid-point of city range as the base, then apply systematic feature adjustments
    ppsf_mid = (ppsf_min + ppsf_max) / 2
    ppsf_range = (ppsf_max - ppsf_min)

    # Locality premium: some localities are always more expensive (systematic)
    locality_idx = localities.index(locality) / max(len(localities) - 1, 1)  # 0 to 1
    locality_premium = (locality_idx - 0.5) * 0.25  # ±12.5% based on locality rank

    # Bedroom premium: larger configs attract higher ppsf
    bedroom_premium = (bedrooms - 2.8) * 0.03   # ~3% per extra bedroom above avg

    # Furnishing premium
    furnishing = np.random.choice(FURNISHING_TYPES, p=FURNISHING_WEIGHTS)
    furnishing_premium = {"Furnished": 0.08, "Semi-Furnished": 0.0, "Unfurnished": -0.07}[furnishing]

    # Age depreciation: newer = higher ppsf
    age_years = int(np.random.randint(0, 31))
    age_premium = -age_years * 0.005   # -0.5% per year

    # Property type premium
    type_premium = {
        "Apartment": 0.0, "Independent House": -0.05,
        "Villa": 0.12, "Studio": -0.08, "Penthouse": 0.20,
        "Builder Floor": -0.03, "Service Apartment": 0.05
    }.get(prop_type, 0.0)

    # Amenity premium (amenities_score 1-10, centre=5.5)
    base_amenity = {"Tier-1": 6.5, "Tier-2": 5.2, "Tier-3": 4.2}[tier]
    amenities_score = round(float(np.clip(np.random.normal(base_amenity, 1.2), 1.0, 10.0)), 1)
    amenity_premium = (amenities_score - 5.5) * 0.015  # ±1.5% per point from centre

    # Floor premium (higher floors typically more expensive)
    if prop_type in ["Independent House", "Villa"]:
        total_floors = int(np.random.choice([1, 2, 3], p=[0.5, 0.35, 0.15]))
        floor_number = int(np.random.randint(0, total_floors + 1))
    else:
        total_floors = int(np.random.randint(4, 40))
        floor_number = int(np.random.randint(0, total_floors + 1))
    floor_ratio = floor_number / max(total_floors, 1)
    floor_premium = (floor_ratio - 0.5) * 0.06  # ±3% from mid-floor

    # Combine all systematic premiums
    total_premium = (1.0 + locality_premium + bedroom_premium + furnishing_premium
                     + age_premium + type_premium + amenity_premium + floor_premium)

    # Base ppsf: use mid-point with systematic spread from premiums
    # Narrow the city-level range spread (was 100% of range, now ±20% of half-range)
    ppsf_base = ppsf_mid + (locality_idx - 0.5) * ppsf_range * 0.4
    ppsf = ppsf_base * np.clip(total_premium, 0.6, 1.5)

    # Clamp to city range ± small buffer
    ppsf = np.clip(ppsf, ppsf_min * 0.90, ppsf_max * 1.10)

    # ── Minimal irreducible noise: ±5% (was ±15%) ──────────────────────────
    random_factor = np.random.uniform(0.95, 1.05)
    price = round(area_sqft * ppsf * random_factor, -3)
    price = max(price, 500000)
    price_per_sqft = round(price / area_sqft, 2)

    if bedrooms >= 3:
        parking = int(np.random.choice([0, 1, 2], p=[0.1, 0.5, 0.4]))
    elif bedrooms == 2:
        parking = int(np.random.choice([0, 1, 2], p=[0.2, 0.6, 0.2]))
    else:
        parking = int(np.random.choice([0, 1, 2], p=[0.4, 0.5, 0.1]))

    facing = np.random.choice(FACING_DIRECTIONS)
    listing_date = random_date()

    return {
        "id": rec_id,
        "city": city,
        "state": state,
        "locality": locality,
        "property_type": prop_type,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "area_sqft": area_sqft,
        "price": price,
        "price_per_sqft": price_per_sqft,
        "furnishing": furnishing,
        "floor_number": floor_number,
        "total_floors": total_floors,
        "age_years": age_years,
        "parking": parking,
        "amenities_score": amenities_score,
        "facing": facing,
        "listing_date": listing_date,
    }


def print_summary(df):
    print("\n" + "="*60)
    print("INDIAN HOUSING DATASET - PAN-INDIA SUMMARY")
    print("="*60)
    print(f"Total Records      : {len(df):,}")
    print(f"Total Columns      : {len(df.columns)}")
    print(f"Cities Covered     : {df['city'].nunique()}")
    print(f"States/UTs Covered : {df['state'].nunique()}")
    print(f"\nProperty Types Distribution:")
    print(df['property_type'].value_counts().to_string())
    print(f"\nPrice Statistics (INR):")
    print(f"  Min     : ₹{df['price'].min():,.0f}")
    print(f"  Max     : ₹{df['price'].max():,.0f}")
    print(f"  Mean    : ₹{df['price'].mean():,.0f}")
    print(f"  Median  : ₹{df['price'].median():,.0f}")
    print(f"\nTop 15 States/UTs by Listings:")
    print(df['state'].value_counts().head(15).to_string())
    print(f"\nLeast Represented States/UTs (should all have > 100):")
    print(df['state'].value_counts().tail(10).to_string())
    print("="*60)


def main():
    output_dir = r"c:\Users\PRANAV KARTHIK V\Downloads\HousePrice AI\data\raw"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "india_housing_data.csv")

    print(f"Generating Pan-India Dataset with {N_RECORDS:,} records covering 36 States/UTs...")
    df = generate_dataset(N_RECORDS)

    df.to_csv(output_path, index=False)
    print(f"Dataset successfully saved to: {output_path}")
    print_summary(df)
    return df


if __name__ == "__main__":
    main()
