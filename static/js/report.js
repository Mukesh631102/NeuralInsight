async function downloadReport() {
    showToast("📄 Generating PDF report...", "info");
    try {
        const res = await fetch(`/api/report/${SESSION_ID}`);
        if (!res.ok) throw new Error("Report generation failed");
        
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `analytics_report_${Date.now()}.pdf`;
        a.click();
        URL.revokeObjectURL(url);
        
        showToast("✅ Report downloaded!", "success");
    } catch (err) {
        showToast(err.message, "error");
    }
}
