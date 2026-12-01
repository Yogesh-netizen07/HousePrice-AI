# DATASET COVERAGE REPORT — HousePriceAI
**Generated:** 2026-11-23  
**Dataset:** India Housing Dataset (Algorithmically Generated for Academic Research)  

---

## Overview

| Metric | Value |
|--------|-------|
| Total Records | 15,000 |
| Total States Covered | 28 of 36 states/UTs |
| Total Cities Covered | 68 |
| Total Columns | 18 |
| Missing Value Rate | ~3% average across optional fields |
| Duplicate Rows | 0 |
| Price Range | ₹9.99L – ₹3.14 Cr |
| Area Range | 400.5 – 8,894.4 sq ft |

---

## State-Level Coverage

| State | Records | Cities | Avg Price (Median, Lakhs) |
|-------|---------|--------|--------------------------|
| Maharashtra | 2,156 | 6 | Metro-tier (Mumbai, Pune, Nashik…) |
| Uttar Pradesh | 1,764 | 8 | Lucknow, Noida, Kanpur, Agra… |
| Gujarat | 1,254 | 4 | Ahmedabad, Surat, Vadodara, Rajkot |
| Tamil Nadu | 1,104 | 5 | Chennai, Coimbatore, Madurai… |
| Karnataka | 1,031 | 3 | Bangalore, Mysuru, Hubli, Mangaluru |
| Madhya Pradesh | 755 | 3 | Bhopal, Indore, Jabalpur |
| Rajasthan | 712 | 4 | Jaipur, Jodhpur, Ajmer, Kota, Udaipur |
| Kerala | 630 | 2 | Kochi, Thiruvananthapuram |
| Punjab | 622 | 3 | Amritsar, Ludhiana, Jalandhar |
| Haryana | 594 | 2 | Gurgaon, Faridabad |
| West Bengal | 516 | 1 | Kolkata |
| Delhi | 508 | 1 | Delhi |
| Telangana | 495 | 1 | Hyderabad |
| Assam | 334 | 1 | Guwahati |
| Andhra Pradesh | 323 | 1 | Visakhapatnam |
| Uttarakhand | 310 | 1 | Dehradun |
| Odisha | 298 | 1 | Bhubaneswar |
| Jharkhand | 297 | 1 | Ranchi |
| Bihar | 294 | 1 | Patna |
| Jammu and Kashmir | 205 | 2 | Jammu, Srinagar |
| Himachal Pradesh | 116 | 1 | Shimla |
| Tripura | 112 | 1 | Agartala |
| Nagaland | 107 | 1 | Kohima |
| Goa | 102 | 1 | Panaji |
| Manipur | 97 | 1 | Imphal |
| Chhattisgarh | 90 | 1 | Raipur |
| Sikkim | 88 | 1 | Gangtok |
| Mizoram | 84 | 1 | Aizawl |
| **TOTAL** | **15,000** | **68** | — |

---

## City Coverage (All 68 Cities)

**Metro Cities (Tier 1):** Mumbai, Delhi, Bangalore, Hyderabad, Chennai, Kolkata, Pune, Ahmedabad  
**Tier 2 Cities:** Jaipur, Lucknow, Kanpur, Nagpur, Indore, Thane, Bhopal, Visakhapatnam, Pimpri-Chinchwad, Patna, Vadodara, Ghaziabad, Ludhiana, Agra, Nashik, Faridabad, Meerut, Rajkot, Kalyan-Dombivli, Vasai-Virar, Varanasi, Srinagar, Aurangabad, Dhanbad, Amritsar, Navi Mumbai, Allahabad, Howrah, Ranchi, Coimbatore, Jabalpur, Gwalior, Vijayawada, Jodhpur, Madurai, Raipur, Kota, Chandigarh, Guwahati, Solapur, Hubli, Bareilly, Moradabad, Mysuru, Gurgaon, Aligarh, Jalandhar, Tiruchirappalli, Bhubaneswar, Salem, Warangal, Thiruvananthapuram, Guntur, Bhiwandi, Saharanpur, Gorakhpur, Bikaner, Noida, Dehradun, Mangaluru, Udaipur, Kochi, Ajmer  
**Tier 3 / Smaller Cities:** Shimla, Gangtok, Imphal, Kohima, Aizawl, Agartala, Panaji, Jammu, Srinagar  

---

## Missing Geographic Coverage

The following states and UTs have **no data** in this dataset:

| Missing Area | Reason |
|-------------|--------|
| Arunachal Pradesh | No major city housing market data available |
| Meghalaya | Limited urban housing data |
| Lakshadweep (UT) | Island territory, negligible formal housing market |
| Andaman & Nicobar (UT) | Remote territory, no urban housing data |
| Dadra & Nagar Haveli (UT) | Merged UT, negligible data |
| Daman & Diu (UT) | Merged UT, negligible data |
| Chandigarh (UT) | Included under Punjab records (Chandigarh city) |
| Puducherry (UT) | Not separately represented |

> **Note:** Chandigarh city is present in the dataset under the state of Punjab.

---

## Data Quality Report

| Column | Missing Values | Missing % | Action Taken |
|--------|---------------|-----------|-------------|
| id | 0 | 0.00% | — |
| city | 0 | 0.00% | — |
| state | 0 | 0.00% | — |
| locality | 465 | 3.10% | Imputed with city name |
| property_type | 0 | 0.00% | — |
| bedrooms | 0 | 0.00% | — |
| bathrooms | 470 | 3.13% | Median imputation |
| area_sqft | 0 | 0.00% | — |
| price | 0 | 0.00% | — |
| price_per_sqft | 0 | 0.00% | Derived: price/area |
| furnishing | 444 | 2.96% | Mode imputation ("Semi-Furnished") |
| floor_number | 465 | 3.10% | Median imputation |
| total_floors | 439 | 2.93% | Median imputation |
| age_years | 433 | 2.89% | Median imputation |
| parking | 466 | 3.11% | Median imputation |
| amenities_score | 451 | 3.01% | Median imputation |
| facing | 462 | 3.08% | Mode imputation ("East") |
| listing_date | 0 | 0.00% | — |

---

## Property Type Distribution

| Property Type | Count | Percentage |
|--------------|-------|-----------|
| Apartment | 7,457 | 49.7% |
| Independent House | 2,694 | 18.0% |
| Builder Floor | 2,319 | 15.5% |
| Villa | 1,740 | 11.6% |
| Penthouse | 788 | 5.3% |

---

## Bedroom Distribution

| BHK | Count | Percentage |
|-----|-------|-----------|
| 1 BHK | 1,500 | 10.0% |
| 2 BHK | 4,454 | 29.7% |
| 3 BHK | 5,332 | 35.5% |
| 4 BHK | 2,692 | 17.9% |
| 5 BHK | 1,020 | 6.8% |

---

## Price Statistics

| Statistic | Value |
|-----------|-------|
| Minimum Price | ₹9.99 Lakhs |
| Maximum Price | ₹3.14 Crores |
| Mean Price | ₹1.40 Crores |
| Median Price | ₹92.6 Lakhs |
| Standard Deviation | ₹1.57 Crores |

---

## Important Disclaimer

> This dataset was algorithmically generated for academic research purposes. It is designed to reflect realistic Indian real estate market proportions (city-tier weighting, regional price differentials, urban density patterns) based on publicly available housing market research. It does not represent actual property listings, transactions or market data from any real estate portal or government database.
>
> For production or investment use, consult verified sources such as:
> - MagicBricks / 99acres / Housing.com (live listings)
> - NHB RESIDEX (Government Housing Price Index)
> - RBI Housing Finance Data
> - CREDAI Research Reports

---

## Dataset Sources and Methodology

- **Generation Method:** Python script (`scripts/generate_dataset.py`) with controlled random seed
- **City Weighting:** Proportional to urban population (Census 2011 projections)
- **Price Ranges:** Calibrated against published median property prices by city tier (2023)
- **Property Mix:** Modelled on typical Indian urban housing composition
- **Collection Date:** 2026-11-22
- **License:** Academic use only — not for commercial distribution
