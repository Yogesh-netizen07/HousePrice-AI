# Project Abstract

**Project Title:** Analysis and Visualization of House Prices for Understanding Important Factors Affecting Residential Property Values  
**Platform Name:** HousePriceAI – Intelligent Indian Real Estate Analytics and Price Prediction Platform  
**Target Domain:** Real Estate Analytics, Machine Learning, Data Visualization, Full-Stack Web Engineering  

---

### Abstract

Residential real estate constitutes one of the largest personal financial investments for citizens and a pivotal driver of economic capital in India. However, property pricing dynamics remain notoriously opaque due to high regional variance, differing development tiers, complex physical configurations, and inadequate transparency. This project presents **HousePriceAI**, an end-to-end, machine-learning-powered analytics and price estimation platform engineered specifically for the Indian residential housing market.

Covering **68 urban centers across 28 Indian States and Union Territories**, the platform analyzes **15,000 curated property records** to uncover macroeconomic patterns, evaluate affordability metrics, and provide calibrated property valuations. A rigorous data engineering pipeline was established to eliminate target leakage, handle categorical sparsity across cities, and impute missing values through distribution-preserving strategies. Five regression architectures were trained and benchmarked under identical 5-fold cross-validation frameworks: Linear Regression, Decision Tree, Random Forest, HistGradientBoosting, and Gradient Boosting.

The **Gradient Boosting Regressor** achieved superior generalization ability with an **R² score of 0.8180** and an RMSE of ₹7,096,559 on unseen held-out test data. Global and local feature interpretability is incorporated using **SHAP (SHapley Additive exPlanations)**, demonstrating that built-up area (43.2% relative importance), Tier-1 metropolitan centroids (Mumbai, Bangalore, Delhi contributing over 30%), and bathroom-to-bedroom ratios are the primary determinants of property value. Furthermore, the platform integrates conformal prediction intervals to express valuation uncertainty, an interactive national Plotly geographic heatmap, a side-by-side comparative property evaluation engine, an educational loan EMI and affordability simulator, and what-if parameter sensitivity analysis.

HousePriceAI is delivered as a lightweight, production-ready system utilizing a **FastAPI** backend and a modern **Vanilla JavaScript SPA** frontend requiring zero external cloud dependencies.
