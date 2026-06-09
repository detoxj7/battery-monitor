# Battery Monitor ⚡

A beautifully designed, modern desktop application for Windows that monitors your laptop's battery health, charging history, and live charging speeds. Built with Python, PyWebView, and a stunning TailwindCSS glassmorphic interface.

## 🌟 Features

- **Responsive Glassmorphic UI**: A gorgeous, dark-themed frosted glass design that seamlessly adapts from a compact widget to a full-screen detailed dashboard.
- **Deep Battery Diagnostics**: Automatically calculates and displays detailed health metrics:
  - Battery Health (%)
  - Capacity Loss / Wear Level (%)
  - Live Charging / Discharging Speed (% per hour)
  - True Battery Chemistry decoding (e.g., Lithium Polymer)
  - Design & Full Charge Capacities
- **Charging History Tracker**: Quietly monitors your charger state in the background and keeps a rolling log of the last 30 plug-in/unplug events along with battery percentages.
- **Native OS Notifications**: Hooked into Windows native notifications. Configure custom low-battery and full-charge thresholds, and the app will ping you when it's time to plug or unplug.
- **System Tray Integration**: Unobtrusively minimizes to your system tray to keep your taskbar clean while running in the background.

## 🛠️ Technology Stack

- **Backend**: Python 3
- **Frontend Engine**: PyWebView (Chromium/Edge rendering engine)
- **UI/UX**: HTML5, Vanilla JavaScript, TailwindCSS (Offline CDN)
- **System Integrations**:
  - `psutil` (General Battery Status)
  - `wmi` (Deep Windows Management Instrumentation queries)
  - `plyer` (Native Windows Notifications)
  - `pystray` (System Tray management)

## 📦 Installation

1. Ensure you have Python 3 installed.
2. Clone this repository:
   ```bash
   git clone https://github.com/yourusername/battery-monitor.git
   cd battery-monitor
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python battery_monitor.py
   ```

## ⚙️ Configuration
Your notification preferences and charging history are securely stored in local JSON files (`settings.json` and `history.json`) generated automatically in the application directory.

## 📝 License
MIT License
