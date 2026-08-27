const SESSION_ID = window.location.pathname.split("/").pop();
let currentDashboardData = null;
let chartInstances = {};

document.addEventListener("DOMContentLoaded", () => {
    fetchDashboardData();
    setupTabs();
});

function setupTabs() {
    document.querySelectorAll("#sidebar-nav button").forEach(btn => {
        btn.addEventListener("click", (e) => {
            document.querySelectorAll("#sidebar-nav button").forEach(b => {
                b.classList.remove("bg-slate-100", "dark:bg-slate-800", "text-brand-600", "dark:text-brand-400");
            });
            e.currentTarget.classList.add("bg-slate-100", "dark:bg-slate-800", "text-brand-600", "dark:text-brand-400");
            
            const tabId = e.currentTarget.getAttribute("data-tab");
            document.querySelectorAll(".tab-content").forEach(tc => tc.classList.add("hidden"));
            document.getElementById(`tab-${tabId}`).classList.remove("hidden");
        });
    });
}

function showLoader() {
    document.getElementById("loader-overlay").classList.remove("hidden");
}

function hideLoader() {
    document.getElementById("loader-overlay").classList.add("hidden");
}

async function fetchDashboardData() {
    showLoader();
    try {
        const res = await fetch(`/api/dashboard/${SESSION_ID}`);
        if (!res.ok) throw new Error("Failed to fetch dashboard data");
        const data = await res.json();
        currentDashboardData = data;
        
        populateDashboardUI(data);
    } catch (err) {
        showToast(err.message, "error");
    } finally {
        hideLoader();
    }
}

function populateDashboardUI(data) {
    document.getElementById("dashboard-title").textContent = data.template.charAt(0).toUpperCase() + data.template.slice(1) + " Dashboard";
    document.getElementById("sidebar-filename").textContent = data.file_name;
    document.getElementById("sidebar-template-badge").innerHTML = `<i class="fas fa-layer-group"></i> <span>${data.template.toUpperCase()}</span>`;
    
    // Data Quality
    const dq = data.insights?.data_quality_score || 0;
    document.getElementById("dq-score-text").textContent = `${dq}%`;
    document.getElementById("dq-bar-fill").style.width = `${dq}%`;
    
    // Insights Tab
    document.getElementById("executive-summary").textContent = data.insights?.summary || "No summary available.";
    renderInsights(data.insights, data.cleaning_report);
    
    renderKPIs(data.kpis);
    renderCharts(data.charts);
    renderFilters(data.filters);
    
    // We don't load the full data table initially to save bandwidth. 
    // We could fetch a sample here via a new API call if we wanted, but the backend doesn't have a specific table endpoint yet.
    // Instead we rely on the export functionality for full data, and maybe show just the profile data here.
    renderDataProfileTable(data.profile);
}

function renderKPIs(kpis) {
    const container = document.getElementById("kpi-container");
    container.innerHTML = "";
    kpis.forEach((kpi, i) => {
        const div = document.createElement("div");
        div.className = "glass-card rounded-xl p-6 border border-slate-200 dark:border-slate-800 flex flex-col justify-center shadow-sm hover:shadow-md transition-shadow";
        
        let colorClass = "text-blue-600 dark:text-blue-400";
        if (kpi.color === "green" || kpi.color === "emerald") colorClass = "text-emerald-600 dark:text-emerald-400";
        if (kpi.color === "red") colorClass = "text-rose-600 dark:text-rose-400";
        if (kpi.color === "orange") colorClass = "text-amber-500 dark:text-amber-400";
        
        div.innerHTML = `
            <div class="text-sm font-medium text-slate-500 dark:text-slate-400 mb-2 uppercase tracking-wide">${kpi.label}</div>
            <div class="text-3xl font-bold ${colorClass} truncate">${kpi.value}</div>
        `;
        container.appendChild(div);
    });
}

function renderCharts(charts) {
    const container = document.getElementById("charts-container");
    container.innerHTML = "";
    
    Object.values(chartInstances).forEach(c => c.destroy());
    chartInstances = {};
    
    charts.forEach((chart, index) => {
        const div = document.createElement("div");
        div.className = "glass-card rounded-xl p-4 border border-slate-200 dark:border-slate-800 flex flex-col shadow-sm";
        
        div.innerHTML = `
            <div class="flex justify-between items-center mb-4 px-2">
                <h4 class="font-bold text-slate-800 dark:text-slate-100">${chart.title}</h4>
                <span class="text-xs font-semibold bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded text-slate-500 uppercase">${chart.type}</span>
            </div>
            <div class="relative flex-1 min-h-[300px] w-full">
                <canvas id="chart_${index}"></canvas>
            </div>
        `;
        container.appendChild(div);
    });
    
    setTimeout(() => {
        const isDark = document.documentElement.classList.contains('dark');
        const textColor = isDark ? '#94a3b8' : '#64748b';
        const gridColor = isDark ? '#334155' : '#f1f5f9';

        charts.forEach((chart, index) => {
            const ctx = document.getElementById(`chart_${index}`);
            if (ctx) {
                // Apply theme config to chart options
                if (!chart.options) chart.options = {};
                if (!chart.options.scales) chart.options.scales = {};
                
                if (chart.type !== 'pie' && chart.type !== 'doughnut' && chart.type !== 'radar') {
                    if (!chart.options.scales.x) chart.options.scales.x = {};
                    if (!chart.options.scales.y) chart.options.scales.y = {};
                    
                    chart.options.scales.x.ticks = { color: textColor, font: {family: 'Inter'} };
                    chart.options.scales.x.grid = { color: gridColor };
                    chart.options.scales.y.ticks = { color: textColor, font: {family: 'Inter'} };
                    chart.options.scales.y.grid = { color: gridColor };
                }
                
                if (chart.options.plugins && chart.options.plugins.legend) {
                    chart.options.plugins.legend.labels = { color: textColor, font: {family: 'Inter'} };
                }

                chartInstances[`chart_${index}`] = new Chart(ctx, {
                    type: chart.type,
                    data: chart.data,
                    options: chart.options
                });
            }
        });
    }, 100);
}

function renderInsights(insights, cleaning_report) {
    const container = document.getElementById("insights-container");
    container.innerHTML = "";
    (insights?.key_insights || []).forEach(ins => {
        const div = document.createElement("div");
        div.className = `p-4 rounded-lg bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-700 shadow-sm`;
        div.innerHTML = `
            <h4 class="font-bold text-sm mb-2 text-slate-800 dark:text-slate-200">${ins.icon || ''} ${ins.title}</h4>
            <p class="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">${ins.description}</p>
        `;
        container.appendChild(div);
    });
    
    const recList = document.getElementById("recommendations-list");
    recList.innerHTML = "";
    (insights?.recommendations || []).forEach((rec, i) => {
        const li = document.createElement("li");
        li.className = "flex gap-2 items-start";
        li.innerHTML = `<span class="bg-brand-100 dark:bg-brand-900 text-brand-600 dark:text-brand-400 rounded-full w-5 h-5 flex items-center justify-center text-xs flex-shrink-0 mt-0.5">${i+1}</span> <span>${rec}</span>`;
        recList.appendChild(li);
    });

    const cleanList = document.getElementById("cleaning-report-list");
    cleanList.innerHTML = "";
    if (cleaning_report) {
        cleanList.innerHTML = `
            <li>Rows Initial: <b>${cleaning_report.initial_rows}</b> → Final: <b>${cleaning_report.final_rows}</b></li>
            <li>Cols Initial: <b>${cleaning_report.initial_cols}</b> → Final: <b>${cleaning_report.final_cols}</b></li>
            <li>Duplicates Removed: <b>${cleaning_report.duplicate_rows_removed}</b></li>
        `;
    }
}

function renderFilters(filters) {
    const container = document.getElementById("filters-container");
    // Clear everything except the 'Filters:' span
    Array.from(container.children).forEach(c => {
        if (c.tagName === 'SELECT') c.remove();
    });
    
    Object.keys(filters || {}).forEach(col => {
        const select = document.createElement("select");
        select.className = "bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs rounded-md px-2 py-1.5 outline-none focus:ring-1 focus:ring-brand-500 shadow-sm cursor-pointer";
        select.setAttribute("data-col", col);
        select.onchange = applyFilters;
        
        let options = `<option value="all">${col}: All</option>`;
        filters[col].forEach(val => options += `<option value="${val}">${val}</option>`);
        select.innerHTML = options;
        container.appendChild(select);
    });
}

function renderDataProfileTable(profile) {
    const head = document.getElementById("data-table-head");
    const body = document.getElementById("data-table-body");
    
    head.innerHTML = `
        <tr>
            <th class="px-6 py-3">Column Name</th>
            <th class="px-6 py-3">Type</th>
            <th class="px-6 py-3">Key Stats</th>
        </tr>
    `;
    
    body.innerHTML = "";
    Object.keys(profile || {}).forEach(col => {
        const info = profile[col];
        const tr = document.createElement("tr");
        
        let statsHtml = "";
        if (info.type === 'numeric') {
            statsHtml = `Mean: ${info.mean.toFixed(2)} | Min: ${info.min} | Max: ${info.max} | Outliers: ${info.outlier_count}`;
        } else if (info.type === 'categorical') {
            statsHtml = `Unique: ${info.unique_count} | Top: ${info.top_value} (${info.top_frequency})`;
        } else if (info.type === 'datetime') {
            statsHtml = `Range: ${info.min_date} to ${info.max_date} (${info.date_range_days} days)`;
        } else {
            statsHtml = `-`;
        }
        
        tr.innerHTML = `
            <td class="px-6 py-4 font-medium">${col}</td>
            <td class="px-6 py-4"><span class="px-2 py-1 bg-slate-100 dark:bg-slate-700 rounded text-xs">${info.type}</span></td>
            <td class="px-6 py-4 text-xs text-slate-500 dark:text-slate-400">${statsHtml}</td>
        `;
        body.appendChild(tr);
    });
}

async function applyFilters() {
    const payload = {};
    document.querySelectorAll("#filters-container select").forEach(s => {
        payload[s.getAttribute("data-col")] = s.value;
    });
    
    showLoader();
    try {
        const res = await fetch(`/api/filter/${SESSION_ID}`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload)
        });
        if (!res.ok) throw new Error("Filtering failed");
        
        const data = await res.json();
        renderKPIs(data.kpis);
        renderCharts(data.charts);
        showToast("Dashboard updated with filters", "success");
    } catch (err) {
        showToast(err.message, "error");
    } finally {
        hideLoader();
    }
}

function clearAllFilters() {
    document.querySelectorAll("#filters-container select").forEach(s => s.value = "all");
    applyFilters();
}

async function sendChatMessage() {
    const input = document.getElementById("chat-input");
    const msg = input.value.trim();
    if (!msg) return;
    
    appendChatMessage(msg, "user");
    input.value = "";
    
    const typingId = "typing-" + Date.now();
    appendChatMessage('<i class="fas fa-circle-notch fa-spin text-brand-500"></i> Thinking...', "system", typingId);
    
    try {
        const res = await fetch("/api/ask", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ session_id: SESSION_ID, question: msg })
        });
        document.getElementById(typingId)?.remove();
        
        if (!res.ok) {
            const errBody = await res.json();
            throw new Error(errBody.detail || "AI request failed");
        }
        const data = await res.json();
        appendChatMessage(data.answer, "system");
        
    } catch (err) {
        document.getElementById(typingId)?.remove();
        appendChatMessage("Sorry, an error occurred: " + err.message, "error");
    }
}

function appendChatMessage(text, sender, id=null) {
    const history = document.getElementById("chat-history");
    const div = document.createElement("div");
    div.className = "flex gap-4 max-w-[80%] animate-fade-in";
    if (sender === "user") div.className += " ml-auto flex-row-reverse";
    if (id) div.id = id;
    
    const iconStr = sender === "user" ? '<i class="fas fa-user text-sm"></i>' : '<i class="fas fa-robot text-sm"></i>';
    const bgStr = sender === "user" ? 'bg-brand-600 text-white border-brand-600 rounded-tr-none' : 'bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 rounded-tl-none';
    const iconBox = sender === "user" ? 'bg-brand-500' : 'bg-brand-100 dark:bg-brand-900/50 text-brand-600 dark:text-brand-400';
    
    let content = text;
    // Basic markdown bold support
    content = content.replace(/\*\*(.*?)\*\*/g, '<b>$1</b>');
    content = content.replace(/\*(.*?)\*/g, '<i>$1</i>');
    
    div.innerHTML = `
        <div class="w-8 h-8 rounded-full ${iconBox} flex-shrink-0 flex items-center justify-center text-white">
            ${iconStr}
        </div>
        <div class="${bgStr} border px-4 py-3 text-sm shadow-sm rounded-2xl">
            ${content}
        </div>
    `;
    history.appendChild(div);
    history.scrollTop = history.scrollHeight;
}

document.getElementById("chat-input")?.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendChatMessage();
});

// Capture charts and download PDF
async function downloadReport() {
    showLoader();
    try {
        const chartImages = {};
        
        // Wait for animations to finish or capture immediately
        Object.keys(chartInstances).forEach((key, i) => {
            const canvas = document.getElementById(key);
            if (canvas) {
                // Generate base64 png
                chartImages[key] = canvas.toDataURL('image/png', 1.0);
            }
        });
        
        const res = await fetch("/api/report", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ session_id: SESSION_ID, chart_images: chartImages })
        });
        
        if (!res.ok) throw new Error("Failed to generate report");
        
        // Handle file download from response
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        const disp = res.headers.get('content-disposition');
        let filename = 'report.pdf';
        if (disp && disp.indexOf('filename=') !== -1) {
            filename = disp.split('filename=')[1].replace(/['"]/g, '');
        }
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        a.remove();
        
        showToast("Report downloaded successfully", "success");
    } catch (err) {
        showToast(err.message, "error");
    } finally {
        hideLoader();
    }
}

// Download Filtered Data
async function downloadData(format) {
    showLoader();
    try {
        const payload = {};
        document.querySelectorAll("#filters-container select").forEach(s => {
            payload[s.getAttribute("data-col")] = s.value;
        });
        
        const res = await fetch("/api/export", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ session_id: SESSION_ID, format: format, filters: payload })
        });
        
        if (!res.ok) throw new Error(`Failed to export ${format}`);
        
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        const disp = res.headers.get('content-disposition');
        let filename = `data.${format}`;
        if (disp && disp.indexOf('filename=') !== -1) {
            filename = disp.split('filename=')[1].replace(/['"]/g, '');
        }
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        a.remove();
        
        showToast("Export successful", "success");
    } catch (err) {
        showToast(err.message, "error");
    } finally {
        hideLoader();
    }
}

function showToast(message, type="info") {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    
    let bg = type === 'error' ? 'bg-red-500' : (type === 'success' ? 'bg-emerald-500' : 'bg-slate-800');
    let icon = type === 'error' ? 'fa-exclamation-circle' : (type === 'success' ? 'fa-check-circle' : 'fa-info-circle');
    
    toast.className = `flex items-center gap-3 ${bg} text-white px-4 py-3 rounded-lg shadow-lg text-sm font-medium animate-fade-in transition-opacity duration-300`;
    toast.innerHTML = `<i class="fas ${icon}"></i> <span>${message}</span>`;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}
