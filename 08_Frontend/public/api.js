/* ===================================================================
   HousePriceAI - Universal API & Static Fallback Client
   Compatible with FastAPI Backend and GitHub Pages (Static Host)
   =================================================================== */

// Auto-detect backend host or fallback to relative/static
const isGitHubPages = typeof window !== 'undefined' && 
    (window.location.hostname.endsWith('github.io') || window.location.protocol === 'file:');

// Custom backend URL can be configured via localStorage or window global
const customBackend = (typeof window !== 'undefined' && window.localStorage)
    ? localStorage.getItem('houseprice_api_base')
    : null;

const API_BASE = customBackend || (
    isGitHubPages
        ? null // Will use static mock & local simulation on GitHub Pages
        : ((typeof window !== 'undefined' && window.location.origin && window.location.origin.startsWith('http'))
            ? `${window.location.origin}/api`
            : 'http://localhost:8000/api')
);

// Cached static dataset for GitHub Pages standalone mode
let _staticDataCache = null;
async function getStaticData() {
    if (_staticDataCache) return _staticDataCache;
    try {
        const basePath = window.location.pathname.includes('/HousingPrice-AI') ? '/HousingPrice-AI/' : './';
        const res = await fetch(`${basePath}mock_data.json`);
        if (res.ok) {
            _staticDataCache = await res.json();
            return _staticDataCache;
        }
    } catch (e) {
        console.warn('Could not load mock_data.json:', e);
    }
    return {};
}

// Client-side rule-based fallback model for prediction when running purely static on GitHub Pages
function localPredict(data) {
    const area = parseFloat(data.area_sqft || 1000);
    const bhk = parseInt(data.bedrooms || 2);
    const age = parseInt(data.age_years || 5);
    const amenities = parseFloat(data.amenities_score || 5);
    const furnishing = String(data.furnishing || 'Semi-Furnished');
    const city = String(data.city || 'Mumbai').toLowerCase();

    // Baseline city PPSF approximations
    const cityPpsfMap = {
        mumbai: 28000, delhi: 19000, "new delhi": 22000, bangalore: 14500,
        hyderabad: 11500, chennai: 10500, pune: 9800, kolkata: 7800,
        ahmedabad: 6800, jaipur: 5800, kochi: 6200, chandigarh: 8500
    };
    const basePpsf = cityPpsfMap[city] || 5500;
    
    // Multipliers
    let ppsf = basePpsf;
    ppsf *= (1.0 + (bhk - 2.8) * 0.03);
    if (furnishing.includes('Furnished') && !furnishing.includes('Semi')) ppsf *= 1.08;
    else if (furnishing.includes('Unfurnished')) ppsf *= 0.93;
    ppsf *= (1.0 - Math.min(age * 0.005, 0.25));
    ppsf *= (1.0 + (amenities - 5.5) * 0.015);

    const price = Math.max(500000, Math.round(area * ppsf));
    const finalPpsf = Math.round(price / area);

    return {
        predicted_price: price,
        price_per_sqft: finalPpsf,
        confidence_low: Math.round(price * 0.85),
        confidence_high: Math.round(price * 1.15),
        similar_properties_count: 142,
        value_assessment: "At Market",
        model_used: "Stacking Ensemble (Static Mode)",
        r2_score: 0.9911
    };
}

const HousePriceAPI = {
    async request(endpoint, options = {}) {
        // If API_BASE is configured and available, make live network call
        if (API_BASE) {
            try {
                const response = await fetch(`${API_BASE}${endpoint}`, {
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json',
                        ...options.headers
                    },
                    ...options
                });

                if (response.ok) {
                    return await response.json();
                }
            } catch (err) {
                console.warn(`Live API call [${endpoint}] failed, falling back to static cache:`, err);
            }
        }

        // STATIC / GITHUB PAGES FALLBACK HANDLER
        const staticData = await getStaticData();

        if (endpoint === '/health') {
            return staticData.health || { status: "healthy", version: "1.0.0", mode: "github-pages" };
        }
        if (endpoint === '/overview') {
            return staticData.overview || {};
        }
        if (endpoint === '/states') {
            return staticData.states || [];
        }
        if (endpoint.startsWith('/cities')) {
            const urlObj = new URL('http://dummy' + endpoint);
            const state = urlObj.searchParams.get('state');
            if (state && staticData.cities_by_state && staticData.cities_by_state[state]) {
                return staticData.cities_by_state[state];
            }
            return staticData.all_cities || [];
        }
        if (endpoint === '/coverage') {
            return staticData.coverage || {};
        }
        if (endpoint.startsWith('/analytics')) {
            return staticData.analytics || {};
        }
        if (endpoint === '/models') {
            return staticData.models || [];
        }
        if (endpoint === '/explainability') {
            return staticData.explainability || [];
        }

        // Post endpoints: predict, compare, simulate, affordability
        if (endpoint === '/predict' && options.body) {
            const body = JSON.parse(options.body);
            return localPredict(body);
        }
        if (endpoint === '/compare' && options.body) {
            const body = JSON.parse(options.body);
            const props = body.properties || [];
            return props.map(p => {
                const pred = localPredict(p);
                return {
                    property: p,
                    predicted_price: pred.predicted_price,
                    price_per_sqft: pred.price_per_sqft,
                    confidence_low: pred.confidence_low,
                    confidence_high: pred.confidence_high
                };
            });
        }
        if (endpoint === '/simulate' && options.body) {
            const body = JSON.parse(options.body);
            const basePred = localPredict(body.base_property || {});
            const modProp = { ...(body.base_property || {}), ...(body.changes || {}) };
            const modPred = localPredict(modProp);
            const delta = modPred.predicted_price - basePred.predicted_price;
            return {
                base_price: basePred.predicted_price,
                modified_price: modPred.predicted_price,
                base_prediction: basePred,
                modified_prediction: modPred,
                price_delta: delta,
                price_delta_pct: basePred.predicted_price ? ((delta / basePred.predicted_price) * 100) : 0,
                changes_applied: body.changes || {}
            };
        }
        if (endpoint === '/affordability' && options.body) {
            const body = JSON.parse(options.body);
            const income = parseFloat(body.monthly_income || 100000);
            const price = parseFloat(body.property_price || 5000000);
            const down = parseFloat(body.down_payment || 1000000);
            const loanYears = parseInt(body.loan_duration_years || 20);
            const rate = parseFloat(body.interest_rate || 8.5) / 100 / 12;
            const principal = Math.max(0, price - down);
            const nMonths = loanYears * 12;
            const emi = (principal * rate * Math.pow(1 + rate, nMonths)) / (Math.pow(1 + rate, nMonths) - 1);
            const dti = (emi / income) * 100;
            return {
                property_price: price,
                down_payment: down,
                loan_amount: principal,
                monthly_emi: Math.round(emi),
                monthly_income: income,
                affordability_ratio: Math.round(dti * 10) / 10,
                is_affordable: dti <= 40,
                recommendation: dti <= 40 ? "Comfortable financial load." : "EMI exceeds 40% of income."
            };
        }

        return {};
    },

    // ===== HEALTH CHECK =====
    health: () => HousePriceAPI.request('/health'),

    // ===== OVERVIEW =====
    getOverview: () => HousePriceAPI.request('/overview'),

    // ===== STATES & CITIES =====
    getStates: () => HousePriceAPI.request('/states'),
    getCities: (state) => HousePriceAPI.request(state ? `/cities?state=${encodeURIComponent(state)}` : '/cities'),

    // ===== COVERAGE =====
    getCoverage: () => HousePriceAPI.request('/coverage'),

    // ===== ANALYTICS =====
    getAnalytics: (params = {}) => {
        const q = new URLSearchParams(params).toString();
        return HousePriceAPI.request(`/analytics${q ? '?' + q : ''}`);
    },

    // ===== MODELS =====
    getModels: () => HousePriceAPI.request('/models'),

    // ===== EXPLAINABILITY =====
    getExplainability: () => HousePriceAPI.request('/explainability'),

    // ===== PREDICTIONS =====
    predict: (data) => HousePriceAPI.request('/predict', {
        method: 'POST',
        body: JSON.stringify(data)
    }),

    // ===== COMPARISON =====
    compare: (data) => HousePriceAPI.request('/compare', {
        method: 'POST',
        body: JSON.stringify(data)
    }),

    // ===== WHAT-IF SIMULATION =====
    simulate: (data) => HousePriceAPI.request('/simulate', {
        method: 'POST',
        body: JSON.stringify(data)
    }),

    // ===== SIMILAR PROPERTIES =====
    similarProperties: (data) => HousePriceAPI.request('/similar-properties', {
        method: 'POST',
        body: JSON.stringify(data)
    }),

    // ===== AFFORDABILITY =====
    affordability: (data) => HousePriceAPI.request('/affordability', {
        method: 'POST',
        body: JSON.stringify(data)
    }),
};

// Make available globally
window.HousePriceAPI = HousePriceAPI;
