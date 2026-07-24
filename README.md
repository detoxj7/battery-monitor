<div align="center">
  <img src="icon.png" alt="Battery Monitor Logo" width="128" />
  <h1>Battery Monitor ⚡</h1>
  <p><strong>A beautiful, responsive, and lightweight Battery Diagnostician for Windows.</strong></p>
  <p>Made with ❤️ by <strong>DETOX</strong></p>
</div>

<hr/>

## 🌟 Features
* **Live Battery Status:** Real-time percentage, power status, and estimated time remaining — with color-coded indicators (green/amber/red) based on charge level.
* **Battery Health Statistics:** Track your battery's health percentage, wear level, capacity loss, design capacity, full charge capacity, cycle count, and chemistry type.
* **Charge/Discharge Rate:** See how fast your battery is charging or draining (displayed as % per hour using WMI data).
* **Smart Notifications:** Receive real-time alerts when your battery drops below a custom low threshold or reaches your preferred charge limit.
* **Charging History Log:** Automatically logs plug-in and unplug events (up to the last 30) to trace battery lifecycle patterns.
* **Glassmorphic UI:** Dark mode interface with frosted glass effects, built with Tailwind CSS and a sliding sidebar for navigation.
* **Responsive Layout:** The home view adapts to the window size — extra stats (capacity, speed) appear automatically when the window is wide enough.
* **Dynamic System Tray:** Shows a real-time charging icon (lightning bolt) or battery percentage badge directly on your taskbar tray icon.
* **Configurable Preferences:** Set your own low battery alert threshold and preferred charge limit from the Settings page.

## 🚀 Installation & Setup
You can run this application either from source or by using the pre-compiled executable installer.

### Method 1: Using the Installer (Recommended)
1. Download the repository (ensure `dist\Battery Monitor.exe` is present — it is the pre-built executable).
2. Right-click on `Install.ps1` and select **"Run with PowerShell"**.
3. The script will copy the executable to `%LOCALAPPDATA%\Programs\Battery Monitor` and place shortcuts on your Desktop and in the Start Menu.

### Method 2: Running from Source
If you prefer running the Python script directly:
```bash
# 1. Clone the repository
git clone https://github.com/your-username/battery-monitor.git
cd battery-monitor

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the app
python battery_monitor.py
```

## 🛠️ Technology Stack
* **Backend:** Python 3, PyWebView, psutil, WMI (Windows Management Instrumentation)
* **Frontend:** HTML5, JavaScript, Vanilla CSS, Tailwind CSS (via local CDN bundle)
* **Icons & System:** PyStray, Pillow, Plyer

## 📄 License
This project is open-source and freely available under the **MIT License**. See the `LICENSE` file for more details.

---
*Developed by DETOX © 2026*
