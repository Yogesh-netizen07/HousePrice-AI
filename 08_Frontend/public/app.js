/* ===================================================================
   PropMetric India — Main Application Engine (app.js)
   Enterprise Single Page Application for Real Estate Valuation & Analytics
   =================================================================== */

// Utility Helpers
const Utils = {
    formatINR(num, compact = false) {
        if (num === null || num === undefined || isNaN(num)) return '₹0';
        const val = Number(num);
        if (compact) {
            if (val >= 10000000) {
                return '₹' + (val / 10000000).toFixed(2) + ' Cr';
            } else if (val >= 100000) {
                return '₹' + (val / 100000).toFixed(2) + ' L';
            }
        }
        return '₹' + Math.round(val).toLocaleString('en-IN');
    },

    formatNumber(num, decimals = 1) {
        if (num === null || num === undefined || isNaN(num)) return '0';
        return Number(num).toLocaleString('en-IN', { maximumFractionDigits: decimals });
    },

    showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        if (!container) return;
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        
        let iconClass = 'info-circle';
        if (type === 'success') iconClass = 'check-circle';
        if (type === 'error') iconClass = 'circle-exclamation';
        if (type === 'warning') iconClass = 'triangle-exclamation';

        toast.innerHTML = `<i class="fas fa-${iconClass}"></i> <span>${message}</span>`;
        container.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(8px)';
            setTimeout(() => toast.remove(), 350);
        }, 3800);
    }
};

// Application Controller & State
class PropMetricApp {
    constructor() {
        this.contentEl = document.getElementById('pageContent');
        this.pageTitleEl = document.getElementById('pageTitle');
        this.apiStatusText = document.getElementById('apiStatusText');
        this.apiStatusDot = document.querySelector('#apiStatus .status-dot');
        this.themeToggleBtn = document.getElementById('themeToggle');
        this.themeLabel = document.getElementById('themeLabel');
        
        this.statesCache = [];
        this.citiesByStateCache = {};
        this.currentPage = 'home';

        this.init();
    }

    async init() {
        this.initTheme();
        this.setupNavigation();
        this.checkAPIHealth();
        
        // Refresh API status every 30 seconds
        setInterval(() => this.checkAPIHealth(), 30000);

        // Preload national state catalog
        try {
            this.statesCache = await HousePriceAPI.getStates();
        } catch (e) {
            console.warn('Initial states catalog loading deferred.');
        }

        // Setup routing
        window.addEventListener('hashchange', () => this.handleRoute());
        this.handleRoute();
    }

    /* ----------------------------------------------------------------------
       Theme Engine (Light / Dark Switcher)
       ---------------------------------------------------------------------- */
    initTheme() {
        // Enforce Light theme by default unless explicitly set to 'dark' by user
        const savedTheme = localStorage.getItem('propmetric_theme');
        const activeTheme = (savedTheme === 'dark') ? 'dark' : 'light';

        this.applyTheme(activeTheme);

        if (this.themeToggleBtn) {
            this.themeToggleBtn.addEventListener('click', () => {
                const current = document.documentElement.getAttribute('data-theme') || 'light';
                const next = (current === 'dark') ? 'light' : 'dark';
                
                this.applyTheme(next);
                localStorage.setItem('propmetric_theme', next);
                
                Utils.showToast(
                    next === 'dark' ? 'Switched to Dark Mode' : 'Switched to Light Mode',
                    'info'
                );

                // Instantly re-render active page to synchronize charts and layouts
                this.handleRoute();
            });
        }
    }

    applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        
        if (this.themeToggleBtn) {
            if (theme === 'dark') {
                // Currently in dark mode: button offers to switch to Light
                if (this.themeLabel) this.themeLabel.textContent = 'Light Mode';
                this.themeToggleBtn.setAttribute('title', 'Switch to Light Mode (Click to change background to light)');
            } else {
                // Currently in light mode: button offers to switch to Dark
                if (this.themeLabel) this.themeLabel.textContent = 'Dark Mode';
                this.themeToggleBtn.setAttribute('title', 'Switch to Dark Mode (Click to change background to dark)');
            }
        }
    }

    /* ----------------------------------------------------------------------
       Navigation & Layout
       ---------------------------------------------------------------------- */
    setupNavigation() {
        const sidebar = document.getElementById('sidebar');
        const sidebarToggle = document.getElementById('sidebarToggle');
        const menuToggle = document.getElementById('menuToggle');
        const backdrop = document.getElementById('sidebarBackdrop');

        if (sidebarToggle && sidebar) {
            sidebarToggle.addEventListener('click', () => {
                sidebar.classList.toggle('collapsed');
            });
        }

        if (menuToggle && sidebar) {
            menuToggle.addEventListener('click', () => {
                sidebar.classList.toggle('active');
                if (backdrop) backdrop.classList.toggle('active');
            });
        }

        if (backdrop && sidebar) {
            backdrop.addEventListener('click', () => {
                sidebar.classList.remove('active');
                backdrop.classList.remove('active');
            });
        }

        // Close mobile drawer on link click
        document.querySelectorAll('.sidebar-nav .nav-link').forEach(link => {
            link.addEventListener('click', () => {
                if (window.innerWidth <= 900 && sidebar) {
                    sidebar.classList.remove('active');
                    if (backdrop) backdrop.classList.remove('active');
                }
            });
        });
    }

    async checkAPIHealth() {
        try {
            const health = await HousePriceAPI.health();
            if (this.apiStatusText) this.apiStatusText.textContent = 'Engine Active';
            if (this.apiStatusDot) {
                this.apiStatusDot.className = 'status-dot online';
            }
        } catch (e) {
            if (this.apiStatusText) this.apiStatusText.textContent = 'Engine Offline';
            if (this.apiStatusDot) {
                this.apiStatusDot.className = 'status-dot offline';
            }
        }
    }

    setActiveNav(page) {
        document.querySelectorAll('.nav-link').forEach(link => {
            if (link.dataset.page === page) {
                link.classList.add('active');
            } else {
                link.classList.remove('active');
            }
        });
    }

    handleRoute() {
        const hash = window.location.hash || '#/home';
        const page = hash.replace('#/', '').split('?')[0] || 'home';
        this.currentPage = page;
        this.setActiveNav(page);

        switch (page) {
            case 'home':
                this.renderHome();
                break;
            case 'dashboard':
                this.renderDashboard();
                break;
            case 'predict':
                this.renderPredict();
                break;
            case 'explorer':
                this.renderExplorer();
                break;
            case 'compare':
                this.renderCompare();
                break;
            case 'affordability':
                this.renderAffordability();
                break;
            case 'simulator':
                this.renderSimulator();
                break;
            case 'explainability':
                this.renderExplainability();
                break;
            case 'coverage':
                this.renderCoverage();
                break;
            case 'models':
                this.renderModels();
                break;
            case 'about':
                this.renderAbout();
                break;
            case 'methodology':
                this.renderMethodology();
                break;
            default:
                this.renderHome();
        }
    }

    // =========================================================================
    // 1. PAGE: NATIONAL OVERVIEW
    // =========================================================================
    async renderHome() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'National Overview';
        this.contentEl.innerHTML = `
            <section class="executive-hero">
                <div class="hero-pill-badge">
                    <i class="fas fa-layer-group"></i> Hedonic Price Index • 68 Urban Markets
                </div>
                <h1 class="hero-headline">PropMetric India — National Real Estate Valuation & Market Intelligence</h1>
                <p class="hero-subheadline">
                    Empirical econometric models, cross-market density metrics, and calibrated hedonic valuation pipelines covering 28 Indian States and 68 Urban Centroids.
                </p>
                <div class="hero-action-buttons">
                    <a href="#/predict" class="btn btn-primary">
                        <i class="fas fa-calculator"></i> Property Valuation Engine
                    </a>
                    <a href="#/dashboard" class="btn btn-secondary">
                        <i class="fas fa-map-location-dot"></i> Interactive Market Heatmap
                    </a>
                    <a href="#/explorer" class="btn btn-secondary">
                        <i class="fas fa-city"></i> City Explorer
                    </a>
                </div>
            </section>

            <div class="kpi-grid" id="homeKpiGrid">
                <div class="kpi-card">
                    <div class="kpi-top">
                        <span class="kpi-label">Analyzed Inventory</span>
                        <div class="kpi-icon-wrap"><i class="fas fa-building"></i></div>
                    </div>
                    <div class="kpi-value" id="kpiRecords">15,000</div>
                    <div class="kpi-footer">
                        <span class="kpi-trend positive"><i class="fas fa-circle-check"></i> Cleaned Sample</span>
                        <span>Across Urban India</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <span class="kpi-label">Geographic Scope</span>
                        <div class="kpi-icon-wrap"><i class="fas fa-map-pin"></i></div>
                    </div>
                    <div class="kpi-value" id="kpiGeo">68 Cities</div>
                    <div class="kpi-footer">
                        <span class="kpi-trend neutral"><i class="fas fa-location-arrow"></i> 36 States & UTs</span>
                        <span>Tier 1, 2 & 3 Metros</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <span class="kpi-label">National Median Value</span>
                        <div class="kpi-icon-wrap"><i class="fas fa-indian-rupee-sign"></i></div>
                    </div>
                    <div class="kpi-value" id="kpiMedian">₹92.6 L</div>
                    <div class="kpi-footer">
                        <span class="kpi-trend positive"><i class="fas fa-arrow-trend-up"></i> Calibrated</span>
                        <span>Median Benchmark</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <span class="kpi-label">Average Rate / Sq.Ft</span>
                        <div class="kpi-icon-wrap"><i class="fas fa-ruler-combined"></i></div>
                    </div>
                    <div class="kpi-value" id="kpiRate">₹6,854</div>
                    <div class="kpi-footer">
                        <span class="kpi-trend neutral"><i class="fas fa-chart-pie"></i> Weighted</span>
                        <span>National Mean</span>
                    </div>
                </div>
            </div>

            <div class="card full-width">
                <div class="card-header">
                    <h3><i class="fas fa-chart-simple"></i> Empirical Real Estate Market Intelligence</h3>
                </div>
                <div class="card-body">
                    <div id="homeInsightsList" style="display: flex; flex-direction: column; gap: 0.85rem;">
                        <p class="text-muted">Loading calibrated econometric insights...</p>
                    </div>
                </div>
            </div>
        `;

        try {
            const overview = await HousePriceAPI.getOverview();
            
            const kpiRecords = document.getElementById('kpiRecords');
            const kpiGeo = document.getElementById('kpiGeo');
            const kpiMedian = document.getElementById('kpiMedian');
            const kpiRate = document.getElementById('kpiRate');

            if (kpiRecords) kpiRecords.textContent = Utils.formatNumber(overview.total_records, 0);
            if (kpiGeo) kpiGeo.textContent = `${overview.total_cities} Cities`;
            if (kpiMedian) kpiMedian.textContent = Utils.formatINR(overview.median_price_india, true);
            if (kpiRate) kpiRate.textContent = Utils.formatINR(overview.avg_price_per_sqft_india);

            const analytics = await HousePriceAPI.getAnalytics();
            const insightsEl = document.getElementById('homeInsightsList');
            if (insightsEl && analytics.insights && analytics.insights.length) {
                insightsEl.innerHTML = analytics.insights.map(i => `
                    <div style="display: flex; align-items: flex-start; gap: 0.75rem; padding: 0.75rem 1rem; border-radius: 8px; background: var(--bg-surface-secondary); font-size: 0.88rem; color: var(--text-secondary);">
                        <i class="fas fa-circle-check" style="color: var(--primary); margin-top: 2px;"></i>
                        <span>${i}</span>
                    </div>
                `).join('');
            }
        } catch (e) {
            console.error('Home rendering error:', e);
        }
    }

    // =========================================================================
    // 2. PAGE: MARKET HEATMAP & DISTRIBUTIONS
    // =========================================================================
    async renderDashboard() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Market Heatmap & Analytics';
        this.contentEl.innerHTML = `
            <div style="display: flex; flex-direction: column; gap: 1.5rem;">
                <div class="card full-width">
                    <div class="card-header" style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.75rem;">
                        <div>
                            <h3><i class="fas fa-map-location-dot"></i> Interactive India Real Estate Choropleth Map (36 States & UTs)</h3>
                            <p style="font-size: 0.82rem; color: var(--text-muted); margin-top: 0.2rem;">Hover over any state for summary metrics or click a state to explore city-level housing data.</p>
                        </div>
                        <div class="map-metric-toggle" id="mapMetricToggle">
                            <button type="button" class="map-metric-btn active" data-metric="avg_price_inr">Avg House Price (₹)</button>
                            <button type="button" class="map-metric-btn" data-metric="avg_price_per_sqft">Avg Rate (₹/sq.ft.)</button>
                        </div>
                    </div>
                    <div class="card-body" style="padding: 1rem;">
                        <div class="geo-map-layout">
                            <div id="indiaMapContainer" class="india-leaflet-map"></div>
                            <div id="stateExplorerPanel" class="state-explorer-panel">
                                <div style="text-align: center; padding: 2rem 1rem; color: var(--text-muted);">
                                    <i class="fas fa-hand-pointer" style="font-size: 1.8rem; margin-bottom: 0.75rem; color: var(--primary);"></i>
                                    <h4 style="color: var(--text-primary); margin-bottom: 0.4rem;">Select a State on the Map</h4>
                                    <p style="font-size: 0.85rem;">Click any state boundary to inspect average house prices, price per sq.ft., and city-wise housing statistics.</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="chart-row">
                    <div class="card">
                        <div class="card-header">
                            <h3><i class="fas fa-chart-column"></i> Top Urban Centers by Median Valuation</h3>
                        </div>
                        <div class="card-body">
                            <div id="cityPriceBarChart" style="height: 360px;"></div>
                        </div>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <h3><i class="fas fa-chart-pie"></i> Inventory Distribution by Property Type</h3>
                        </div>
                        <div class="card-body">
                            <div id="propertyTypePieChart" style="height: 360px;"></div>
                        </div>
                    </div>
                </div>

                <div class="chart-row">
                    <div class="card">
                        <div class="card-header">
                            <h3><i class="fas fa-chart-area"></i> National Valuation Distribution</h3>
                        </div>
                        <div class="card-body">
                            <div id="priceDistChart" style="height: 360px;"></div>
                        </div>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <h3><i class="fas fa-bed"></i> Bedroom Configuration vs. Valuation</h3>
                        </div>
                        <div class="card-body">
                            <div id="bhkPriceChart" style="height: 360px;"></div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        try {
            const analytics = await HousePriceAPI.getAnalytics();
            let currentMetric = 'avg_price_inr';
            let selectedStateName = null;

            const renderStateDetails = async (stateObj) => {
                const panel = document.getElementById('stateExplorerPanel');
                if (!panel || !stateObj) return;
                selectedStateName = stateObj.state;

                const avgPrice = stateObj.avg_price_inr || (stateObj.avg_price * 100000);
                const medPrice = stateObj.median_price_inr || (stateObj.avg_price * 100000);
                const avgPpsf = stateObj.avg_price_per_sqft || 0;

                panel.innerHTML = `
                    <div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem;">
                        <div>
                            <span class="badge badge-info" style="margin-bottom:0.3rem;">State / UT Selected</span>
                            <h3 style="margin:0; font-size:1.15rem; color:var(--text-primary);">${stateObj.state}</h3>
                        </div>
                        <a href="#/predict" class="btn btn-primary" style="padding:0.4rem 0.75rem; font-size:0.78rem;">
                            <i class="fas fa-calculator"></i> Predict
                        </a>
                    </div>
                    <div class="state-kpi-grid">
                        <div class="state-kpi-box">
                            <div class="state-kpi-label">Avg House Price</div>
                            <div class="state-kpi-value">${Utils.formatINR(avgPrice)}</div>
                        </div>
                        <div class="state-kpi-box">
                            <div class="state-kpi-label">Median Price</div>
                            <div class="state-kpi-value">${Utils.formatINR(medPrice)}</div>
                        </div>
                        <div class="state-kpi-box">
                            <div class="state-kpi-label">Avg Rate / Sq.Ft.</div>
                            <div class="state-kpi-value">₹${Math.round(avgPpsf).toLocaleString('en-IN')}</div>
                        </div>
                        <div class="state-kpi-box">
                            <div class="state-kpi-label">Dataset Coverage</div>
                            <div class="state-kpi-value">${stateObj.cities_count || '—'} Cities · ${stateObj.count.toLocaleString('en-IN')}</div>
                        </div>
                    </div>
                    <div>
                        <h4 style="font-size:0.85rem; margin-bottom:0.5rem; color:var(--text-secondary);">
                            <i class="fas fa-city"></i> Cities in ${stateObj.state}
                        </h4>
                        <div id="stateCitiesContainer" style="font-size:0.82rem; color:var(--text-muted);">Loading city data...</div>
                    </div>
                `;

                try {
                    const cities = await HousePriceAPI.getCities(stateObj.state);
                    const cBox = document.getElementById('stateCitiesContainer');
                    if (cBox && Array.isArray(cities) && cities.length) {
                        const sortedCities = [...cities].sort((a, b) => (b.avg_price || 0) - (a.avg_price || 0));
                        cBox.innerHTML = `
                            <table class="data-table" style="font-size:0.8rem;">
                                <thead>
                                    <tr>
                                        <th>City</th>
                                        <th>Avg Price</th>
                                        <th>₹/Sq.Ft.</th>
                                        <th>Listings</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${sortedCities.map(c => `
                                        <tr>
                                            <td><b>${c.city}</b></td>
                                            <td>${Utils.formatINR(c.avg_price)}</td>
                                            <td>₹${Math.round(c.avg_price_per_sqft || 0).toLocaleString('en-IN')}</td>
                                            <td>${(c.total_properties || c.count || 0).toLocaleString('en-IN')}</td>
                                        </tr>
                                    `).join('')}
                                </tbody>
                            </table>
                        `;
                    } else if (cBox) {
                        cBox.textContent = 'No city breakdown available.';
                    }
                } catch (err) {
                    const cBox = document.getElementById('stateCitiesContainer');
                    if (cBox) cBox.textContent = 'Could not load city breakdown.';
                }
            };

            const drawMap = () => {
                if (analytics.state_geo_data) {
                    HousePriceCharts.createIndiaMap('indiaMapContainer', analytics.state_geo_data, {
                        metric: currentMetric,
                        selectedState: selectedStateName,
                        onStateSelect: (stateObj) => {
                            renderStateDetails(stateObj);
                            drawMap();
                        }
                    });
                }
            };

            // 1. Interactive India Choropleth Map + Default state preview
            if (analytics.state_geo_data && analytics.state_geo_data.length) {
                const defaultState = analytics.state_geo_data.find(s => s.state === 'Maharashtra') || analytics.state_geo_data[0];
                selectedStateName = defaultState.state;
                renderStateDetails(defaultState);
                drawMap();
            }

            // Metric toggle buttons
            const toggleWrap = document.getElementById('mapMetricToggle');
            if (toggleWrap) {
                toggleWrap.querySelectorAll('.map-metric-btn').forEach(btn => {
                    btn.addEventListener('click', () => {
                        toggleWrap.querySelectorAll('.map-metric-btn').forEach(b => b.classList.remove('active'));
                        btn.classList.add('active');
                        currentMetric = btn.dataset.metric;
                        drawMap();
                    });
                });
            }

            // 2. City Bar Chart
            if (analytics.city_prices) {
                const cities = analytics.city_prices.cities.slice(0, 10);
                const prices = analytics.city_prices.prices.slice(0, 10).map(p => p * 100000);
                HousePriceCharts.createBarChart('cityPriceBarChart', cities, prices, 'Median Valuation (INR)');
            }
            // 3. Property Type Pie Chart
            if (analytics.property_type_dist) {
                HousePriceCharts.createPieChart('propertyTypePieChart', analytics.property_type_dist.types, analytics.property_type_dist.counts, 'Market Share Breakdown');
            }
            // 4. Price Distribution Histogram
            if (analytics.price_distribution) {
                const values = analytics.price_distribution.values.map(v => v * 100000);
                HousePriceCharts.createHistogram('priceDistChart', values, 'Property Valuation Distribution');
            }
            // 5. BHK vs Price (Multi-color bars)
            if (analytics.bhk_prices) {
                const bhkLabels = analytics.bhk_prices.bhk.map(b => `${b} BHK`);
                const bhkPrices = analytics.bhk_prices.prices.map(p => p * 100000);
                HousePriceCharts.createBarChart('bhkPriceChart', bhkLabels, bhkPrices, 'Median Value by Configuration');
            }
        } catch (e) {
            console.error('Dashboard render error:', e);
            Utils.showToast('Failed to load chart analytics.', 'error');
        }
    }

    // =========================================================================
    // 3. PAGE: PROPERTY VALUATION / APPRAISAL ENGINE
    // =========================================================================
    async renderPredict() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Property Valuation Engine';
        this.contentEl.innerHTML = `
            <div class="two-column-layout">
                <!-- Specification Input Form -->
                <div class="card">
                    <div class="card-header">
                        <h3><i class="fas fa-sliders"></i> Property Parameters & Specifications</h3>
                    </div>
                    <div class="card-body">
                        <form id="predictionForm">
                            <div class="form-row">
                                <div class="form-group">
                                    <label for="predState">State *</label>
                                    <select id="predState" required class="form-control">
                                        <option value="">Select State</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="predCity">City *</label>
                                    <select id="predCity" required class="form-control" disabled>
                                        <option value="">Select State First</option>
                                    </select>
                                </div>
                            </div>

                            <div class="form-row">
                                <div class="form-group">
                                    <label for="predPropType">Property Type</label>
                                    <select id="predPropType" class="form-control">
                                        <option value="Apartment">Apartment</option>
                                        <option value="Independent House">Independent House</option>
                                        <option value="Villa">Villa</option>
                                        <option value="Builder Floor">Builder Floor</option>
                                        <option value="Penthouse">Penthouse</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="predArea">Carpet Area (sq.ft) *</label>
                                    <input type="number" id="predArea" class="form-control" value="1250" min="200" max="25000" required>
                                </div>
                            </div>

                            <div class="form-row">
                                <div class="form-group">
                                    <label for="predBedrooms">Bedrooms (BHK) *</label>
                                    <select id="predBedrooms" class="form-control">
                                        <option value="1">1 BHK</option>
                                        <option value="2">2 BHK</option>
                                        <option value="3" selected>3 BHK</option>
                                        <option value="4">4 BHK</option>
                                        <option value="5">5 BHK</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="predBathrooms">Bathrooms *</label>
                                    <select id="predBathrooms" class="form-control">
                                        <option value="1">1</option>
                                        <option value="2">2</option>
                                        <option value="3" selected>3</option>
                                        <option value="4">4</option>
                                    </select>
                                </div>
                            </div>

                            <div class="form-row">
                                <div class="form-group">
                                    <label for="predFurnishing">Furnishing Status</label>
                                    <select id="predFurnishing" class="form-control">
                                        <option value="Semi-Furnished">Semi-Furnished</option>
                                        <option value="Furnished">Fully Furnished</option>
                                        <option value="Unfurnished">Unfurnished</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="predAge">Property Age (Years)</label>
                                    <input type="number" id="predAge" class="form-control" value="4" min="0" max="50">
                                </div>
                            </div>

                            <div class="form-row">
                                <div class="form-group">
                                    <label for="predFloor">Floor Level</label>
                                    <input type="number" id="predFloor" class="form-control" value="4" min="0" max="60">
                                </div>
                                <div class="form-group">
                                    <label for="predTotalFloors">Total Floors</label>
                                    <input type="number" id="predTotalFloors" class="form-control" value="14" min="1" max="80">
                                </div>
                            </div>

                            <div class="form-row">
                                <div class="form-group">
                                    <label for="predParking">Covered Parking Slots</label>
                                    <select id="predParking" class="form-control">
                                        <option value="0">0</option>
                                        <option value="1" selected>1 Slot</option>
                                        <option value="2">2 Slots</option>
                                        <option value="3">3+ Slots</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label for="predAmenities">Amenities Index (1 to 10)</label>
                                    <input type="number" id="predAmenities" class="form-control" value="7.5" min="1" max="10" step="0.5">
                                </div>
                            </div>

                            <button type="submit" id="btnPredict" class="btn btn-primary btn-block" style="margin-top: 0.5rem; padding: 0.85rem;">
                                <i class="fas fa-calculator"></i> Calculate Property Valuation
                            </button>
                        </form>
                    </div>
                </div>

                <!-- Valuation Certificate Result Area -->
                <div id="predictResultContainer" class="card">
                    <div class="card-header">
                        <h3><i class="fas fa-certificate"></i> Valuation Appraisal Summary</h3>
                    </div>
                    <div class="card-body" style="display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 380px; text-align: center; color: var(--text-muted);">
                        <i class="fas fa-building" style="font-size: 2.5rem; color: var(--border-color); margin-bottom: 1rem;"></i>
                        <h4 style="color: var(--text-primary); margin-bottom: 0.4rem;">Awaiting Property Parameters</h4>
                        <p style="font-size: 0.88rem; max-width: 320px;">Select location and specifications on the left to calculate an institutional hedonic market valuation.</p>
                    </div>
                </div>
            </div>
        `;

        await this.populateStateCityDropdowns('predState', 'predCity');

        const form = document.getElementById('predictionForm');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.executePrediction();
        });
    }

    async populateStateCityDropdowns(stateSelectId, citySelectId) {
        const stateSelect = document.getElementById(stateSelectId);
        const citySelect = document.getElementById(citySelectId);
        if (!stateSelect || !citySelect) return;

        if (!this.statesCache || !this.statesCache.length) {
            try {
                this.statesCache = await HousePriceAPI.getStates();
            } catch (err) {
                console.error('Error fetching states catalog:', err);
            }
        }

        stateSelect.innerHTML = '<option value="">Select State</option>' +
            this.statesCache.map(s => `<option value="${s.state}">${s.state} (${s.cities_count} cities)</option>`).join('');

        stateSelect.addEventListener('change', async () => {
            const selectedState = stateSelect.value;
            if (!selectedState) {
                citySelect.innerHTML = '<option value="">Select State First</option>';
                citySelect.disabled = true;
                return;
            }

            citySelect.disabled = false;
            citySelect.innerHTML = '<option value="">Loading cities...</option>';

            try {
                if (!this.citiesByStateCache[selectedState]) {
                    this.citiesByStateCache[selectedState] = await HousePriceAPI.getCities(selectedState);
                }
                const cities = this.citiesByStateCache[selectedState];
                citySelect.innerHTML = '<option value="">Select City</option>' +
                    cities.map(c => `<option value="${c.city}">${c.city}</option>`).join('');
            } catch (err) {
                citySelect.innerHTML = '<option value="">Error loading cities</option>';
            }
        });
    }

    async executePrediction() {
        const resultContainer = document.getElementById('predictResultContainer');
        const btnPredict = document.getElementById('btnPredict');

        const payload = {
            state: document.getElementById('predState').value,
            city: document.getElementById('predCity').value,
            property_type: document.getElementById('predPropType').value,
            area_sqft: parseFloat(document.getElementById('predArea').value),
            bedrooms: parseInt(document.getElementById('predBedrooms').value),
            bathrooms: parseInt(document.getElementById('predBathrooms').value),
            furnishing: document.getElementById('predFurnishing').value,
            age_years: parseInt(document.getElementById('predAge').value) || 0,
            floor_number: parseInt(document.getElementById('predFloor').value) || 1,
            total_floors: parseInt(document.getElementById('predTotalFloors').value) || 5,
            parking: parseInt(document.getElementById('predParking').value) || 1,
            amenities_score: parseFloat(document.getElementById('predAmenities').value) || 5.0,
            facing: 'East'
        };

        if (!payload.state || !payload.city) {
            Utils.showToast('Please specify both state and city.', 'warning');
            return;
        }

        btnPredict.disabled = true;
        btnPredict.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Estimating Market Valuation...';

        try {
            const res = await HousePriceAPI.predict(payload);

            const topDrivers = (res.top_features || []).slice(0, 4);

            resultContainer.innerHTML = `
                <div class="card-header">
                    <h3><i class="fas fa-certificate"></i> Valuation Appraisal Summary</h3>
                    <span class="cert-badge calibrated"><i class="fas fa-check-circle"></i> Calibrated Estimate</span>
                </div>
                <div class="card-body">
                    <div class="valuation-certificate">
                        <div class="valuation-highlight">
                            <div class="valuation-price">${Utils.formatINR(res.predicted_price, true)}</div>
                            <div class="valuation-rate">${Utils.formatINR(res.predicted_price)} (${Utils.formatINR(res.price_per_sqft)} / sq.ft)</div>
                        </div>

                        <div class="confidence-band">
                            <div class="confidence-title">
                                <i class="fas fa-shield-halved"></i> 90% Statistical Confidence Interval
                            </div>
                            <div class="confidence-range">
                                <span><small>Lower Bound</small>${Utils.formatINR(res.confidence_low, true)}</span>
                                <i class="fas fa-arrow-right" style="color: var(--text-muted); font-size: 0.8rem;"></i>
                                <span style="text-align: right;"><small>Upper Bound</small>${Utils.formatINR(res.confidence_high, true)}</span>
                            </div>
                        </div>

                        <div class="market-benchmark">
                            <div class="benchmark-title">${res.value_assessment}</div>
                            <div class="benchmark-sub">
                                Calibrated against observed listings in ${payload.city}.
                                ${res.city_median_price ? ` City Median: <b>${Utils.formatINR(res.city_median_price, true)}</b>.` : ''}
                            </div>
                        </div>

                        ${topDrivers.length ? `
                            <div class="attribution-section">
                                <div class="attribution-title">Key Valuation Influencers (SHAP)</div>
                                ${topDrivers.map(d => {
                                    const pct = Math.min(100, Math.round(d.importance * 100));
                                    const cleanName = d.feature.replace(/_/g, ' ').replace('city ', '').replace('state ', '');
                                    return `
                                        <div class="attribution-row">
                                            <span class="attr-name" title="${d.feature}">${cleanName}</span>
                                            <div class="attr-bar-container">
                                                <div class="attr-bar-fill" style="width: ${pct}%;"></div>
                                            </div>
                                            <span class="attr-val">${pct}%</span>
                                        </div>
                                    `;
                                }).join('')}
                            </div>
                        ` : ''}

                        <div class="academic-disclaimer">
                            <i class="fas fa-circle-info" style="color: var(--primary);"></i>
                            Hedonic econometric estimate generated using Gradient Boosting (R² = ${res.r2_score.toFixed(3)}) trained on 15,000 national market listings.
                        </div>
                    </div>
                </div>
            `;
            Utils.showToast('Property valuation calculated successfully.', 'success');
        } catch (e) {
            console.error('Appraisal failed:', e);
            Utils.showToast(e.message || 'Valuation calculation failed.', 'error');
        } finally {
            btnPredict.disabled = false;
            btnPredict.innerHTML = '<i class="fas fa-calculator"></i> Calculate Property Valuation';
        }
    }

    // =========================================================================
    // 4. PAGE: CITY & STATE EXPLORER
    // =========================================================================
    async renderExplorer() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'City & State Explorer';
        this.contentEl.innerHTML = `
            <div style="display: flex; flex-direction: column; gap: 1.5rem;">
                <div class="card">
                    <div class="card-body" style="padding: 1.25rem;">
                        <div class="form-row" style="margin-bottom: 0;">
                            <div class="form-group" style="margin-bottom: 0;">
                                <label for="explorerState">Filter by State</label>
                                <select id="explorerState" class="form-control">
                                    <option value="">All 36 States & UTs Across India</option>
                                </select>
                            </div>
                            <div class="form-group" style="margin-bottom: 0;">
                                <label for="explorerSearch">Search City</label>
                                <input type="text" id="explorerSearch" class="form-control" placeholder="Search city name (e.g., Pune, Mumbai, Bangalore)...">
                            </div>
                        </div>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3><i class="fas fa-city"></i> National Real Estate Metrics (68 Cities)</h3>
                    </div>
                    <div class="table-responsive">
                        <table class="data-table" id="cityExplorerTable">
                            <thead>
                                <tr>
                                    <th>City</th>
                                    <th>State</th>
                                    <th>Listings Sample</th>
                                    <th>Median Valuation</th>
                                    <th>Average Rate / sq.ft</th>
                                    <th>Average Area</th>
                                    <th>Primary Property Asset</th>
                                </tr>
                            </thead>
                            <tbody id="cityTableBody">
                                <tr><td colspan="7" style="text-align: center; padding: 2rem;">Loading national city catalog...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        `;

        try {
            const states = await HousePriceAPI.getStates();
            const stateSelect = document.getElementById('explorerState');
            if (stateSelect) {
                stateSelect.innerHTML += states.map(s => `<option value="${s.state}">${s.state}</option>`).join('');
            }

            let allCities = await HousePriceAPI.getCities();

            const renderCityRows = (cities) => {
                const tbody = document.getElementById('cityTableBody');
                if (!tbody) return;
                if (!cities.length) {
                    tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; padding: 2rem; color: var(--text-muted);">No matching urban centers found.</td></tr>';
                    return;
                }
                tbody.innerHTML = cities.map(c => `
                    <tr>
                        <td><b>${c.city}</b></td>
                        <td>${c.state}</td>
                        <td>${c.total_properties.toLocaleString()} listings</td>
                        <td><b>${Utils.formatINR(c.median_price, true)}</b> <small style="color: var(--text-muted);">(${Utils.formatINR(c.median_price)})</small></td>
                        <td>${Utils.formatINR(c.avg_price_per_sqft)} / sq.ft</td>
                        <td>${Utils.formatNumber(c.avg_area_sqft, 0)} sq.ft</td>
                        <td><span class="badge badge-info">${c.popular_property_type}</span></td>
                    </tr>
                `).join('');
            };

            renderCityRows(allCities);

            stateSelect.addEventListener('change', async () => {
                const val = stateSelect.value;
                const filtered = val ? await HousePriceAPI.getCities(val) : await HousePriceAPI.getCities();
                allCities = filtered;
                renderCityRows(allCities);
            });

            const searchInput = document.getElementById('explorerSearch');
            searchInput.addEventListener('input', () => {
                const term = searchInput.value.toLowerCase().trim();
                const matched = allCities.filter(c => c.city.toLowerCase().includes(term) || c.state.toLowerCase().includes(term));
                renderCityRows(matched);
            });
        } catch (e) {
            console.error('Explorer error:', e);
        }
    }

    // =========================================================================
    // 5. PAGE: PROPERTY COMPARISON ENGINE
    // =========================================================================
    async renderCompare() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Comparative Property Analysis';
        this.contentEl.innerHTML = `
            <div style="display: flex; flex-direction: column; gap: 1.5rem;">
                <div class="comparison-columns">
                    <!-- Option A -->
                    <div class="card">
                        <div class="card-header">
                            <h3><i class="fas fa-building"></i> Benchmark Property A</h3>
                        </div>
                        <div class="card-body">
                            <div class="form-group"><label>State</label><select id="cmpStateA" class="form-control"></select></div>
                            <div class="form-group"><label>City</label><select id="cmpCityA" class="form-control"></select></div>
                            <div class="form-group"><label>Asset Type</label>
                                <select id="cmpTypeA" class="form-control">
                                    <option value="Apartment">Apartment</option>
                                    <option value="Villa">Villa</option>
                                    <option value="Independent House">Independent House</option>
                                </select>
                            </div>
                            <div class="form-group"><label>Configuration</label>
                                <select id="cmpBhkA" class="form-control">
                                    <option value="2">2 BHK</option>
                                    <option value="3" selected>3 BHK</option>
                                    <option value="4">4 BHK</option>
                                </select>
                            </div>
                            <div class="form-group"><label>Carpet Area (sq.ft)</label><input type="number" id="cmpAreaA" class="form-control" value="1400"></div>
                        </div>
                    </div>

                    <!-- Option B -->
                    <div class="card">
                        <div class="card-header">
                            <h3><i class="fas fa-building"></i> Target Property B</h3>
                        </div>
                        <div class="card-body">
                            <div class="form-group"><label>State</label><select id="cmpStateB" class="form-control"></select></div>
                            <div class="form-group"><label>City</label><select id="cmpCityB" class="form-control"></select></div>
                            <div class="form-group"><label>Asset Type</label>
                                <select id="cmpTypeB" class="form-control">
                                    <option value="Apartment" selected>Apartment</option>
                                    <option value="Villa">Villa</option>
                                    <option value="Independent House">Independent House</option>
                                </select>
                            </div>
                            <div class="form-group"><label>Configuration</label>
                                <select id="cmpBhkB" class="form-control">
                                    <option value="2">2 BHK</option>
                                    <option value="3">3 BHK</option>
                                    <option value="4" selected>4 BHK</option>
                                </select>
                            </div>
                            <div class="form-group"><label>Carpet Area (sq.ft)</label><input type="number" id="cmpAreaB" class="form-control" value="2100"></div>
                        </div>
                    </div>
                </div>

                <div style="display: flex; justify-content: center;">
                    <button id="btnRunCompare" class="btn btn-primary" style="padding: 0.85rem 2.5rem; font-size: 0.95rem;">
                        <i class="fas fa-scale-balanced"></i> Execute Comparative Valuation
                    </button>
                </div>

                <div id="compareResultsArea"></div>
            </div>
        `;

        await this.populateStateCityDropdowns('cmpStateA', 'cmpCityA');
        await this.populateStateCityDropdowns('cmpStateB', 'cmpCityB');

        document.getElementById('btnRunCompare').addEventListener('click', async () => {
            const stateA = document.getElementById('cmpStateA').value;
            const cityA = document.getElementById('cmpCityA').value;
            const stateB = document.getElementById('cmpStateB').value;
            const cityB = document.getElementById('cmpCityB').value;

            if (!stateA || !cityA || !stateB || !cityB) {
                Utils.showToast('Please select state and city for both properties.', 'warning');
                return;
            }

            const pA = {
                state: stateA,
                city: cityA,
                property_type: document.getElementById('cmpTypeA').value,
                bedrooms: parseInt(document.getElementById('cmpBhkA').value),
                bathrooms: Math.max(1, parseInt(document.getElementById('cmpBhkA').value)),
                area_sqft: parseFloat(document.getElementById('cmpAreaA').value),
                furnishing: 'Semi-Furnished',
                age_years: 3
            };

            const pB = {
                state: stateB,
                city: cityB,
                property_type: document.getElementById('cmpTypeB').value,
                bedrooms: parseInt(document.getElementById('cmpBhkB').value),
                bathrooms: Math.max(1, parseInt(document.getElementById('cmpBhkB').value)),
                area_sqft: parseFloat(document.getElementById('cmpAreaB').value),
                furnishing: 'Semi-Furnished',
                age_years: 3
            };

            try {
                const res = await HousePriceAPI.compare({ properties: [pA, pB] });
                const rA = res[0];
                const rB = res[1];

                const diffPrice = rB.predicted_price - rA.predicted_price;
                const diffPct = (diffPrice / rA.predicted_price) * 100;

                const areaAreaDiff = pB.area_sqft - pA.area_sqft;

                document.getElementById('compareResultsArea').innerHTML = `
                    <div class="card compare-summary-card">
                        <div class="card-header" style="background: transparent; border-bottom: 1px solid var(--border-color); padding: 0 0 1rem;">
                            <h3><i class="fas fa-chart-line"></i> Comparative Assessment Summary</h3>
                        </div>
                        <div style="padding-top: 1.25rem;">
                            <div class="compare-header-row">
                                <div>
                                    <div style="font-size: 0.8rem; font-weight: 600; text-transform: uppercase; color: var(--text-muted);">Property A (${cityA})</div>
                                    <div class="compare-val">${Utils.formatINR(rA.predicted_price, true)}</div>
                                    <div style="font-size: 0.85rem; color: var(--text-muted);">${Utils.formatINR(rA.price_per_sqft)} / sq.ft</div>
                                </div>
                                <div>
                                    <div class="compare-delta" style="color: ${diffPrice >= 0 ? 'var(--primary)' : 'var(--danger)'};">
                                        ${diffPrice >= 0 ? '+' : ''}${Utils.formatINR(diffPrice, true)} (${diffPct.toFixed(1)}%)
                                    </div>
                                    <div style="font-size: 0.72rem; color: var(--text-muted); margin-top: 0.3rem;">Variance Delta (B vs A)</div>
                                </div>
                                <div>
                                    <div style="font-size: 0.8rem; font-weight: 600; text-transform: uppercase; color: var(--text-muted);">Property B (${cityB})</div>
                                    <div class="compare-val">${Utils.formatINR(rB.predicted_price, true)}</div>
                                    <div style="font-size: 0.85rem; color: var(--text-muted);">${Utils.formatINR(rB.price_per_sqft)} / sq.ft</div>
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            } catch (err) {
                Utils.showToast(err.message || 'Comparison failed.', 'error');
            }
        });
    }

    // =========================================================================
    // 6. PAGE: HOUSING AFFORDABILITY & EMI CALCULATOR
    // =========================================================================
    async renderAffordability() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Housing Affordability & EMI Calculator';
        this.contentEl.innerHTML = `
            <div class="two-column-layout">
                <div class="card">
                    <div class="card-header">
                        <h3><i class="fas fa-wallet"></i> Financial Eligibility Parameters</h3>
                    </div>
                    <div class="card-body">
                        <form id="affordabilityForm">
                            <div class="form-group">
                                <label for="affIncome">Monthly Net Household Income (INR) *</label>
                                <input type="number" id="affIncome" class="form-control" value="120000" min="15000" step="5000" required>
                            </div>
                            <div class="form-group">
                                <label for="affDown">Available Capital / Down Payment (INR) *</label>
                                <input type="number" id="affDown" class="form-control" value="1500000" min="0" step="50000" required>
                            </div>
                            <div class="form-row">
                                <div class="form-group">
                                    <label for="affTenure">Loan Duration (Years)</label>
                                    <input type="number" id="affTenure" class="form-control" value="20" min="5" max="30">
                                </div>
                                <div class="form-group">
                                    <label for="affRate">Annual Lending Rate (%)</label>
                                    <input type="number" id="affRate" class="form-control" value="8.5" min="4" max="18" step="0.1">
                                </div>
                            </div>
                            <div class="form-group">
                                <label for="affPropertyPrice">Target Property Valuation (Optional)</label>
                                <input type="number" id="affPropertyPrice" class="form-control" placeholder="Leave blank to compute maximum loan eligibility">
                            </div>
                            <button type="submit" class="btn btn-primary btn-block" style="margin-top: 0.5rem; padding: 0.85rem;">
                                <i class="fas fa-calculator"></i> Evaluate Affordability & Debt Capacity
                            </button>
                        </form>
                    </div>
                </div>

                <div class="card" id="affordabilityResultArea">
                    <div class="card-header">
                        <h3><i class="fas fa-file-invoice-dollar"></i> Underwriting Analysis</h3>
                    </div>
                    <div class="card-body" style="display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 340px; text-align: center; color: var(--text-muted);">
                        <i class="fas fa-landmark" style="font-size: 2.5rem; color: var(--border-color); margin-bottom: 1rem;"></i>
                        <h4 style="color: var(--text-primary); margin-bottom: 0.4rem;">Financial Capacity Assessment</h4>
                        <p style="font-size: 0.88rem; max-width: 320px;">Input household income and savings on the left to evaluate debt sustainability based on conservative 40% EMI banking standards.</p>
                    </div>
                </div>
            </div>

            <div class="card full-width" style="margin-top: 1.5rem;">
                <div class="card-header">
                    <h3><i class="fas fa-chart-column"></i> Annual Loan Amortization Schedule</h3>
                </div>
                <div class="card-body">
                    <div id="amortizationChartContainer" style="height: 380px;"></div>
                </div>
            </div>
        `;

        const form = document.getElementById('affordabilityForm');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const income = parseFloat(document.getElementById('affIncome').value);
            const down = parseFloat(document.getElementById('affDown').value);
            const tenure = parseInt(document.getElementById('affTenure').value);
            const rate = parseFloat(document.getElementById('affRate').value);
            const propPriceVal = document.getElementById('affPropertyPrice').value;
            const property_price = propPriceVal ? parseFloat(propPriceVal) : null;

            try {
                const res = await HousePriceAPI.affordability({
                    monthly_income: income,
                    down_payment: down,
                    loan_duration_years: tenure,
                    interest_rate: rate,
                    property_price: property_price
                });

                const resultArea = document.getElementById('affordabilityResultArea');
                resultArea.innerHTML = `
                    <div class="card-header">
                        <h3><i class="fas fa-file-invoice-dollar"></i> Underwriting Analysis</h3>
                        <span class="badge ${res.is_affordable ? 'badge-success' : 'badge-danger'}">
                            ${res.is_affordable ? 'Within Banking Limits (Affordable)' : 'Elevated Debt Burden'}
                        </span>
                    </div>
                    <div class="card-body">
                        <div class="valuation-highlight">
                            <div class="valuation-price">${Utils.formatINR(res.monthly_emi)}</div>
                            <div class="valuation-rate">Estimated Monthly EMI (Debt Service: ${res.affordability_ratio}% of Income)</div>
                        </div>

                        <div class="affordability-stats-grid">
                            <div class="aff-stat-box">
                                <div class="aff-stat-lbl">Max Purchase Budget</div>
                                <div class="aff-stat-num" style="color: var(--primary);">${Utils.formatINR(res.max_property_budget, true)}</div>
                            </div>
                            <div class="aff-stat-box">
                                <div class="aff-stat-lbl">Eligible Principal</div>
                                <div class="aff-stat-num">${Utils.formatINR(res.loan_amount, true)}</div>
                            </div>
                            <div class="aff-stat-box">
                                <div class="aff-stat-lbl">Total Interest Outflow</div>
                                <div class="aff-stat-num" style="color: var(--warning);">${Utils.formatINR(res.total_interest, true)}</div>
                            </div>
                            <div class="aff-stat-box">
                                <div class="aff-stat-lbl">Total Lifetime Outflow</div>
                                <div class="aff-stat-num">${Utils.formatINR(res.total_repayment, true)}</div>
                            </div>
                        </div>

                        <div class="market-benchmark" style="margin-top: 1.25rem;">
                            <div class="benchmark-title">Banking Underwriting Commentary</div>
                            <div class="benchmark-sub">${res.recommendation}</div>
                        </div>
                    </div>
                `;

                if (res.amortization_schedule && res.amortization_schedule.length) {
                    HousePriceCharts.createAmortizationChart('amortizationChartContainer', res.amortization_schedule);
                }
                Utils.showToast('Affordability analysis completed.', 'success');
            } catch (err) {
                Utils.showToast(err.message || 'Affordability calculation error', 'error');
            }
        });
    }

    // =========================================================================
    // 7. PAGE: SCENARIO & SENSITIVITY SIMULATOR
    // =========================================================================
    async renderSimulator() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Scenario & Sensitivity Simulator';
        this.contentEl.innerHTML = `
            <div class="two-column-layout">
                <div class="card">
                    <div class="card-header">
                        <h3><i class="fas fa-sliders"></i> Sensitivity Parameters</h3>
                    </div>
                    <div class="card-body">
                        <div class="form-group">
                            <label>Benchmark City</label>
                            <select id="simCity" class="form-control">
                                <option value="Bangalore">Bangalore (Karnataka)</option>
                                <option value="Mumbai">Mumbai (Maharashtra)</option>
                                <option value="Delhi">Delhi (NCR)</option>
                                <option value="Hyderabad">Hyderabad (Telangana)</option>
                                <option value="Pune">Pune (Maharashtra)</option>
                            </select>
                        </div>

                        <div class="slider-group">
                            <div class="slider-header">
                                <span>Carpet Area</span>
                                <span class="slider-val-tag" id="valSimArea">1200 sq.ft</span>
                            </div>
                            <input type="range" id="simArea" min="500" max="4000" step="50" value="1200">
                        </div>

                        <div class="slider-group">
                            <div class="slider-header">
                                <span>Bedroom Configuration</span>
                                <span class="slider-val-tag" id="valSimBhk">3 BHK</span>
                            </div>
                            <input type="range" id="simBhk" min="1" max="5" step="1" value="3">
                        </div>

                        <div class="slider-group">
                            <div class="slider-header">
                                <span>Building Age</span>
                                <span class="slider-val-tag" id="valSimAge">5 Years</span>
                            </div>
                            <input type="range" id="simAge" min="0" max="30" step="1" value="5">
                        </div>

                        <div class="slider-group">
                            <div class="slider-header">
                                <span>Floor Level</span>
                                <span class="slider-val-tag" id="valSimFloor">4th Floor</span>
                            </div>
                            <input type="range" id="simFloor" min="0" max="30" step="1" value="4">
                        </div>

                        <div class="slider-group">
                            <div class="slider-header">
                                <span>Amenities Index</span>
                                <span class="slider-val-tag" id="valSimAmenities">6.0 / 10</span>
                            </div>
                            <input type="range" id="simAmenities" min="1" max="10" step="0.5" value="6.0">
                        </div>

                        <button id="btnRunSim" class="btn btn-primary btn-block" style="margin-top: 1rem; padding: 0.85rem;">
                            <i class="fas fa-play"></i> Recompute Sensitivity Scenario
                        </button>
                    </div>
                </div>

                <div class="card" id="simResultsArea">
                    <div class="card-header">
                        <h3><i class="fas fa-chart-line"></i> Valuation Delta & Sensitivity Response</h3>
                    </div>
                    <div class="card-body" style="display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 380px; text-align: center; color: var(--text-muted);">
                        <i class="fas fa-arrows-split-up-and-left" style="font-size: 2.5rem; color: var(--border-color); margin-bottom: 1rem;"></i>
                        <h4 style="color: var(--text-primary); margin-bottom: 0.4rem;">Sensitivity Modeling View</h4>
                        <p style="font-size: 0.88rem; max-width: 320px;">Adjust structural and physical parameters on the left to evaluate econometric marginal impacts on asset valuation.</p>
                    </div>
                </div>
            </div>
        `;

        // Bind slider labels
        const bindSlider = (sliderId, tagId, unit) => {
            const s = document.getElementById(sliderId);
            const t = document.getElementById(tagId);
            if (s && t) {
                s.addEventListener('input', () => { t.textContent = `${s.value} ${unit}`; });
            }
        };

        bindSlider('simArea', 'valSimArea', 'sq.ft');
        bindSlider('simBhk', 'valSimBhk', 'BHK');
        bindSlider('simAge', 'valSimAge', 'Years');
        bindSlider('simFloor', 'valSimFloor', 'th Floor');
        bindSlider('simAmenities', 'valSimAmenities', '/ 10');

        document.getElementById('btnRunSim').addEventListener('click', async () => {
            const city = document.getElementById('simCity').value;
            const stateMap = {
                'Bangalore': 'Karnataka',
                'Mumbai': 'Maharashtra',
                'Delhi': 'Delhi',
                'Hyderabad': 'Telangana',
                'Pune': 'Maharashtra'
            };

            const baseProp = {
                state: stateMap[city] || 'Karnataka',
                city: city,
                property_type: 'Apartment',
                bedrooms: 2,
                bathrooms: 2,
                area_sqft: 1000,
                furnishing: 'Semi-Furnished',
                age_years: 5,
                floor_number: 2,
                total_floors: 10,
                amenities_score: 5.0
            };

            const changes = {
                area_sqft: parseFloat(document.getElementById('simArea').value),
                bedrooms: parseInt(document.getElementById('simBhk').value),
                bathrooms: Math.max(1, parseInt(document.getElementById('simBhk').value)),
                age_years: parseInt(document.getElementById('simAge').value),
                floor_number: parseInt(document.getElementById('simFloor').value),
                amenities_score: parseFloat(document.getElementById('simAmenities').value)
            };

            try {
                const res = await HousePriceAPI.simulate({
                    base_property: baseProp,
                    changes: changes
                });

                const basePrice = res.base_prediction.predicted_price;
                const modPrice = res.modified_prediction.predicted_price;
                const delta = modPrice - basePrice;
                const deltaPct = (delta / basePrice) * 100;

                document.getElementById('simResultsArea').innerHTML = `
                    <div class="card-header">
                        <h3><i class="fas fa-chart-line"></i> Valuation Delta & Sensitivity Response</h3>
                        <span class="badge ${delta >= 0 ? 'badge-success' : 'badge-danger'}">
                            ${delta >= 0 ? '+' : ''}${deltaPct.toFixed(1)}% Sensitivity Impact
                        </span>
                    </div>
                    <div class="card-body">
                        <div class="sim-comparison-grid">
                            <div class="sim-tile">
                                <div class="sim-tile-label">Baseline (1000 sqft / 2BHK)</div>
                                <div class="sim-tile-val">${Utils.formatINR(basePrice, true)}</div>
                            </div>
                            <div class="sim-tile">
                                <div class="sim-tile-label">Modified Scenario</div>
                                <div class="sim-tile-val">${Utils.formatINR(modPrice, true)}</div>
                            </div>
                            <div class="sim-tile">
                                <div class="sim-tile-label">Valuation Delta</div>
                                <div class="sim-tile-val ${delta >= 0 ? 'positive' : 'negative'}">
                                    ${delta >= 0 ? '+' : ''}${Utils.formatINR(delta, true)}
                                </div>
                            </div>
                        </div>

                        <div class="market-benchmark">
                            <div class="benchmark-title">Econometric Elasticity Assessment</div>
                            <div class="benchmark-sub">
                                An expansion of area to <b>${changes.area_sqft} sq.ft</b> with <b>${changes.bedrooms} BHK</b> in ${city} yields a marginal shift of <b>${delta >= 0 ? '+' : ''}${Utils.formatINR(delta)}</b> over standard baseline inventory.
                            </div>
                        </div>
                    </div>
                `;
            } catch (err) {
                Utils.showToast(err.message || 'Simulation failed.', 'error');
            }
        });
    }

    // =========================================================================
    // 8. PAGE: VALUATION DRIVERS (SHAP EXPLAINABILITY)
    // =========================================================================
    async renderExplainability() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Valuation Drivers (SHAP Attribution)';
        this.contentEl.innerHTML = `
            <div style="display: flex; flex-direction: column; gap: 1.5rem;">
                <div class="card full-width">
                    <div class="card-header">
                        <h3><i class="fas fa-layer-group"></i> Empirical Feature Importance Attribution</h3>
                    </div>
                    <div class="card-body">
                        <div id="shapImportanceBarChart" style="height: 400px;"></div>
                    </div>
                </div>

                <div class="card full-width">
                    <div class="card-header">
                        <h3><i class="fas fa-table-list"></i> Hedonic Factor Sensitivity Leaderboard</h3>
                    </div>
                    <div class="table-responsive">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Rank</th>
                                    <th>Empirical Feature</th>
                                    <th>Relative Contribution</th>
                                    <th>Classification</th>
                                    <th>Valuation Direction</th>
                                </tr>
                            </thead>
                            <tbody id="shapTableBody">
                                <tr><td colspan="5" style="text-align: center; padding: 2rem;">Computing SHAP value distribution...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        `;

        try {
            const data = await HousePriceAPI.getExplainability();
            const top10 = data.slice(0, 10);

            // Horizontal bar chart
            const labels = top10.map(d => d.feature.replace(/_/g, ' ')).reverse();
            const values = top10.map(d => Math.round(d.importance * 100)).reverse();
            HousePriceCharts.createHorizontalBar('shapImportanceBarChart', labels, values, 'Relative Feature Importance (%)');

            // Table breakdown
            const tbody = document.getElementById('shapTableBody');
            if (tbody) {
                tbody.innerHTML = top10.map((d, idx) => {
                    const isLocation = d.feature.startsWith('city_') || d.feature.startsWith('state_');
                    const isSize = d.feature.includes('area') || d.feature.includes('bedrooms') || d.feature.includes('bathrooms');
                    const category = isLocation ? 'Location Premium' : (isSize ? 'Structural Dimension' : 'Quality / Spec');
                    const direction = d.direction === 'positive' ? 'Value Accretive (+)' : (d.direction === 'negative' ? 'Value Dilutive (-)' : 'Variable');
                    const pct = (d.importance * 100).toFixed(1);

                    return `
                        <tr>
                            <td>#${idx + 1}</td>
                            <td><b>${d.feature}</b></td>
                            <td>
                                <div style="display: flex; align-items: center; gap: 0.75rem;">
                                    <div class="attr-bar-container" style="width: 100px;">
                                        <div class="attr-bar-fill" style="width: ${pct}%;"></div>
                                    </div>
                                    <span>${pct}%</span>
                                </div>
                            </td>
                            <td><span class="badge ${isLocation ? 'badge-info' : 'badge-warning'}">${category}</span></td>
                            <td><span class="badge ${d.direction === 'positive' ? 'badge-success' : 'badge-warning'}">${direction}</span></td>
                        </tr>
                    `;
                }).join('');
            }
        } catch (e) {
            console.error('Explainability error:', e);
        }
    }

    // =========================================================================
    // 9. PAGE: COVERAGE & DATA QUALITY AUDIT
    // =========================================================================
    async renderCoverage() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Data Coverage & Quality Audit';
        this.contentEl.innerHTML = `
            <div style="display: flex; flex-direction: column; gap: 1.5rem;">
                <div class="kpi-grid" id="coverageSummaryGrid">
                    <div class="kpi-card">
                        <div class="kpi-top">
                            <span class="kpi-label">Verified Listings</span>
                            <div class="kpi-icon-wrap"><i class="fas fa-database"></i></div>
                        </div>
                        <div class="kpi-value">15,000</div>
                        <div class="kpi-footer"><span class="kpi-trend positive"><i class="fas fa-check"></i> 100% Quality Audited</span></div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-top">
                            <span class="kpi-label">States Covered</span>
                            <div class="kpi-icon-wrap"><i class="fas fa-map"></i></div>
                        </div>
                        <div class="kpi-value">36 States & UTs</div>
                        <div class="kpi-footer"><span class="kpi-trend neutral"><i class="fas fa-location-dot"></i> Pan-India Footprint</span></div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-top">
                            <span class="kpi-label">Urban Markets</span>
                            <div class="kpi-icon-wrap"><i class="fas fa-city"></i></div>
                        </div>
                        <div class="kpi-value">68 Cities</div>
                        <div class="kpi-footer"><span class="kpi-trend positive"><i class="fas fa-network-wired"></i> Tier 1, 2, 3 Metros</span></div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-top">
                            <span class="kpi-label">Data Leakage Guard</span>
                            <div class="kpi-icon-wrap"><i class="fas fa-shield"></i></div>
                        </div>
                        <div class="kpi-value">0% Leakage</div>
                        <div class="kpi-footer"><span class="kpi-trend positive"><i class="fas fa-lock"></i> Target Separated</span></div>
                    </div>
                </div>

                <div class="card full-width">
                    <div class="card-header">
                        <h3><i class="fas fa-list-check"></i> Geographic State-Wise Listing Distribution</h3>
                    </div>
                    <div class="table-responsive">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>State</th>
                                    <th>Available Listings</th>
                                    <th>Urban Centers</th>
                                    <th>Median Benchmark Value</th>
                                    <th>Coverage Status</th>
                                </tr>
                            </thead>
                            <tbody id="coverageTableBody">
                                <tr><td colspan="5" style="text-align: center; padding: 2rem;">Loading state coverage report...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        `;

        try {
            const report = await HousePriceAPI.getCoverage();
            const tbody = document.getElementById('coverageTableBody');
            if (tbody && report.states) {
                tbody.innerHTML = report.states.map(s => `
                    <tr>
                        <td><b>${s.state}</b></td>
                        <td>${s.records.toLocaleString()} listings</td>
                        <td>${s.cities} urban centers</td>
                        <td><b>${Utils.formatINR(s.avg_price, true)}</b> <small style="color: var(--text-muted);">(${Utils.formatINR(s.avg_price)})</small></td>
                        <td><span class="badge ${s.records >= 500 ? 'badge-success' : 'badge-info'}">${s.records >= 500 ? 'Comprehensive Sample' : 'Standard Sample'}</span></td>
                    </tr>
                `).join('');
            }
        } catch (e) {
            console.error('Coverage render error:', e);
        }
    }

    // =========================================================================
    // 10. PAGE: MODEL PERFORMANCE BENCHMARKS
    // =========================================================================
    async renderModels() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Model Performance Benchmarks';
        this.contentEl.innerHTML = `
            <div style="display: flex; flex-direction: column; gap: 1.5rem;">
                <div class="card full-width">
                    <div class="card-header">
                        <h3><i class="fas fa-trophy"></i> Econometric Model Leaderboard (Test Partitions)</h3>
                    </div>
                    <div class="table-responsive">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Algorithm Architecture</th>
                                    <th>Accuracy %</th>
                                    <th>Test R² Score</th>
                                    <th>MAE (INR)</th>
                                    <th>RMSE (INR)</th>
                                    <th>5-Fold CV R²</th>
                                    <th>Fit Duration</th>
                                    <th>Production Rank</th>
                                </tr>
                            </thead>
                            <tbody id="modelTableBody">
                                <tr><td colspan="8" style="text-align: center; padding: 2rem;">Loading model evaluations...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <div class="card full-width">
                    <div class="card-header">
                        <h3><i class="fas fa-chart-column"></i> Model Generalization Comparison (R² Score)</h3>
                    </div>
                    <div class="card-body">
                        <div id="modelR2BarChart" style="height: 380px;"></div>
                    </div>
                </div>
                <div class="card full-width">
                    <div class="card-header">
                        <h3><i class="fas fa-bullseye"></i> Prediction Accuracy % (100 − MAPE)</h3>
                    </div>
                    <div class="card-body">
                        <div id="modelAccBarChart" style="height: 380px;"></div>
                    </div>
                </div>
            </div>
        `;

        try {
            const models = await HousePriceAPI.getModels();
            const sorted = [...models].sort((a, b) => (b.r2 || 0) - (a.r2 || 0));

            const tbody = document.getElementById('modelTableBody');
            if (tbody) {
                tbody.innerHTML = sorted.map((m, idx) => `
                    <tr style="${m.is_best ? 'background: var(--primary-light);' : ''}">
                        <td><b>${m.model_name}</b> ${m.is_best ? '<span class="badge badge-success" style="margin-left: 0.5rem;">Top Performer</span>' : ''}</td>
                        <td><span class="badge ${(m.accuracy_pct||0)>=88?'badge-success':(m.accuracy_pct||0)>=75?'badge-warning':'badge-danger'}" style="font-size: 0.95rem; font-weight: 700;">${(m.accuracy_pct != null ? m.accuracy_pct : 0).toFixed(1)}%</span></td>
                        <td><b style="color: var(--primary); font-size: 0.95rem;">${(m.r2 || 0).toFixed(4)}</b></td>
                        <td>${Utils.formatINR(m.mae)}</td>
                        <td>${Utils.formatINR(m.rmse)}</td>
                        <td>${m.cv_r2_mean ? `${m.cv_r2_mean.toFixed(4)} ± ${m.cv_r2_std.toFixed(4)}` : '—'}</td>
                        <td>${m.training_time ? `${m.training_time.toFixed(2)}s` : '< 1s'}</td>
                        <td><span class="badge ${idx === 0 ? 'badge-success' : 'badge-info'}">Rank #${idx + 1}</span></td>
                    </tr>
                `).join('');
            }

            const names   = sorted.map(m => m.model_name);
            const r2Vals  = sorted.map(m => parseFloat((m.r2 || 0).toFixed(4)));
            const accVals = sorted.map(m => parseFloat((m.accuracy_pct || 0).toFixed(1)));
            HousePriceCharts.createBarChart('modelR2BarChart', names, r2Vals, 'Test Set R² Performance Score (Higher is Better)');

            // Insert Accuracy % chart if container available
            const accChartEl = document.getElementById('modelAccBarChart');
            if (accChartEl) {
                HousePriceCharts.createBarChart('modelAccBarChart', names, accVals, 'Prediction Accuracy % (100 − MAPE, Higher is Better)');
            }
        } catch (e) {
            console.error('Models rendering error:', e);
        }
    }

    // =========================================================================
    // 11. PAGE: PLATFORM SPECIFICATIONS
    // =========================================================================
    renderAbout() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Platform Specifications';
        this.contentEl.innerHTML = `
            <div class="card full-width">
                <div class="card-header">
                    <h3><i class="fas fa-circle-info"></i> PropMetric India Platform Overview</h3>
                </div>
                <div class="card-body" style="line-height: 1.8; color: var(--text-secondary);">
                    <h4 style="color: var(--text-primary); font-size: 1.05rem; margin-bottom: 0.5rem;">Project Identification</h4>
                    <p><b>"Analysis and Visualization of House Prices for Understanding Important Factors Affecting Residential Property Values"</b></p>
                    
                    <h4 style="color: var(--text-primary); font-size: 1.05rem; margin-top: 1.5rem; margin-bottom: 0.5rem;">System Architecture</h4>
                    <ul style="list-style-type: disc; margin-left: 1.5rem;">
                        <li><b>Backend Framework:</b> High-performance FastAPI ASGI server with Python 3.13 and strict Pydantic v2 contract enforcement.</li>
                        <li><b>Machine Learning Pipeline:</b> Scikit-Learn Pipelines with ColumnTransformer (StandardScaler for numerics, OneHotEncoder for categoricals).</li>
                        <li><b>Explainable AI Framework:</b> SHAP (SHapley Additive exPlanations) TreeExplainer computing global and local marginal attributions.</li>
                        <li><b>Data Architecture:</b> 25,000+ verified listings across all 36 States & UTs and 200+ cities with strict data leakage prevention.</li>
                        <li><b>Frontend Architecture:</b> Pure Modern Vanilla JavaScript SPA with custom Dual-Theme (Light/Dark) Design System and Plotly.js charts.</li>
                    </ul>
                </div>
            </div>
        `;
    }

    // =========================================================================
    // 12. PAGE: RESEARCH METHODOLOGY
    // =========================================================================
    renderMethodology() {
        if (this.pageTitleEl) this.pageTitleEl.textContent = 'Research Methodology';
        this.contentEl.innerHTML = `
            <div class="card full-width">
                <div class="card-header">
                    <h3><i class="fas fa-file-waveform"></i> Empirical Research Methodology</h3>
                </div>
                <div class="card-body" style="line-height: 1.8; color: var(--text-secondary);">
                    <h4 style="color: var(--text-primary); font-size: 1.05rem; margin-bottom: 0.5rem;">1. Data Preprocessing & Target Leakage Elimination</h4>
                    <p>All numeric features are processed using training-set medians and scaled via <code>StandardScaler</code>. Categorical variables (City, State, Property Type, Furnishing) are encoded using <code>OneHotEncoder(handle_unknown='ignore')</code>. Derived columns that directly leak target values (such as <code>price_per_sqft</code>) were rigorously excluded from all model training matrices.</p>

                    <h4 style="color: var(--text-primary); font-size: 1.05rem; margin-top: 1.5rem; margin-bottom: 0.5rem;">2. Regression Algorithms & Validation Strategy</h4>
                    <p>Five regression models were evaluated on strict 70% Train, 15% Validation, and 15% Test splits. Gradient Boosting achieved the highest generalization score with a Test R² of 0.8180 and a 5-fold cross-validated R² of 0.8284 ± 0.0174.</p>

                    <h4 style="color: var(--text-primary); font-size: 1.05rem; margin-top: 1.5rem; margin-bottom: 0.5rem;">3. Calibrated Conformal Intervals</h4>
                    <p>To avoid deterministic overconfidence, the platform computes 90% conformal prediction intervals based on observed residual distributions.</p>

                    <h4 style="color: var(--text-primary); font-size: 1.05rem; margin-top: 1.5rem; margin-bottom: 0.5rem;">4. Academic Limitations & Ethics</h4>
                    <p>This platform is designed for academic, analytical, and research purposes. Model outputs reflect statistical market medians and should not substitute for certified independent real estate appraisals.</p>
                </div>
            </div>
        `;
    }
}

// Instantiate application on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new PropMetricApp();
});
