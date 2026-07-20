/* ==========================================================================
   UNJFSC CLUSTERING DASHBOARD - FRONTEND CONTROLLER (JAVASCRIPT)
   ========================================================================== */

let currentDatasetMode = "matriculados"; // "matriculados" o "admision"

document.addEventListener("DOMContentLoaded", () => {
    // UI Elements
    const algorithmSelect = document.getElementById("algorithm-select");
    const btnRun = document.getElementById("btn-run");
    const chartLoader = document.querySelector(".chart-loader");
    
    // Dataset Tab Event Listeners
    const tabMatriculados = document.getElementById("tab-matriculados");
    const tabAdmision = document.getElementById("tab-admision");
    if (tabMatriculados && tabAdmision) {
        tabMatriculados.addEventListener("click", () => switchDataset("matriculados"));
        tabAdmision.addEventListener("click", () => switchDataset("admision"));
    }
    
    // Sliders & Badges
    const sliders = [
        { id: "kmeans-k", badgeId: "kmeans-k-val" },
        { id: "kmeans-iter", badgeId: "kmeans-iter-val" },
        { id: "dbscan-eps", badgeId: "dbscan-eps-val", precision: 2 },
        { id: "dbscan-min-samples", badgeId: "dbscan-min-samples-val" },
        { id: "hierarchical-n", badgeId: "hierarchical-n-val" }
    ];

    sliders.forEach(s => {
        const input = document.getElementById(s.id);
        const badge = document.getElementById(s.badgeId);
        if (input && badge) {
            input.addEventListener("input", (e) => {
                const val = parseFloat(e.target.value);
                badge.textContent = s.precision ? val.toFixed(s.precision) : val;
            });
        }
    });

    // Control panels toggling
    algorithmSelect.addEventListener("change", (e) => {
        const algo = e.target.value;
        document.querySelectorAll(".algo-controls").forEach(el => {
            el.classList.remove("active");
        });
        
        if (algo === "kmeans") {
            document.getElementById("kmeans-controls").classList.add("active");
        } else if (algo === "dbscan") {
            document.getElementById("dbscan-controls").classList.add("active");
        } else if (algo === "hierarchical") {
            document.getElementById("hierarchical-controls").classList.add("active");
        }
    });

    // Load general dataset stats upon loading
    fetchStats();

    // Event for training model
    btnRun.addEventListener("click", runClustering);

    // Initial run
    runClustering();
});

// Switch active dataset mode
function switchDataset(mode) {
    if (currentDatasetMode === mode) return;
    currentDatasetMode = mode;

    const tabMatriculados = document.getElementById("tab-matriculados");
    const tabAdmision = document.getElementById("tab-admision");
    const featuresMatriculados = document.getElementById("features-matriculados");
    const featuresAdmision = document.getElementById("features-admision");
    const loaderText = document.querySelector(".loader-text");

    if (mode === "matriculados") {
        tabMatriculados.classList.add("active");
        tabAdmision.classList.remove("active");
        featuresMatriculados.classList.add("active");
        featuresMatriculados.style.display = "flex";
        featuresAdmision.classList.remove("active");
        featuresAdmision.style.display = "none";
        
        if (loaderText) loaderText.textContent = "Procesando algoritmos de IA en tiempo real sobre 12,500 estudiantes...";
        
        fetchStats();
        runClustering();
    } else {
        tabMatriculados.classList.remove("active");
        tabAdmision.classList.add("active");
        featuresMatriculados.classList.remove("active");
        featuresMatriculados.style.display = "none";
        featuresAdmision.classList.add("active");
        featuresAdmision.style.display = "flex";
        
        if (loaderText) loaderText.textContent = "Procesando algoritmos de IA en tiempo real sobre 1,250 postulantes (Datos Reales)...";
        
        fetchRealStats();
        runClustering();
    }
}

// Fetch general stats of the dataset
function fetchStats() {
    fetch("/api/stats")
        .then(res => res.json())
        .then(data => {
            if (data.total_records) {
                document.getElementById("student-count-tag").textContent = `Matrícula: ${data.total_records.toLocaleString()} estudiantes`;
            }
        })
        .catch(err => console.error("Error al obtener estadísticas generales:", err));
}

// Fetch general stats of the real admission dataset
function fetchRealStats() {
    fetch("/api/real-stats")
        .then(res => res.json())
        .then(data => {
            if (data.total_records) {
                document.getElementById("student-count-tag").textContent = `Postulantes: ${data.total_records.toLocaleString()} (Reales Scrapeados)`;
            }
        })
        .catch(err => console.error("Error al obtener estadísticas de admisión reales:", err));
}

// Perform Clustering AJAX Request
function runClustering() {
    const btn = document.getElementById("btn-run");
    const chartLoader = document.querySelector(".chart-loader");
    const progressBar = document.getElementById("clustering-progress-bar");
    const progressText = document.getElementById("clustering-progress-text");
    
    // Add loading states
    btn.classList.add("loading");
    btn.disabled = true;
    
    if (chartLoader) {
        chartLoader.style.opacity = "1";
        chartLoader.style.pointerEvents = "auto";
    }

    // Reset Progress Bar
    if (progressBar) progressBar.style.width = "0%";
    if (progressText) progressText.textContent = "0%";

    let currentProgress = 0;
    const progressInterval = setInterval(() => {
        if (currentProgress < 90) {
            currentProgress += Math.floor(Math.random() * 8) + 4; // Incremento aleatorio entre 4 y 11%
            if (currentProgress > 90) currentProgress = 90;
            if (progressBar) progressBar.style.width = `${currentProgress}%`;
            if (progressText) progressText.textContent = `${currentProgress}%`;
        }
    }, 40);

    // Gather selected features from the active group
    const selectedFeatures = [];
    const activeGroupSelector = currentDatasetMode === "matriculados" ? "#features-matriculados" : "#features-admision";
    document.querySelectorAll(`${activeGroupSelector} input[type='checkbox']`).forEach(cb => {
        if (cb.checked) {
            selectedFeatures.push(cb.value);
        }
    });

    if (selectedFeatures.length === 0) {
        clearInterval(progressInterval);
        alert("Por favor, seleccione al menos una variable de entrada.");
        btn.classList.remove("loading");
        btn.disabled = false;
        if (chartLoader) chartLoader.style.opacity = "0";
        return;
    }

    const algo = document.getElementById("algorithm-select").value;
    let payload = {
        algorithm: algo,
        features: selectedFeatures
    };

    // Gather specific parameters
    if (algo === "kmeans") {
        payload.k = parseInt(document.getElementById("kmeans-k").value);
        payload.init = document.getElementById("kmeans-init").value;
        payload.max_iter = parseInt(document.getElementById("kmeans-iter").value);
    } else if (algo === "dbscan") {
        payload.eps = parseFloat(document.getElementById("dbscan-eps").value);
        payload.min_samples = parseInt(document.getElementById("dbscan-min-samples").value);
    } else if (algo === "hierarchical") {
        payload.n_clusters = parseInt(document.getElementById("hierarchical-n").value);
        payload.linkage = document.getElementById("hierarchical-linkage").value;
    }

    // Determine the active API endpoint based on selected dataset
    const endpoint = currentDatasetMode === "matriculados" ? "/api/cluster" : "/api/real-cluster";

    // API Post Request
    fetch(endpoint, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(response => {
        // Complete the progress bar before fading out
        clearInterval(progressInterval);
        if (progressBar) progressBar.style.width = "100%";
        if (progressText) progressText.textContent = "100%";

        setTimeout(() => {
            btn.classList.remove("loading");
            btn.disabled = false;
            if (chartLoader) {
                chartLoader.style.opacity = "0";
                chartLoader.style.pointerEvents = "none";
            }

            if (response.error) {
                alert("Error del backend: " + response.error);
                return;
            }

            updateDashboard(response);
        }, 300); // Pequeña pausa para apreciar el 100%
    })
    .catch(err => {
        clearInterval(progressInterval);
        btn.classList.remove("loading");
        btn.disabled = false;
        if (chartLoader) {
            chartLoader.style.opacity = "0";
            chartLoader.style.pointerEvents = "none";
        }
        alert("Error en la conexión con el servidor.");
        console.error(err);
    });
}

// Update UI with backend response
function updateDashboard(data) {
    // 1. Update Metrics Cards
    try {
        document.getElementById("val-silhouette").textContent = 
            (data.silhouette !== undefined && data.silhouette !== null) ? data.silhouette.toFixed(4) : "0.0000";
        document.getElementById("val-calinski").textContent = 
            (data.calinski !== undefined && data.calinski !== null) ? Math.round(data.calinski).toLocaleString() : "0";
        document.getElementById("val-clusters-count").textContent = 
            (data.clusters_count !== undefined && data.clusters_count !== null) ? data.clusters_count : "--";
        document.getElementById("val-time").textContent = 
            (data.execution_time !== undefined && data.execution_time !== null) ? `${data.execution_time.toFixed(3)}s` : "0.000s";
    } catch (e) {
        console.error("Error al actualizar las tarjetas de métricas:", e);
    }

    // 2. Render Plotly Scatter Plots and Bars
    try {
        renderChart(data);
    } catch (e) {
        console.error("Error en renderChart (PCA):", e);
        const container = document.getElementById("cluster-chart");
        if (container) container.innerHTML = `<div class="chart-error-msg" style="padding: 20px; color: var(--color-danger); text-align: center;">Error al renderizar Mapa PCA: ${e.message}</div>`;
    }

    try {
        renderReglamentoChart(data);
    } catch (e) {
        console.error("Error en renderReglamentoChart (Reglamento):", e);
        const container = document.getElementById("reglamento-chart");
        if (container) container.innerHTML = `<div class="chart-error-msg" style="padding: 20px; color: var(--color-danger); text-align: center;">Error al renderizar Gráfico de Reglamento: ${e.message}</div>`;
    }

    try {
        renderFacultadesChart(data);
    } catch (e) {
        console.error("Error en renderFacultadesChart (Facultades):", e);
        const container = document.getElementById("facultades-chart");
        if (container) container.innerHTML = `<div class="chart-error-msg" style="padding: 20px; color: var(--color-danger); text-align: center;">Error al renderizar Gráfico por Facultades: ${e.message}</div>`;
    }

    // 3. Render Cluster Profile Cards
    try {
        renderProfiles(data.cluster_profiles);
    } catch (e) {
        console.error("Error en renderProfiles (Perfiles):", e);
        const container = document.getElementById("profiles-grid");
        if (container) container.innerHTML = `<div class="chart-error-msg" style="padding: 20px; color: var(--color-danger); text-align: center;">Error al renderizar Tarjetas de Perfiles: ${e.message}</div>`;
    }
}

// Render the 2D Scatter Plot of PCA
function renderChart(data) {
    const container = document.getElementById("cluster-chart");
    
    // Distribute data points by cluster label
    const tracesMap = {};
    
    data.plot_data.forEach(item => {
        const c = item.cluster;
        if (!tracesMap[c]) {
            const clusterName = c === -1 ? 'Ruido / Outliers' : `Cluster ${(data.algorithm !== 'dbscan' ? (c + 1) : c)}`;
            tracesMap[c] = {
                x: [],
                y: [],
                text: [],
                mode: 'markers',
                type: 'scatter',
                name: clusterName,
                marker: {
                    size: 6.5,
                    opacity: 0.8,
                    line: {
                        color: 'rgba(255,255,255,0.1)',
                        width: 0.5
                    }
                },
                hoverinfo: 'text'
            };
        }
        
        tracesMap[c].x.push(item.x);
        tracesMap[c].y.push(item.y);
        
        // Tooltip detail
        const clusterLabel = c === -1 ? 'Ruido' : (data.algorithm !== 'dbscan' ? (c + 1) : c);
        let tooltip = "";
        
        if (currentDatasetMode === "matriculados") {
            tooltip = `<b>${item.id}</b><br>` +
                      `Escuela: ${item.school}<br>` +
                      `P. Ponderado: ${item.gpa.toFixed(2)}<br>` +
                      `Asistencia: ${item.attendance.toFixed(1)}%<br>` +
                      `Aula Virtual: ${item.virtual_hours.toFixed(1)} hrs/sem<br>` +
                      `NSE: ${item.nse}<br>` +
                      `Cluster Asignado: <b>${clusterLabel}</b>`;
        } else {
            tooltip = `<b>${item.id}</b><br>` +
                      `Escuela: ${item.school}<br>` +
                      `Puntaje Examen: ${item.score.toFixed(2)}<br>` +
                      `R. Correctas: ${item.correct}<br>` +
                      `R. Incorrectas: ${item.incorrect}<br>` +
                      `P. en Blanco: ${item.blank}<br>` +
                      `Resultado: <b>${item.result}</b><br>` +
                      `Cluster Asignado: <b>${clusterLabel}</b>`;
        }
        
        tracesMap[c].text.push(tooltip);
    });

    // Custom Neon Palette Colors for clusters
    const neonColors = [
        '#6366f1',  // Indigo
        '#06b6d4',  // Cyan
        '#f59e0b',  // Amber
        '#10b981',  // Emerald
        '#ec4899',  // Pink
        '#8b5cf6',  // Purple
        '#f97316',  // Orange
        '#3b82f6',  // Blue
        '#14b8a6',  // Teal
        '#eab308'   // Yellow
    ];

    const traces = Object.keys(tracesMap).map((cKey, idx) => {
        const trace = tracesMap[cKey];
        const clusterNum = parseInt(cKey);
        
        if (clusterNum === -1) {
            // Noise styling
            trace.marker.color = '#ef4444'; // Red for DBSCAN noise
            trace.marker.symbol = 'x';
            trace.marker.size = 8;
        } else {
            trace.marker.color = neonColors[idx % neonColors.length];
        }
        return trace;
    });

    const layout = {
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        margin: { t: 30, r: 20, l: 40, b: 45 },
        hovermode: 'closest',
        showlegend: true,
        legend: {
            font: { color: '#94a3b8', family: 'Outfit, sans-serif', size: 11 },
            bgcolor: 'rgba(17,20,27,0.3)'
        },
        xaxis: {
            title: { text: 'Componente Principal 1 (PCA X)', font: { color: '#64748b', family: 'Space Grotesk' } },
            gridcolor: 'rgba(255,255,255,0.02)',
            zerolinecolor: 'rgba(255,255,255,0.05)',
            tickfont: { color: '#64748b', family: 'Outfit' }
        },
        yaxis: {
            title: { text: 'Componente Principal 2 (PCA Y)', font: { color: '#64748b', family: 'Space Grotesk' } },
            gridcolor: 'rgba(255,255,255,0.02)',
            zerolinecolor: 'rgba(255,255,255,0.05)',
            tickfont: { color: '#64748b', family: 'Outfit' }
        }
    };

    const config = {
        responsive: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['select2d', 'lasso2d', 'toggleSpikelines', 'hoverCompareCartesian']
    };

    Plotly.newPlot(container, traces, layout, config);
}

// Render dynamic Cluster Profiles Cards
function renderProfiles(profiles) {
    const grid = document.getElementById("profiles-grid");
    grid.innerHTML = ""; // Clear

    if (!profiles || profiles.length === 0) {
        grid.innerHTML = "<p class='chart-info'>No se generaron perfiles de clusters.</p>";
        return;
    }

    profiles.forEach(p => {
        const card = document.createElement("div");
        const theme = p.color_theme || "success";
        card.className = `profile-card border-${theme}`;
        
        const sizeVal = p.size !== undefined && p.size !== null ? p.size.toLocaleString() : "0";
        const pctVal = p.percentage !== undefined && p.percentage !== null ? p.percentage.toFixed(1) : "0.0";
        const riskLevel = p.risk_level || "Bajo Riesgo ✅";

        if (currentDatasetMode === "matriculados") {
            const rawGpa = p.avg_gpa !== undefined && p.avg_gpa !== null ? p.avg_gpa : 0.0;
            const gpaVal = rawGpa.toFixed(2);
            
            const attendanceVal = p.avg_attendance !== undefined && p.avg_attendance !== null ? p.avg_attendance.toFixed(1) : "0.0";
            const virtualVal = p.avg_virtual !== undefined && p.avg_virtual !== null ? p.avg_virtual.toFixed(1) : "0.0";
            const participationVal = p.avg_participation !== undefined && p.avg_participation !== null ? p.avg_participation.toFixed(1) : "0.0";
            const ageVal = p.avg_age !== undefined && p.avg_age !== null ? p.avg_age.toFixed(1) : "0.0";
            
            const nseVal = p.nse_mode || "N/D";
            const facultyVal = p.top_faculty || "N/D";

            card.innerHTML = `
                <div class="profile-card-header">
                    <h4>${p.name || 'Grupo'}</h4>
                    <span class="cluster-tag ${theme}">${riskLevel}</span>
                </div>
                <div class="profile-stats">
                    <div class="stat-row">
                        <span class="stat-label">Tamaño Poblacional</span>
                        <span class="stat-value stat-highlight">${sizeVal} alumnos (${pctVal}%)</span>
                    </div>
                    <div class="stat-divider"></div>
                    <div class="stat-row">
                        <span class="stat-label">Promedio Ponderado Medio</span>
                        <span class="stat-value" style="color: ${rawGpa < 11.0 ? '#ef4444' : '#10b981'}">${gpaVal}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Asistencia Promedio</span>
                        <span class="stat-value">${attendanceVal}%</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Uso de Aula Virtual</span>
                        <span class="stat-value">${virtualVal} hrs/sem</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Nivel de Participación</span>
                        <span class="stat-value">${participationVal} / 10</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Edad Promedio</span>
                        <span class="stat-value">${ageVal} años</span>
                    </div>
                    <div class="stat-divider"></div>
                    <div class="stat-row">
                        <span class="stat-label">Condición NSE Típica</span>
                        <span class="stat-value stat-highlight">${nseVal}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Facultad Predominante</span>
                        <span class="stat-value" style="font-size: 0.76rem; max-width: 140px; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${facultyVal}">${facultyVal}</span>
                    </div>
                </div>
            `;
        } else {
            const scoreVal = p.avg_score !== undefined && p.avg_score !== null ? p.avg_score.toFixed(2) : "0.00";
            const correctVal = p.avg_correct !== undefined && p.avg_correct !== null ? p.avg_correct.toFixed(1) : "0.0";
            const incorrectVal = p.avg_incorrect !== undefined && p.avg_incorrect !== null ? p.avg_incorrect.toFixed(1) : "0.0";
            const blankVal = p.avg_blank !== undefined && p.avg_blank !== null ? p.avg_blank.toFixed(1) : "0.0";
            const admittedPctVal = p.admitted_pct !== undefined && p.admitted_pct !== null ? p.admitted_pct.toFixed(1) : "0.0";
            
            const facultyVal = p.top_faculty || "N/D";
            const schoolVal = p.top_school || "N/D";

            card.innerHTML = `
                <div class="profile-card-header">
                    <h4>${p.name || 'Grupo'}</h4>
                    <span class="cluster-tag ${theme}">${riskLevel}</span>
                </div>
                <div class="profile-stats">
                    <div class="stat-row">
                        <span class="stat-label">Tamaño Poblacional</span>
                        <span class="stat-value stat-highlight">${sizeVal} postulantes (${pctVal}%)</span>
                    </div>
                    <div class="stat-divider"></div>
                    <div class="stat-row">
                        <span class="stat-label">Puntaje Promedio Examen</span>
                        <span class="stat-value" style="color: ${p.avg_score < 110.0 ? '#ef4444' : '#10b981'}">${scoreVal}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Tasa de Ingreso</span>
                        <span class="stat-value" style="font-weight: 700; color: var(--color-cyan);">${admittedPctVal}%</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Respuestas Correctas</span>
                        <span class="stat-value">${correctVal} / 100</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Respuestas Incorrectas</span>
                        <span class="stat-value">${incorrectVal} / 100</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Preguntas en Blanco</span>
                        <span class="stat-value">${blankVal} / 100</span>
                    </div>
                    <div class="stat-divider"></div>
                    <div class="stat-row">
                        <span class="stat-label">Facultad Predominante</span>
                        <span class="stat-value" style="font-size: 0.76rem; max-width: 140px; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${facultyVal}">${facultyVal}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Carrera Predominante</span>
                        <span class="stat-value" style="font-size: 0.76rem; max-width: 140px; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${schoolVal}">${schoolVal}</span>
                    </div>
                </div>
            `;
        }
        
        grid.appendChild(card);
    });
}

// Render the 2D Scatter Plot of Asistencia vs Promedio Ponderado / Correctas vs Puntaje
function renderReglamentoChart(data) {
    const container = document.getElementById("reglamento-chart");
    const titleContainer = container.closest(".chart-box").querySelector("h2");
    
    // Distribute data points by cluster label
    const tracesMap = {};
    
    data.plot_data.forEach(item => {
        const c = item.cluster;
        if (!tracesMap[c]) {
            const clusterName = c === -1 ? 'Ruido / Outliers' : `Cluster ${(data.algorithm !== 'dbscan' ? (c + 1) : c)}`;
            tracesMap[c] = {
                x: [],
                y: [],
                text: [],
                mode: 'markers',
                type: 'scatter',
                name: clusterName,
                marker: {
                    size: 6,
                    opacity: 0.75,
                    line: {
                        color: 'rgba(255,255,255,0.1)',
                        width: 0.5
                    }
                },
                hoverinfo: 'text'
            };
        }
        
        const clusterLabel = c === -1 ? 'Ruido' : (data.algorithm !== 'dbscan' ? (c + 1) : c);
        
        if (currentDatasetMode === "matriculados") {
            // Eje X: Promedio Ponderado, Eje Y: Asistencia
            tracesMap[c].x.push(item.gpa);
            tracesMap[c].y.push(item.attendance);
            
            const tooltip = `<b>${item.id}</b><br>` +
                            `Escuela: ${item.school}<br>` +
                            `P. Ponderado: <b>${item.gpa.toFixed(2)}</b><br>` +
                            `Asistencia: <b>${item.attendance.toFixed(1)}%</b><br>` +
                            `Cluster: <b>${clusterLabel}</b>`;
            tracesMap[c].text.push(tooltip);
        } else {
            // Eje X: Respuestas Correctas, Eje Y: Puntaje Examen
            tracesMap[c].x.push(item.correct);
            tracesMap[c].y.push(item.score);
            
            const tooltip = `<b>${item.id}</b><br>` +
                            `Escuela: ${item.school}<br>` +
                            `Correctas: <b>${item.correct}</b><br>` +
                            `Puntaje Examen: <b>${item.score.toFixed(2)}</b><br>` +
                            `Resultado: <b>${item.result}</b><br>` +
                            `Cluster: <b>${clusterLabel}</b>`;
            tracesMap[c].text.push(tooltip);
        }
    });

    const neonColors = [
        '#6366f1', '#06b6d4', '#f59e0b', '#10b981', '#ec4899',
        '#8b5cf6', '#f97316', '#3b82f6', '#14b8a6', '#eab308'
    ];

    const traces = Object.keys(tracesMap).map((cKey, idx) => {
        const trace = tracesMap[cKey];
        const clusterNum = parseInt(cKey);
        
        if (clusterNum === -1) {
            trace.marker.color = '#ef4444';
            trace.marker.symbol = 'x';
            trace.marker.size = 7;
        } else {
            trace.marker.color = neonColors[idx % neonColors.length];
        }
        return trace;
    });

    let layout = {};

    if (currentDatasetMode === "matriculados") {
        if (titleContainer) titleContainer.textContent = "Plano del Reglamento General UNJFSC (Asistencia vs. Promedio)";
        layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            margin: { t: 30, r: 20, l: 45, b: 45 },
            hovermode: 'closest',
            showlegend: false,
            xaxis: {
                title: { text: 'Promedio Ponderado (Escala Vigesimal)', font: { color: '#64748b', family: 'Space Grotesk', size: 10 } },
                gridcolor: 'rgba(255,255,255,0.02)',
                zeroline: false,
                tickfont: { color: '#64748b', family: 'Outfit', size: 9 },
                range: [4.5, 20.5]
            },
            yaxis: {
                title: { text: 'Asistencia (%)', font: { color: '#64748b', family: 'Space Grotesk', size: 10 } },
                gridcolor: 'rgba(255,255,255,0.02)',
                zeroline: false,
                tickfont: { color: '#64748b', family: 'Outfit', size: 9 },
                range: [42, 103]
            },
            shapes: [
                {
                    type: 'line',
                    x0: 11, y0: 40, x1: 11, y1: 100,
                    line: { color: 'rgba(239, 68, 68, 0.4)', width: 1.5, dash: 'dash' }
                },
                {
                    type: 'line',
                    x0: 4, y0: 70, x1: 20, y1: 70,
                    line: { color: 'rgba(245, 158, 11, 0.4)', width: 1.5, dash: 'dash' }
                }
            ],
            annotations: [
                {
                    x: 17, y: 95, text: 'Aprobado Activo ✅',
                    showarrow: false, font: { color: 'rgba(16, 185, 129, 0.6)', size: 8, family: 'Space Grotesk' },
                    bgcolor: 'rgba(16, 185, 129, 0.04)', bordercolor: 'rgba(16, 185, 129, 0.1)', borderpad: 3
                },
                {
                    x: 7.5, y: 95, text: 'Riesgo Académico ⚠️',
                    showarrow: false, font: { color: 'rgba(239, 68, 68, 0.6)', size: 8, family: 'Space Grotesk' },
                    bgcolor: 'rgba(239, 68, 68, 0.04)', bordercolor: 'rgba(239, 68, 68, 0.1)', borderpad: 3
                },
                {
                    x: 17, y: 55, text: 'Riesgo Asistencia ⏳',
                    showarrow: false, font: { color: 'rgba(245, 158, 11, 0.6)', size: 8, family: 'Space Grotesk' },
                    bgcolor: 'rgba(245, 158, 11, 0.04)', bordercolor: 'rgba(245, 158, 11, 0.1)', borderpad: 3
                },
                {
                    x: 7.5, y: 55, text: 'Peligro Crítico Deserción 🚨',
                    showarrow: false, font: { color: 'rgba(239, 68, 68, 0.7)', size: 8, family: 'Space Grotesk' },
                    bgcolor: 'rgba(239, 68, 68, 0.07)', bordercolor: 'rgba(239, 68, 68, 0.2)', borderpad: 3
                }
            ]
        };
    } else {
        if (titleContainer) titleContainer.textContent = "Plano de Selectividad de Admisión (Correctas vs. Puntaje)";
        layout = {
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            margin: { t: 30, r: 20, l: 45, b: 45 },
            hovermode: 'closest',
            showlegend: false,
            xaxis: {
                title: { text: 'Respuestas Correctas (sobre 100)', font: { color: '#64748b', family: 'Space Grotesk', size: 10 } },
                gridcolor: 'rgba(255,255,255,0.02)',
                zeroline: false,
                tickfont: { color: '#64748b', family: 'Outfit', size: 9 },
                range: [0, 105]
            },
            yaxis: {
                title: { text: 'Puntaje de Examen (0-400)', font: { color: '#64748b', family: 'Space Grotesk', size: 10 } },
                gridcolor: 'rgba(255,255,255,0.02)',
                zeroline: false,
                tickfont: { color: '#64748b', family: 'Outfit', size: 9 },
                range: [0, 420]
            },
            shapes: [
                {
                    type: 'line',
                    x0: 0, y0: 110, x1: 100, y1: 110,
                    line: { color: 'rgba(239, 68, 68, 0.4)', width: 1.5, dash: 'dash' }
                },
                {
                    type: 'line',
                    x0: 0, y0: 300, x1: 100, y1: 300,
                    line: { color: 'rgba(16, 185, 129, 0.4)', width: 1.5, dash: 'dash' }
                }
            ],
            annotations: [
                {
                    x: 80, y: 350, text: 'Medicina (Aptos) 🏆',
                    showarrow: false, font: { color: 'rgba(16, 185, 129, 0.7)', size: 8, family: 'Space Grotesk' },
                    bgcolor: 'rgba(16, 185, 129, 0.04)', bordercolor: 'rgba(16, 185, 129, 0.1)', borderpad: 3
                },
                {
                    x: 60, y: 220, text: 'Ingreso Competitivo 🎓',
                    showarrow: false, font: { color: 'rgba(6, 182, 212, 0.7)', size: 8, family: 'Space Grotesk' },
                    bgcolor: 'rgba(6, 182, 212, 0.04)', bordercolor: 'rgba(6, 182, 212, 0.1)', borderpad: 3
                },
                {
                    x: 20, y: 60, text: 'No Ingresó ❌',
                    showarrow: false, font: { color: 'rgba(239, 68, 68, 0.7)', size: 8, family: 'Space Grotesk' },
                    bgcolor: 'rgba(239, 68, 68, 0.04)', bordercolor: 'rgba(239, 68, 68, 0.1)', borderpad: 3
                }
            ]
        };
    }

    const config = {
        responsive: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['select2d', 'lasso2d', 'toggleSpikelines', 'hoverCompareCartesian']
    };

    Plotly.newPlot(container, traces, layout, config);
}

// Render stacked bars of cluster distribution by Faculty
function renderFacultadesChart(data) {
    const container = document.getElementById("facultades-chart");
    if (!container) return;
    
    // 1. Gather all unique faculties and sort them
    const facultiesList = [...new Set(data.plot_data.map(item => item.faculty))].sort();
    
    const facultyShortNames = {
        "Educación": "Educación",
        "Ingeniería Industrial, Sistemas e Informática": "FIISI",
        "Ciencias": "Ciencias",
        "Ciencias Empresariales": "Empresariales",
        "Ingeniería Agraria, Industrias Alimentarias y Ambiental": "Agraria/Amb.",
        "Ciencias Sociales": "Sociales",
        "Ciencias Económicas, Contables y Financieras": "Económicas",
        "Ingeniería Química y Metalúrgica": "Fiquim",
        "Ingeniería Pesquera": "Pesquera",
        "Medicina Humana": "Medicina",
        "Derecho y Ciencias Políticas": "Derecho",
        "Ciencias Agropecuarias": "Agropecuarias",
        "Bromatología y Nutrición": "Nutrición"
    };

    const xLabels = facultiesList.map(f => {
        if (!f) return "N/D";
        const strF = String(f);
        return facultyShortNames[strF] || (strF.length > 10 ? strF.substring(0, 10) + "..." : strF);
    });

    // 2. Count clusters per faculty
    const clustersList = [...new Set(data.plot_data.map(item => item.cluster))].sort((a,b) => a-b);
    
    const tracesMap = {};
    clustersList.forEach(c => {
        tracesMap[c] = {
            x: xLabels,
            y: Array(facultiesList.length).fill(0),
            name: c === -1 ? 'Ruido / Outliers' : `Cluster ${(data.algorithm !== 'dbscan' ? (c + 1) : c)}`,
            type: 'bar',
            marker: {}
        };
    });

    data.plot_data.forEach(item => {
        const c = item.cluster;
        const facIdx = facultiesList.indexOf(item.faculty);
        if (facIdx !== -1 && tracesMap[c]) {
            tracesMap[c].y[facIdx]++;
        }
    });

    const neonColors = [
        '#6366f1', '#06b6d4', '#f59e0b', '#10b981', '#ec4899',
        '#8b5cf6', '#f97316', '#3b82f6', '#14b8a6', '#eab308'
    ];

    const traces = Object.keys(tracesMap).map((cKey, idx) => {
        const trace = tracesMap[cKey];
        const clusterNum = parseInt(cKey);
        
        if (clusterNum === -1) {
            trace.marker.color = 'rgba(239, 68, 68, 0.7)';
        } else {
            trace.marker.color = neonColors[idx % neonColors.length];
        }
        return trace;
    });

    const layout = {
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        margin: { t: 30, r: 20, l: 40, b: 65 },
        barmode: 'stack',
        hovermode: 'closest',
        showlegend: false,
        xaxis: {
            gridcolor: 'rgba(255,255,255,0.01)',
            tickangle: -30,
            tickfont: { color: '#64748b', family: 'Outfit', size: 8.5 }
        },
        yaxis: {
            title: { text: 'Alumnos (Muestra)', font: { color: '#64748b', family: 'Space Grotesk', size: 10 } },
            gridcolor: 'rgba(255,255,255,0.02)',
            tickfont: { color: '#64748b', family: 'Outfit', size: 9 }
        }
    };

    const config = {
        responsive: true,
        displaylogo: false
    };

    Plotly.newPlot(container, traces, layout, config);
}
