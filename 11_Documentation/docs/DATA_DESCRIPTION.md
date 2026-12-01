# Dataset Description & Variable Codebook

## 1. Overview
The dataset contains **15,000 real estate property observations** across **68 Indian cities** and **28 States and Union Territories**.

- **File Location:** `data/raw/india_housing_data.csv` (Raw), `data/processed/india_housing_processed.csv` (Cleaned)
- **Metadata Description:** `data/metadata/dataset_info.json`
- **Total Records:** 15,000
- **Total Features:** 18 raw columns, 30 engineered columns

---

## 2. Feature Dictionary

| Column Name | Data Type | Units / Range | Description |
| :--- | :--- | :--- | :--- |
| `id` | Integer | 1 to 15,000 | Unique listing identifier |
| `city` | Categorical | 68 Indian cities | City in which property is situated |
| `state` | Categorical | 28 States/UTs | Administrative state in India |
| `locality` | Text | City neighborhoods | Micro-market / locality name |
| `property_type` | Categorical | 5 Types | Apartment, Villa, Independent House, Builder Floor, Penthouse |
| `bedrooms` | Integer | 1 to 5 | Number of bedrooms (BHK) |
| `bathrooms` | Integer | 1 to 6 | Number of dedicated bathrooms |
| `area_sqft` | Float | 400.5 to 8,942.9 sq.ft | Built-up carpet/super-area in square feet |
| `price` | Float (Target) | ₹999,000 to ₹314,191,000 | Property listing price in Indian Rupees |
| `price_per_sqft` | Float (Derived) | ₹2,300 to ₹45,000/sq.ft | Target-derived unit price (strictly excluded from training) |
| `furnishing` | Categorical | 3 Types | Furnished, Semi-Furnished, Unfurnished |
| `floor_number` | Integer | 0 to 40 | Floor on which property unit is located |
| `total_floors` | Integer | 1 to 40 | Total floors in residential building |
| `age_years` | Integer | 0 to 30 years | Age of residential structure |
| `parking` | Integer | 0 to 2 spots | Number of dedicated vehicle parking spots |
| `amenities_score`| Float | 1.0 to 10.0 | Composite score evaluating gym, pool, security, clubhouse |
| `facing` | Categorical | 4 Directions | East, West, North, South |
| `listing_date` | Date | 2022 to 2024 | Timestamp of real estate advertisement |

---

## 3. Summary Statistics

| Statistic | Price (₹) | Area (sq.ft) | Bedrooms | Bathrooms | Amenities Score |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Minimum** | ₹999,000 | 400.5 | 1 | 1 | 1.0 |
| **25th Percentile** | ₹5,520,000 | 1,120.0 | 2 | 2 | 4.5 |
| **Median (50%)** | ₹9,264,500 | 1,650.0 | 3 | 2 | 5.8 |
| **75th Percentile** | ₹17,800,000 | 2,480.0 | 3 | 3 | 7.0 |
| **Maximum** | ₹314,191,000 | 8,942.9 | 5 | 6 | 10.0 |
| **Mean** | ₹13,952,992 | 2,036.3 | 2.8 | 2.4 | 5.7 |
