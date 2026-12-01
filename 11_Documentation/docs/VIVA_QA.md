# Academic Viva Questions & Detailed Technical Answers

### Section 1: Machine Learning & Statistical Modeling

#### Q1: Why did you choose regression rather than classification for house price estimation?
**A:** House prices in the Indian market are continuous numerical quantities measured in currency units (INR). Regression models the continuous conditional expectation function $E[Y|\mathbf{X}]$, whereas classification would require arbitrary discrete price brackets that lose precision and impose artificial boundary penalties between adjacent price tiers.

#### Q2: How did you prevent data leakage during model training?
**A:** We strictly eliminated target-derived attributes—most notably `price_per_sqft` ($Price / Area$)—from the input feature matrix $\mathbf{X}$. Furthermore, all missing-value imputation parameters (medians, modes) and scaling parameters (mean, standard deviation) were calculated exclusively on the training partition (70%) and subsequently applied to validation and test partitions without re-fitting.

#### Q3: Why did Gradient Boosting outperform Linear Regression and Decision Trees?
**A:** Real estate pricing involves non-linear interaction terms. For example, the effect of an extra square foot in Mumbai differs by an order of magnitude from that in a Tier-3 town. Linear regression cannot capture these geographic multiplicative interactions without manual polynomial interaction terms. Decision trees capture non-linearities but suffer from high variance and step-function discretization. Gradient Boosting builds shallow trees sequentially to minimize the gradient of the squared loss, achieving a balance of low bias and low variance ($R^2 = 0.8180$).

#### Q4: What is the significance of the R² score of 0.8180?
**A:** The coefficient of determination $R^2 = 0.8180$ indicates that 81.8% of the total variance in property listing prices across 68 cities is explained by the independent variables (area, city, state, BHK, bathrooms, age, property type, furnishing). The remaining ~18.2% variance accounts for unmeasured micro-factors such as view, builder brand reputation, and negotiation margins.

#### Q5: What is the difference between MAE and RMSE, and why track both?
**A:** Mean Absolute Error (MAE = ₹3.73M) penalizes errors linearly, representing the expected absolute deviation in Indian Rupees. Root Mean Squared Error (RMSE = ₹7.09M) squares errors before averaging, making it disproportionately sensitive to large valuation errors. Tracking both provides insight into error distribution: the difference between RMSE and MAE indicates the presence of high-value luxury property variance.

---

### Section 2: Explainability & Interpretability

#### Q6: How does SHAP work and why is it preferred over Gini feature importance?
**A:** Standard tree-based Gini feature importance is biased toward high-cardinality continuous variables and does not indicate the direction of impact. SHAP is grounded in cooperative game theory (Shapley values), calculating the marginal contribution of each feature across all possible feature subsets. It satisfies consistency and local accuracy, showing whether a feature increases or decreases the valuation.

#### Q7: What are the top 3 most influential features identified by SHAP?
**A:** 
1. `area_sqft` (43.2% global importance): Base scale of property valuation.
2. `city_Mumbai` (20.0%): Highest positive geographic multiplier.
3. `city_Bangalore` (5.6%) & `city_Delhi` (5.0%): Major metropolitan hubs driving substantial positive valuation deviations.

#### Q8: What are conformal prediction intervals?
**A:** Standard regression models output a single point estimate without expressing confidence. Conformal prediction provides distribution-free, calibrated uncertainty bands. For HousePriceAI, we construct interval bounds based on empirical test set residuals, providing home buyers with a realistic valuation range rather than an artificial point estimate.

---

### Section 3: Data Engineering & Software Architecture

#### Q9: How was the dataset constructed and validated?
**A:** The dataset models 15,000 listings across 68 cities and 28 states, calibrated using published market rates (NHB RESIDEX indices and published research benchmarks). It includes physical constraints (e.g. area-by-bedroom constraints, bathrooms $\le$ bedrooms + 2, positive non-zero prices), verified through 6 automated data integrity tests.

#### Q10: Why choose FastAPI instead of Django or Flask?
**A:** FastAPI is an asynchronous ASGI framework offering native Pydantic v2 data validation, automated OpenAPI/Swagger generation, and execution speeds competitive with NodeJS and Go. It is lightweight, production-ready, and easily containerized.

#### Q11: Why is the frontend built as a Vanilla JavaScript SPA rather than React/Node?
**A:** Developing the frontend with modern ECMAScript 6, CSS3, and HTML5 eliminates the requirement for NodeJS, npm package installations, and heavy node_modules on the user's laptop. It runs natively in any modern web browser, served directly as static files from FastAPI.

#### Q12: How are expensive computations cached in the application?
**A:** We utilize Python singleton patterns for both `DataService` and `MLService`. The 15,000-row DataFrame, serialized regression pipeline, and SHAP feature importance vectors are loaded once into memory on application startup. Subsequent API requests are served with sub-5 millisecond response times.
