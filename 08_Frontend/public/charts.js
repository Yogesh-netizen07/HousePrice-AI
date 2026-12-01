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

    async createIndiaMap(elementId, stateGeoData, options = {}) {
        const el = document.getElementById(elementId);
        if (!el || !stateGeoData || !stateGeoData.length) return;

        const metric = options.metric || 'avg_price_inr';
        const onStateSelect = typeof options.onStateSelect === 'function' ? options.onStateSelect : null;
        const selectedState = options.selectedState || null;
        const theme = this.getThemeColors();

        // Build lookup by normalized state name
        const stateLookup = {};
        stateGeoData.forEach(d => {
            stateLookup[d.state.toLowerCase()] = d;
        });

        // If Leaflet is available, render true interactive Choropleth Map with state boundaries
        if (typeof L !== 'undefined') {
            try {
                if (this._indiaLeafletMap) {
                    this._indiaLeafletMap.remove();
                    this._indiaLeafletMap = null;
                }
                el.innerHTML = '';

                const geoUrl = window.location.pathname.includes('/HousingPrice-AI')
                    ? '/HousingPrice-AI/india_states.geojson'
                    : (window.location.hostname.endsWith('github.io') ? './india_states.geojson' : '/static/india_states.geojson');
                const resp = await fetch(geoUrl);
                if (!resp.ok) throw new Error(`GeoJSON HTTP ${resp.status}`);
                const geojson = await resp.json();

                const values = stateGeoData
                    .map(d => Number(d[metric] ?? d.avg_price_inr ?? (d.avg_price * 100000)))
                    .filter(v => Number.isFinite(v) && v > 0);
                const minVal = Math.min(...values);
                const maxVal = Math.max(...values);

                // Multi-color choropleth ramp (dark vivid in Light mode; luminous in Dark mode)
                const colors = theme.isDark
                    ? ['#38bdf8', '#2dd4bf', '#a3e635', '#facc15', '#fb923c', '#f87171']
                    : ['#0c4a6e', '#0f766e', '#15803d', '#b45309', '#c2410c', '#991b1b'];

                const getColor = (val) => {
                    if (!Number.isFinite(val) || val <= 0 || maxVal <= minVal) {
                        return theme.isDark ? '#2d3139' : '#cbd5e1';
                    }
                    const ratio = Math.max(0, Math.min(0.9999, (val - minVal) / (maxVal - minVal)));
                    const idx = Math.floor(ratio * colors.length);
                    return colors[idx];
                };

                const formatMetric = (val) => {
                    if (metric === 'avg_price_per_sqft') {
                        return `₹${Math.round(val).toLocaleString('en-IN')}/sq.ft.`;
                    }
                    const lakhs = val / 100000;
                    return lakhs >= 100 ? `₹${(lakhs / 100).toFixed(2)} Cr` : `₹${lakhs.toFixed(1)} L`;
                };

                const map = L.map(elementId, {
                    center: [22.5, 82.0],
                    zoom: 4.5,
                    minZoom: 4,
                    maxZoom: 8,
                    zoomSnap: 0.25,
                    attributionControl: false
                });
                this._indiaLeafletMap = map;

                let geoLayer;
                geoLayer = L.geoJSON(geojson, {
                    style: (feature) => {
                        const sName = feature.properties.NAME_1 || '';
                        const d = stateLookup[sName.toLowerCase()];
                        const val = d ? Number(d[metric] ?? d.avg_price_inr ?? (d.avg_price * 100000)) : 0;
                        const isSel = selectedState && sName.toLowerCase() === selectedState.toLowerCase();
                        return {
                            fillColor: getColor(val),
                            weight: isSel ? 2.6 : 1.1,
                            opacity: 1,
                            color: isSel ? (theme.isDark ? '#ffffff' : '#0f172a') : (theme.isDark ? '#27272a' : '#f8fafc'),
                            fillOpacity: isSel ? 0.95 : 0.82
                        };
                    },
                    onEachFeature: (feature, layer) => {
                        const sName = feature.properties.NAME_1 || 'Unknown';
                        const d = stateLookup[sName.toLowerCase()];
                        if (d) {
                            const avgPrice = d.avg_price_inr || (d.avg_price * 100000);
                            const avgPpsf = d.avg_price_per_sqft || 0;
                            const tooltipHtml = `
                                <div style="min-width:190px;">
                                    <div style="font-weight:700;font-size:0.9rem;margin-bottom:4px;">${d.state}</div>
                                    <div>Avg Price: <b>${(avgPrice / 100000) >= 100 ? '₹' + (avgPrice / 10000000).toFixed(2) + ' Cr' : '₹' + (avgPrice / 100000).toFixed(1) + ' L'}</b></div>
                                    <div>Avg Rate: <b>₹${Math.round(avgPpsf).toLocaleString('en-IN')}/sq.ft.</b></div>
                                    <div>Cities: <b>${d.cities_count || '—'}</b> | Listings: <b>${d.count.toLocaleString('en-IN')}</b></div>
                                    <div style="margin-top:4px;font-size:0.72rem;opacity:0.75;">Click state to explore cities</div>
                                </div>`;
                            layer.bindTooltip(tooltipHtml, {
                                sticky: true,
                                className: 'india-state-tooltip',
                                direction: 'auto'
                            });
                        } else {
                            layer.bindTooltip(`<b>${sName}</b><br>No dataset records`, {
                                sticky: true,
                                className: 'india-state-tooltip'
                            });
                        }

                        layer.on({
                            mouseover: (e) => {
                                const l = e.target;
                                l.setStyle({ weight: 2.5, color: theme.isDark ? '#ffffff' : '#0f172a', fillOpacity: 0.96 });
                                l.bringToFront();
                            },
                            mouseout: (e) => {
                                geoLayer.resetStyle(e.target);
                            },
                            click: () => {
                                if (d && onStateSelect) {
                                    onStateSelect(d);
                                }
                            }
                        });
                    }
                }).addTo(map);

                map.fitBounds(geoLayer.getBounds(), { padding: [12, 12] });

                // Add Ladakh UT marker overlay since standard GeoJSON combines J&K + Ladakh boundary
                const ladakhData = stateLookup['ladakh'];
                if (ladakhData) {
                    const lVal = Number(ladakhData[metric] ?? ladakhData.avg_price_inr ?? 0);
                    const ladakhMarker = L.circleMarker([ladakhData.lat, ladakhData.lon], {
                        radius: 8,
                        fillColor: getColor(lVal),
                        color: theme.isDark ? '#ffffff' : '#0f172a',
                        weight: 1.5,
                        fillOpacity: 0.92
                    }).addTo(map);
                    ladakhMarker.bindTooltip(`
                        <div>
                            <div style="font-weight:700;">Ladakh (UT)</div>
                            <div>Avg Price: <b>₹${((ladakhData.avg_price_inr || 0) / 100000).toFixed(1)} L</b></div>
                            <div>Avg Rate: <b>₹${Math.round(ladakhData.avg_price_per_sqft || 0).toLocaleString('en-IN')}/sq.ft.</b></div>
                            <div>Listings: <b>${ladakhData.count}</b> (Click to explore)</div>
                        </div>`, { className: 'india-state-tooltip' });
                    ladakhMarker.on('click', () => { if (onStateSelect) onStateSelect(ladakhData); });
                }

                // Add Color Legend
                const legend = L.control({ position: 'bottomright' });
                legend.onAdd = () => {
                    const div = L.DomUtil.create('div', 'map-legend');
                    const step = (maxVal - minVal) / colors.length;
                    const title = metric === 'avg_price_per_sqft' ? 'Avg Rate (₹/sq.ft.)' : 'Avg House Price';
                    let html = `<div class="map-legend-title">${title}</div>`;
                    for (let i = 0; i < colors.length; i++) {
                        const lo = minVal + i * step;
                        const hi = minVal + (i + 1) * step;
                        html += `
                            <div class="map-legend-item">
                                <span class="map-legend-swatch" style="background:${colors[i]}"></span>
                                <span>${formatMetric(lo)} – ${formatMetric(hi)}</span>
                            </div>`;
                    }
                    div.innerHTML = html;
                    return div;
                };
                legend.addTo(map);
                return;
            } catch (err) {
                console.warn('Leaflet choropleth fallback to Plotly scattergeo:', err);
            }
        }

        // Fallback Plotly scattergeo if Leaflet/GeoJSON fails
        const trace = {
            type: 'scattergeo',
            mode: 'markers+text',
            lat: stateGeoData.map(d => d.lat),
            lon: stateGeoData.map(d => d.lon),
            text: stateGeoData.map(d => d.state),
            textposition: 'top center',
            marker: {
                size: stateGeoData.map(d => Math.max(13, Math.min(34, Math.sqrt(d.count) * 2.5))),
                color: stateGeoData.map(d => d.avg_price),
                colorscale: theme.mapColorscale,
                colorbar: { title: 'Median Rate (₹ Lakhs)' }
            },
            hoverinfo: 'text',
            hovertext: stateGeoData.map(d => `<b>${d.state}</b><br>Listings: ${d.count}<br>Median: ₹${d.avg_price} L`)
        };
        Plotly.newPlot(elementId, [trace], {
            paper_bgcolor: 'transparent',
            geo: { scope: 'asia', center: { lat: 21.5, lon: 80.0 }, projection: { scale: 3.6 }, showland: true, landcolor: theme.mapLand },
            margin: { t: 20, r: 10, l: 10, b: 10 }
        }, this.plotlyConfig);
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
