document.addEventListener("DOMContentLoaded", () => {
    const dropZone = document.getElementById("drop-zone");
    const fileInput = document.getElementById("file-input");

    if (!dropZone || !fileInput) return;

    dropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropZone.classList.add("border-brand-500", "bg-brand-50", "dark:bg-brand-900/10");
    });

    dropZone.addEventListener("dragleave", () => {
        dropZone.classList.remove("border-brand-500", "bg-brand-50", "dark:bg-brand-900/10");
    });

    dropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropZone.classList.remove("border-brand-500", "bg-brand-50", "dark:bg-brand-900/10");
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    dropZone.addEventListener("click", () => {
        fileInput.click();
    });

    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });
});

async function handleFile(file) {
    if (!file) return;

    document.getElementById("drop-zone").classList.add("hidden");
    const progressContainer = document.getElementById("upload-progress");
    progressContainer.classList.remove("hidden");
    
    document.getElementById("upload-filename").textContent = file.name;
    const progressFill = document.getElementById("progress-bar-fill");
    const progressPct = document.getElementById("upload-pct");
    
    const setProgress = (pct, stepId) => {
        progressFill.style.width = pct + "%";
        progressPct.textContent = pct + "%";
        if(stepId) {
            const stepEl = document.getElementById(stepId);
            stepEl.classList.remove("text-slate-400");
            stepEl.classList.add("text-brand-600", "dark:text-brand-400", "font-bold");
            stepEl.innerHTML = '<i class="fas fa-check-circle"></i> ' + stepEl.textContent;
        }
    }

    setProgress(15, "step-1");

    const formData = new FormData();
    formData.append("file", file);

    try {
        // We use fetch to upload the file, backend handles the whole pipeline synchronously for now
        // A better approach for 100k rows would be websockets, but for this refactor we rely on Fast API's raw speed
        setProgress(40, "step-2");
        
        const res = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });

        if (!res.ok) {
            let errMsg = "Upload failed";
            try {
                const error = await res.json();
                errMsg = error.detail || errMsg;
            } catch(e){}
            throw new Error(errMsg);
        }

        setProgress(75, "step-3");
        
        const data = await res.json();
        
        setProgress(100, "step-4");
        
        setTimeout(() => {
            window.location = `/dashboard/${data.session_id}`;
        }, 800);

    } catch (err) {
        showToast(err.message, "error");
        progressFill.style.background = "#ef4444"; // red
        progressPct.textContent = "Error";
        setTimeout(() => {
            document.getElementById("drop-zone").classList.remove("hidden");
            progressContainer.classList.add("hidden");
        }, 3000);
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
