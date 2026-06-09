let currentView = 'home';
let menuOpen = false;

// --- Navigation ---
function toggleMenu() {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebar-overlay");
    menuOpen = !menuOpen;
    if (menuOpen) {
        sidebar.classList.remove("sidebar-closed");
        sidebar.classList.add("sidebar-open");
        overlay.classList.remove("hidden");
        overlay.classList.add("opacity-100");
    } else {
        sidebar.classList.remove("sidebar-open");
        sidebar.classList.add("sidebar-closed");
        overlay.classList.remove("opacity-100");
        overlay.classList.add("hidden");
    }
}

function switchView(viewName, maximize = false) {
    if (menuOpen) toggleMenu();
    if (viewName === currentView) return;

    // Maximize window if requested
    if (maximize && window.pywebview && window.pywebview.api) {
        window.pywebview.api.maximize_window();
    }

    // Hide old
    const oldEl = document.getElementById(`view-${currentView}`);
    oldEl.classList.remove("opacity-100");
    oldEl.classList.add("opacity-0", "pointer-events-none");

    // Show new
    const newEl = document.getElementById(`view-${viewName}`);
    newEl.classList.remove("opacity-0", "pointer-events-none");
    newEl.classList.add("opacity-100");

    currentView = viewName;
    
    // Update Header
    const titleDict = {
        'home': '⚡ HOME',
        'statistics': '📊 STATISTICS',
        'history': '🕒 HISTORY',
        'settings': '⚙️ SETTINGS'
    };
    document.getElementById("header-title").innerText = titleDict[viewName];

    // Show/hide quick home button
    const btnHomeQuick = document.getElementById("btn-home-quick");
    if (viewName === 'home') {
        btnHomeQuick.classList.add("hidden");
    } else {
        btnHomeQuick.classList.remove("hidden");
    }

    // Trigger specific view logic
    if (viewName === 'history') {
        fetchHistory();
    }
    
    // Force layout update on home
    if (viewName === 'home') {
        handleResize();
    }
}

// --- Responsive Home Layout ---
function handleResize() {
    if (currentView !== 'home') return;
    const extraStats = document.getElementById("extra-stats");
    const timeRow = document.getElementById("time-row");
    
    // If window is wide enough, show the extra stats
    if (window.innerWidth > 600) {
        extraStats.classList.remove("hidden");
        extraStats.classList.add("flex");
        timeRow.classList.add("border-b", "border-slate-700/50", "pb-3");
        timeRow.classList.remove("pb-1");
    } else {
        extraStats.classList.add("hidden");
        extraStats.classList.remove("flex");
        timeRow.classList.remove("border-b", "border-slate-700/50", "pb-3");
        timeRow.classList.add("pb-1");
    }
}
window.addEventListener('resize', handleResize);

// --- History Logic ---
async function fetchHistory() {
    const listEl = document.getElementById("history-list");
    listEl.innerHTML = '<div class="p-4 text-center text-slate-500 text-sm">Loading history...</div>';
    try {
        if (window.pywebview && window.pywebview.api) {
            const history = await window.pywebview.api.get_history();
            listEl.innerHTML = ''; 

            if (!history || history.length === 0) {
                listEl.innerHTML = '<div class="p-4 text-center text-slate-500 text-sm">No charging history yet.</div>';
                return;
            }

            [...history].reverse().forEach(ev => {
                const row = document.createElement("div");
                row.className = "grid grid-cols-3 gap-2 p-3 bg-slate-800/50 hover:bg-slate-700/50 rounded-lg transition-colors items-center text-sm";
                
                const timeStr = ev.time.split(" ")[1] || ev.time;
                const eventColor = ev.event === "Plugged In" ? "text-emerald-400" : "text-amber-400";
                const eventIcon = ev.event === "Plugged In" ? "🔌" : "🔋";

                row.innerHTML = `
                    <div class="text-slate-400 text-xs">${ev.time}</div>
                    <div class="${eventColor} font-semibold flex items-center gap-1">${eventIcon} ${ev.event}</div>
                    <div class="text-right text-slate-200 font-mono">${ev.battery}%</div>
                `;
                listEl.appendChild(row);
            });
        }
    } catch (e) {
        console.error("Error fetching history:", e);
        listEl.innerHTML = '<div class="p-4 text-center text-rose-400 text-sm">Failed to load history.</div>';
    }
}


// --- Settings Logic ---
async function fetchSettings() {
    try {
        if (window.pywebview && window.pywebview.api) {
            const settings = await window.pywebview.api.get_settings();
            document.getElementById("setting_low").value = settings.low_threshold || 20;
            document.getElementById("setting_high").value = settings.high_threshold || 80;
        }
    } catch (e) {
        console.error("Error fetching settings:", e);
    }
}

async function saveSettings() {
    const low = document.getElementById("setting_low").value;
    const high = document.getElementById("setting_high").value;
    const spinner = document.getElementById("save-spinner");
    const success = document.getElementById("save-success");

    spinner.classList.remove("hidden");
    success.classList.remove("opacity-100");
    success.classList.add("opacity-0");

    try {
        if (window.pywebview && window.pywebview.api) {
            await window.pywebview.api.save_settings(low, high);
            setTimeout(() => {
                spinner.classList.add("hidden");
                success.classList.remove("opacity-0");
                success.classList.add("opacity-100");
                setTimeout(() => {
                    success.classList.remove("opacity-100");
                    success.classList.add("opacity-0");
                }, 3000);
            }, 500);
        }
    } catch (e) {
        console.error("Error saving settings:", e);
        spinner.classList.add("hidden");
    }
}

// --- Battery Polling Logic ---
async function fetchBatteryStats() {
    try {
        if (window.pywebview && window.pywebview.api) {
            const data = await window.pywebview.api.get_battery_stats();
            updateUI(data);
        }
    } catch (e) {
        console.error("Error fetching battery stats:", e);
    }
}

function updateUI(data) {
    
    // Derived values
    const dCap = parseFloat(data.design_capacity) || 0;
    const fCap = parseFloat(data.full_capacity) || 0;
    
    let health = 0;
    let wear = 0;
    if (dCap > 0 && fCap > 0) {
        health = (fCap / dCap) * 100;
        wear = 100 - health;
    }
    
    let speedStr = "0% per hour";
    if (data.charge_rate && data.charge_rate > 0 && fCap > 0 && data.plugged) {
        const speed = (data.charge_rate / fCap) * 100;
        speedStr = `${speed.toFixed(1)}% per hour`;
    } else if (data.discharge_rate && data.discharge_rate > 0 && fCap > 0 && !data.plugged) {
        const speed = (data.discharge_rate / fCap) * 100;
        speedStr = `-${speed.toFixed(1)}% per hour`;
    } else if (data.plugged) {
        speedStr = "Trickle / Full";
    }

    // ---- HOME VIEW ----
    const elPercent = document.getElementById("percent");
    const elPlugged = document.getElementById("plugged");
    const elTimeLeft = document.getElementById("time_left");
    const glow = document.getElementById("glow");
    const chargingIcon = document.getElementById("charging-icon");
    const timeLabel = document.getElementById("time-label");

    elPercent.innerText = `${data.percent}%`;
    if (data.percent <= 20 && !data.plugged) {
        elPercent.className = "text-7xl font-black tracking-tighter text-rose-500 z-10";
        glow.className = "absolute inset-0 rounded-full blur-xl bg-rose-500/20 transition-all duration-1000";
    } else if (data.percent <= 50 && !data.plugged) {
        elPercent.className = "text-7xl font-black tracking-tighter text-amber-400 z-10";
        glow.className = "absolute inset-0 rounded-full blur-xl bg-amber-400/20 transition-all duration-1000";
    } else {
        elPercent.className = "text-7xl font-black tracking-tighter text-emerald-400 z-10";
        glow.className = "absolute inset-0 rounded-full blur-xl bg-emerald-500/20 transition-all duration-1000";
    }

    if (data.plugged) {
        chargingIcon.classList.remove("hidden");
        if(!glow.classList.contains("animate-pulse")) glow.classList.add("animate-pulse");
        elPlugged.innerText = "Charging";
        timeLabel.innerText = "Time to Charge";
    } else {
        chargingIcon.classList.add("hidden");
        glow.classList.remove("animate-pulse");
        elPlugged.innerText = "On Battery";
        timeLabel.innerText = "Time on Battery";
    }
    elTimeLeft.innerText = data.time_left;

    // Extended Stats (Home View)
    document.getElementById("home-design").innerText = `${data.design_capacity || '--'} mWh`;
    document.getElementById("home-full").innerText = `${data.full_capacity || '--'} mWh`;
    document.getElementById("home-speed").innerText = speedStr;

    // ---- STATISTICS VIEW ----
    document.getElementById("stat-health").innerText = health > 0 ? `${health.toFixed(1)}%` : "--";
    document.getElementById("stat-design").innerText = data.design_capacity || "--";
    document.getElementById("stat-full").innerText = data.full_capacity || "--";
    document.getElementById("stat-loss").innerText = wear > 0 ? `${wear.toFixed(1)}%` : "--";
    document.getElementById("stat-wear").innerText = wear > 0 ? `${wear.toFixed(1)}%` : "--";
    document.getElementById("stat-cycles").innerText = data.cycle_count !== null ? data.cycle_count : "--";
    document.getElementById("stat-chemistry").innerText = data.chemistry || "Unknown";
}

window.addEventListener("pywebviewready", function() {
    fetchSettings();
    fetchBatteryStats();
    handleResize(); // trigger initial layout setup
    setInterval(fetchBatteryStats, 1000);
});
