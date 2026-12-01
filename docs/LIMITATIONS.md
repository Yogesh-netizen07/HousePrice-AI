# Project Limitations & Academic Disclaimers

## 1. Dataset Limitations
- **Simulated Real Estate Market Data:** The primary dataset was constructed using market price benchmarks from published indices (NHB RESIDEX, RBI Housing Price Index) for educational and research purposes. It models macroscopic price relationships rather than verified deed registry transactions.
- **Urban Concentration:** Organized real estate listings are predominantly concentrated in Tier-1 and Tier-2 municipal corporations. Rural agricultural properties and unorganized rural housing are not captured.
- **Listing vs Transaction Prices:** Listed property advertisements typically feature a 5% to 15% negotiation buffer compared to actual registered circle-rate deed values.

## 2. Machine Learning Model Limitations
- **Micro-Locality Granularity:** While city-level geographic effects are thoroughly captured, localized micro-factors (such as distance to specific metro stations, floor view, proximity to schools, or specific builder reputations) cannot be comprehensively modeled without fine-grained spatial GIS coordinates.
- **Temporal Stationarity:** The models assume stationary macroeconomic conditions. External shocks such as sudden RBI repo rate revisions, municipal property tax shifts, or inflation surges require continuous model retraining.

## 3. Financial Calculator Disclaimer
- The Affordability & EMI Calculator provides educational estimates based on standard 40% debt-to-income banking guidelines. It does not constitute certified banking credit appraisal or formal lending approval.
