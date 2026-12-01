/* ===================================================================
   PropMetric India — Institutional Chart & Visualization Utility
   Theme-Aware Plotly.js & Chart.js Wrapper for Enterprise Analytics
   =================================================================== */

const HousePriceCharts = {
    // Current active theme palette
    getThemeColors() {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        if (isDark) {
            return {
                isDark: true,
                text: '#f4f4f6',
                textMuted: '#9ca3af',
                grid: 'rgba(255, 255, 255, 0.08)',
                zeroline: 'rgba(255, 255, 255, 0.15)',
                primary: '#38bdf8',
                accent: '#4ade80',
                warning: '#fde047',
                danger: '#fb7185',
                success: '#34d399',
                border: '#27272a',
                mapLand: '#202227',     // Charcoal/blackish land
                mapOcean: '#121316',    // Deep blackish ocean
                mapCountry: '#52525b',
                // Multiple bright luminous LIGHT colors for dark mode (never only one color)
                palette: [
                    '#38bdf8', // Bright Cyan
                    '#4ade80', // Mint Green
                    '#fde047', // Warm Yellow
                    '#fb923c', // Coral Orange
                    '#f472b6', // Neon Pink
                    '#2dd4bf', // Bright Teal
                    '#a78bfa', // Lavender Purple
                    '#60a5fa', // Sky Blue
                    '#34d399', // Emerald
                    '#f87171', // Soft Red
                    '#e879f9', // Electric Magenta
                    '#facc15'  // Goldenrod
                ],
                // Multi-color LIGHT colorscale for Dark Mode India Map
                mapColorscale: [
                    [0.0, '#38bdf8'],  // Luminous Sky Cyan
                    [0.2, '#4ade80'],  // Bright Mint Green
                    [0.4, '#fde047'],  // Bright Canary Yellow
                    [0.6, '#fb923c'],  // Bright Coral Orange
                    [0.8, '#f472b6'],  // Bright Neon Pink
                    [1.0, '#e879f9']   // Bright Electric Violet
                ]
            };
        } else {
            return {
                isDark: false,
                text: '#0f172a',
                textMuted: '#475569',
                grid: 'rgba(15, 23, 42, 0.08)',
                zeroline: 'rgba(15, 23, 42, 0.15)',
                primary: '#1e3a8a',
                accent: '#065f46',
                warning: '#854d0e',
                danger: '#991b1b',
                success: '#14532d',
                border: '#cbd5e1',
                mapLand: '#e2e8f0',     // Light slate land
                mapOcean: '#cbd5e1',    // Soft gray ocean
                mapCountry: '#0f172a',
                // Multiple rich DARK colors for light mode (never only one color)
                palette: [
                    '#1e3a8a', // Deep Royal Navy
                    '#065f46', // Dark Emerald Green
                    '#854d0e', // Dark Bronze Amber
                    '#991b1b', // Deep Crimson Red
                    '#581c87', // Deep Dark Purple
                    '#0f766e', // Dark Teal
                    '#831843', // Deep Wine Burgundy
                    '#1e293b', // Deep Slate Gray
                    '#312e81', // Dark Indigo
                    '#14532d', // Deep Forest Green
                    '#78350f', // Mahogany
                    '#4c1d95'  // Deep Violet
                ],
                // Multi-color DARK colorscale for Light Mode India Map
                mapColorscale: [
                    [0.0, '#1e3a8a'],  // Deep Royal Blue
                    [0.2, '#065f46'],  // Dark Emerald Green
                    [0.4, '#854d0e'],  // Dark Bronze / Amber
                    [0.6, '#991b1b'],  // Deep Crimson / Ruby
                    [0.8, '#701a75'],  // Deep Violet / Plum
                    [1.0, '#312e81']   // Deep Dark Indigo
                ]
            };
        }
    },

    plotlyLayout(title, extra = {}) {
        const theme = this.getThemeColors();
        return {
            title: {
                text: title,
                font: { 
                    color: theme.text, 
                    size: 15, 
                    family: "'Plus Jakarta Sans', -apple-system, sans-serif",
                    weight: 700
                },
                x: 0.02,
                y: 0.95
            },
            paper_bgcolor: 'transparent',
            plot_bgcolor: 'transparent',
            font: { 
                color: theme.textMuted, 
                family: "'Plus Jakarta Sans', -apple-system, sans-serif",
                size: 12
            },
            margin: { t: 55, r: 25, l: 60, b: 50 },
            xaxis: {
                gridcolor: theme.grid,
                zerolinecolor: theme.zeroline,
                tickfont: { color: theme.textMuted, size: 11 }
            },
            yaxis: {
                gridcolor: theme.grid,
                zerolinecolor: theme.zeroline,
                tickfont: { color: theme.textMuted, size: 11 }
            },
            autosize: true,
            hoverlabel: {
                bgcolor: theme.isDark ? '#18191e' : '#ffffff',
                bordercolor: theme.border,
                font: { 
                    color: theme.text, 
                    family: "'Plus Jakarta Sans', sans-serif",
                    size: 12
                }
            },
            ...extra
        };
    },

    plotlyConfig: {
        responsive: true,
        displayModeBar: false
    },

    createBarChart(elementId, labels, values, title, customColor = null) {
        const el = document.getElementById(elementId);
        if (!el) return;
        const theme = this.getThemeColors();

        // If customColor is an array, use it; otherwise generate multi-color array so each bar has a distinct color
        let barColors;
        if (Array.isArray(customColor)) {
            barColors = customColor;
        } else if (typeof customColor === 'string') {
            barColors = customColor;
        } else {
            // Assign distinct colors from theme palette (dark colors in light mode, light colors in dark mode)
            barColors = labels.map((_, i) => theme.palette[i % theme.palette.length]);
        }

        const trace = {
            x: labels,
            y: values,
            type: 'bar',
            marker: {
                color: barColors,
                opacity: 0.92,
                line: { color: theme.isDark ? 'rgba(255, 255, 255, 0.2)' : 'rgba(0, 0, 0, 0.2)', width: 1 }
            }
        };
        const layout = this.plotlyLayout(title);
        Plotly.newPlot(elementId, [trace], layout, this.plotlyConfig);
    },

    createHorizontalBar(elementId, labels, values, title, customColor = null) {
        const el = document.getElementById(elementId);
        if (!el) return;
        const theme = this.getThemeColors();

        let barColors;
        if (Array.isArray(customColor)) {
            barColors = customColor;
        } else if (typeof customColor === 'string') {
            barColors = customColor;
        } else {
            barColors = labels.map((_, i) => theme.palette[i % theme.palette.length]);
        }

        const trace = {
            x: values,
            y: labels,
            type: 'bar',
            orientation: 'h',
            marker: {
                color: barColors,
                opacity: 0.92,
                line: { color: theme.isDark ? 'rgba(255, 255, 255, 0.2)' : 'rgba(0, 0, 0, 0.2)', width: 1 }
            }
        };
        const layout = this.plotlyLayout(title, {
            margin: { t: 55, r: 25, l: 140, b: 40 }
        });
        Plotly.newPlot(elementId, [trace], layout, this.plotlyConfig);
    },

    createHistogram(elementId, values, title, xLabel = 'Valuation (INR)') {
        const el = document.getElementById(elementId);
        if (!el) return;
        const theme = this.getThemeColors();
        const trace = {
            x: values,
            type: 'histogram',
            nbinsx: 35,
            marker: {
                color: theme.isDark ? '#38bdf8' : '#1e3a8a',
                opacity: 0.88,
                line: { color: theme.isDark ? '#e0f2fe' : '#0f172a', width: 1 }
            }
        };
        const layout = this.plotlyLayout(title, {
            xaxis: { title: xLabel, gridcolor: theme.grid },
            yaxis: { title: 'Frequency', gridcolor: theme.grid }
        });
        Plotly.newPlot(elementId, [trace], layout, this.plotlyConfig);
    },

    createScatterPlot(elementId, x, y, title, xLabel = 'Area (sq.ft)', yLabel = 'Price (INR)') {
        const el = document.getElementById(elementId);
        if (!el) return;
        const theme = this.getThemeColors();
        const trace = {
            x: x,
            y: y,
            mode: 'markers',
            type: 'scatter',
            marker: {
                size: 7,
                color: theme.isDark ? '#4ade80' : '#065f46',
                opacity: 0.75
            }
        };
        const layout = this.plotlyLayout(title, {
            xaxis: { title: xLabel, gridcolor: theme.grid },
            yaxis: { title: yLabel, gridcolor: theme.grid }
        });
        Plotly.newPlot(elementId, [trace], layout, this.plotlyConfig);
    },

    createPieChart(elementId, labels, values, title) {
        const el = document.getElementById(elementId);
        if (!el) return;
        const theme = this.getThemeColors();
        const trace = {
            labels: labels,
            values: values,
            type: 'pie',
            hole: 0.52,
            marker: { 
                colors: theme.palette,
                line: { color: theme.isDark ? '#18191e' : '#ffffff', width: 1.5 }
            },
            textinfo: 'label+percent',
            textfont: { size: 11, color: theme.isDark ? '#ffffff' : '#0f172a', weight: 'bold' },
            insidetextorientation: 'radial'
        };
        const layout = this.plotlyLayout(title, {
            showlegend: true,
            legend: { 
                font: { color: theme.textMuted, size: 11 },
                orientation: 'h',
                y: -0.15
            }
        });
        Plotly.newPlot(elementId, [trace], layout, this.plotlyConfig);
    },

    createIndiaMap(elementId, stateGeoData) {
        const el = document.getElementById(elementId);
        if (!el || !stateGeoData || !stateGeoData.length) return;
        const theme = this.getThemeColors();

        const trace = {
            type: 'scattergeo',
            mode: 'markers+text',
            lat: stateGeoData.map(d => d.lat),
            lon: stateGeoData.map(d => d.lon),
            text: stateGeoData.map(d => d.state),
            textposition: 'top center',
            textfont: { 
                color: theme.isDark ? '#ffffff' : '#0f172a', 
                size: 10, 
                family: "'Plus Jakarta Sans', sans-serif",
                weight: 'bold'
            },
            marker: {
                size: stateGeoData.map(d => Math.max(13, Math.min(34, Math.sqrt(d.count) * 2.5))),
                color: stateGeoData.map(d => d.avg_price),
                // Uses multi-color dark gradient in light mode, and multi-color light gradient in dark mode
                colorscale: theme.mapColorscale,
                colorbar: {
                    title: 'Median Rate (₹)',
                    tickfont: { color: theme.text, size: 10 },
                    titlefont: { color: theme.text, size: 11, weight: 'bold' }
                },
                opacity: 0.92,
                line: { 
                    color: theme.isDark ? '#ffffff' : '#0f172a', 
                    width: 1.5 
                }
            },
            hoverinfo: 'text+name',
            hovertext: stateGeoData.map(d => `<b>${d.state}</b><br>Listings Sample: ${d.count}<br>Median Valuation: ₹${d.avg_price.toLocaleString('en-IN')}`)
        };

        const layout = {
            title: {
                text: 'State-wise Residential Price Heatmap (36 States & UTs)',
                font: { color: theme.text, size: 15, family: "'Plus Jakarta Sans', sans-serif", weight: 700 },
                x: 0.02,
                y: 0.95
            },
            paper_bgcolor: 'transparent',
            geo: {
                scope: 'asia',
                center: { lat: 21.5, lon: 80.0 },
                projection: { scale: 3.6 },
                showland: true,
                landcolor: theme.mapLand,
                subunitcolor: theme.mapCountry,
                countrycolor: theme.mapCountry,
                showocean: true,
                oceancolor: theme.mapOcean,
                bgcolor: 'transparent'
            },
            margin: { t: 55, r: 10, l: 10, b: 10 },
            autosize: true
        };

        Plotly.newPlot(elementId, [trace], layout, this.plotlyConfig);
    },

    createAmortizationChart(elementId, schedule) {
        const el = document.getElementById(elementId);
        if (!el || !schedule || !schedule.length) return;
        const theme = this.getThemeColors();

        const years = schedule.map(d => `Yr ${d.year}`);
        const principal = schedule.map(d => d.principal_paid);
        const interest = schedule.map(d => d.interest_paid);

        const trace1 = {
            x: years,
            y: principal,
            name: 'Principal Repaid',
            type: 'bar',
            marker: { color: theme.isDark ? '#4ade80' : '#065f46' }
        };

        const trace2 = {
            x: years,
            y: interest,
            name: 'Interest Paid',
            type: 'bar',
            marker: { color: theme.isDark ? '#fb923c' : '#991b1b' }
        };

        const layout = this.plotlyLayout('Annual Loan Amortization Schedule', {
            barmode: 'stack',
            xaxis: { title: 'Loan Tenure (Years)', gridcolor: theme.grid },
            yaxis: { title: 'Annual Outflow (₹)', gridcolor: theme.grid },
            showlegend: true,
            legend: { 
                font: { color: theme.textMuted }, 
                orientation: 'h', 
                y: 1.12, 
                x: 0.5, 
                xanchor: 'center' 
            }
        });

        Plotly.newPlot(elementId, [trace1, trace2], layout, this.plotlyConfig);
    }
};

window.HousePriceCharts = HousePriceCharts;
