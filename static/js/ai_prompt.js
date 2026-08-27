function openAIModal() {
    document.getElementById("ai-modal").classList.remove("hidden");
}

function closeAIModal() {
    document.getElementById("ai-modal").classList.add("hidden");
}

function fillPrompt(text) {
    document.getElementById("ai-prompt-input").value = text;
}

async function generateAIDashboard() {
    const prompt = document.getElementById("ai-prompt-input").value;
    if (!prompt.trim()) return showToast("Please enter a description", "warning");
    
    document.getElementById("ai-loading").classList.remove("hidden");
    
    try {
        const res = await fetch("/api/ai-dashboard", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ session_id: SESSION_ID, prompt })
        });
        
        if (!res.ok) throw new Error("Failed to generate AI dashboard");
        const data = await res.json();
        
        document.getElementById("dashboard-title").textContent = data.dashboard_title || "AI Generated Dashboard";
        renderCharts(data.charts);
        if (data.kpis && data.kpis.length) renderKPIs(data.kpis);
        
        showToast("✅ AI Dashboard Generated!", "success");
        closeAIModal();
    } catch (err) {
        showToast(err.message, "error");
    } finally {
        document.getElementById("ai-loading").classList.add("hidden");
    }
}
