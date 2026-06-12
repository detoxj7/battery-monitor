#!/usr/bin/env python3
"""
Battery Monitor - an offline desktop app to view your laptop's battery stats.
Requirements: pip install psutil pywebview pystray wmi Pillow plyer
"""

import threading
import psutil
import webview
import pystray
from PIL import Image, ImageDraw, ImageFont
import wmi
import sys
import os
import json
import time
from plyer import notification
from datetime import datetime
import pythoncom
import ctypes

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)

APP_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), "Battery Monitor")
os.makedirs(APP_DIR, exist_ok=True)

SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")
HISTORY_FILE = os.path.join(APP_DIR, "history.json")
DEFAULT_SETTINGS = {
    "low_threshold": 20,
    "high_threshold": 80
}

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                return json.load(f)
        except: pass
    return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(settings, f)
    except Exception as e:
        print("Error saving settings:", e)

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except: pass
    return []

def save_history(history):
    try:
        with open(HISTORY_FILE, "w") as f:
            json.dump(history[-30:], f)
    except Exception as e:
        print("Error saving history:", e)

class BatteryApi:
    def __init__(self):
        self.static_wmi_data = self._fetch_wmi_static()
        self.settings = load_settings()
        self.dynamic_wmi_data = {"charge_rate": 0, "discharge_rate": 0}
        self.is_maximized = False

    def _decode_chemistry(self, chem_int):
        try:
            val = int(chem_int)
            # Basic WMI mappings
            if val == 1: return "Other"
            if val == 2: return "Unknown"
            if val == 3: return "Lead Acid"
            if val == 4: return "Nickel Cadmium"
            if val == 5: return "Nickel Metal Hydride"
            if val == 6: return "Lithium-ion"
            if val == 7: return "Zinc air"
            if val == 8: return "Lithium Polymer"
            # Decode ASCII integer (e.g. 5269836 -> LiP, 1279868750 -> LION)
            chars = []
            while val > 0:
                chars.append(chr(val & 0xFF))
                val >>= 8
            decoded = "".join(chars).strip('\x00')
            if decoded == "LiP": return "Lithium Polymer"
            if decoded in ("LION", "NOIL"): return "Lithium-ion"
            return decoded
        except:
            return "Unknown"

    def _fetch_wmi_static(self):
        data = {
            "manufacturer": None,
            "design_capacity": None,
            "full_capacity": None,
            "cycle_count": None,
            "chemistry": None
        }
        try:
            pythoncom.CoInitialize()
            w2 = wmi.WMI(namespace="root\\wmi")
            
            try:
                for b in w2.BatteryStaticData():
                    data["manufacturer"] = getattr(b, "ManufactureName", None)
                    data["design_capacity"] = getattr(b, "DesignedCapacity", None)
                    chem = getattr(b, "Chemistry", None)
                    if chem:
                        data["chemistry"] = self._decode_chemistry(chem)
                    break
            except: pass
            
            try:
                for b in w2.BatteryFullChargedCapacity():
                    data["full_capacity"] = getattr(b, "FullChargedCapacity", None)
                    break
            except: pass
            
            try:
                for b in w2.BatteryCycleCount():
                    data["cycle_count"] = getattr(b, "CycleCount", None)
                    break
            except: pass
        except Exception as e:
            print("WMI Static Error:", e)
        return data

    def get_battery_stats(self):
        batt = psutil.sensors_battery()
        
        time_left_str = "Calculating..."
        if batt:
            if batt.secsleft in (psutil.POWER_TIME_UNLIMITED, None):
                time_left_str = "Unlimited (plugged in)"
            elif batt.secsleft not in (psutil.POWER_TIME_UNKNOWN, -1, -2):
                h, rem = divmod(int(batt.secsleft), 3600)
                m = rem // 60
                time_left_str = f"{h}h {m}m" if h > 0 else f"{m}m"
                if len(str(m)) == 1:
                    time_left_str = f"{h:02d}:{m:02d}"

        return {
            "percent": round(batt.percent) if batt else 0,
            "plugged": batt.power_plugged if batt else False,
            "time_left": time_left_str,
            "manufacturer": self.static_wmi_data.get("manufacturer"),
            "design_capacity": self.static_wmi_data.get("design_capacity"),
            "full_capacity": self.static_wmi_data.get("full_capacity"),
            "cycle_count": self.static_wmi_data.get("cycle_count"),
            "chemistry": self.static_wmi_data.get("chemistry"),
            "charge_rate": self.dynamic_wmi_data.get("charge_rate", 0),
            "discharge_rate": self.dynamic_wmi_data.get("discharge_rate", 0)
        }
        
    def get_settings(self):
        return self.settings
        
    def save_settings(self, low, high):
        self.settings["low_threshold"] = int(low)
        self.settings["high_threshold"] = int(high)
        save_settings(self.settings)

    def get_history(self):
        return load_history()

    def maximize_window(self):
        if window: 
            window.maximize()
            self.is_maximized = True
        
    def minimize_to_tray(self):
        if window: window.hide()

    def toggle_maximize(self):
        if window:
            if self.is_maximized:
                window.restore()
                self.is_maximized = False
            else:
                window.maximize()
                self.is_maximized = True

    def quit_app(self):
        if window: window.destroy()
        os._exit(0)


# Global reference
window = None
tray_icon_obj = None

def generate_dynamic_icon(pct, is_plugged):
    try:
        base = Image.open(resource_path("icon.png")).convert("RGBA")
    except Exception:
        base = Image.new('RGBA', (64, 64), color=(0,0,0,0))
    
    w, h = base.size
    overlay = Image.new('RGBA', base.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    badge_size = w // 2
    badge_x = w - badge_size
    badge_y = h - badge_size
    
    # Draw dark circular background for badge
    draw.ellipse((badge_x, badge_y, w, h), fill=(30, 41, 59, 230), outline=(16, 185, 129, 255))
    
    if is_plugged:
        # Draw lightning bolt polygon
        cx = badge_x + badge_size/2
        cy = badge_y + badge_size/2
        sz = badge_size * 0.6
        points = [
            (cx + sz*0.1, cy - sz*0.5), # top
            (cx - sz*0.3, cy + sz*0.1), # mid left
            (cx + sz*0.1, cy + sz*0.1), # mid inner
            (cx - sz*0.1, cy + sz*0.5), # bot
            (cx + sz*0.3, cy - sz*0.1), # mid right
            (cx - sz*0.1, cy - sz*0.1), # mid inner top
        ]
        draw.polygon(points, fill=(250, 204, 21, 255))
    else:
        # Draw percentage text
        try:
            font = ImageFont.truetype("arialbd.ttf", int(badge_size * 0.5))
        except:
            font = ImageFont.load_default()
        
        text = str(pct)
        fill = (16, 185, 129, 255) if pct > 20 else (244, 63, 94, 255)
        
        try:
            bbox = draw.textbbox((0,0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
        except:
            tw, th = draw.textsize(text, font=font)
            
        tx = badge_x + (badge_size - tw) / 2
        ty = badge_y + (badge_size - th) / 2 - (badge_size * 0.1)
        draw.text((tx, ty), text, font=font, fill=fill)
        
    return Image.alpha_composite(base, overlay)

def on_closing():
    if window: window.hide()
    return False 

def show_window(icon, item):
    if window: window.show()

def quit_app_tray(icon, item):
    icon.stop()
    if window: window.destroy()
    os._exit(0)

def setup_tray():
    global tray_icon_obj
    try:
        image = Image.open(resource_path("icon.png"))
    except Exception:
        image = Image.new('RGB', (64, 64), color = 'black')

    menu = pystray.Menu(
        pystray.MenuItem('Show', show_window, default=True),
        pystray.MenuItem('Quit', quit_app_tray)
    )
    
    tray_icon_obj = pystray.Icon("BatteryMonitor", image, "Battery Monitor", menu)
    tray_icon_obj.run()

def notification_monitor(api):
    last_notified = None
    last_plug_state = None
    pythoncom.CoInitialize() # required for COM in thread

    while True:
        # Update dynamic WMI stats (charge rate)
        try:
            w2 = wmi.WMI(namespace="root\\wmi")
            for b in w2.BatteryStatus():
                api.dynamic_wmi_data["charge_rate"] = getattr(b, "ChargeRate", 0)
                api.dynamic_wmi_data["discharge_rate"] = getattr(b, "DischargeRate", 0)
                break
        except Exception as e:
            pass # ignore if not supported

        batt = psutil.sensors_battery()
        if batt:
            pct = round(batt.percent)
            plugged = batt.power_plugged
            low = api.settings.get("low_threshold", 20)
            high = api.settings.get("high_threshold", 80)

            # History Tracking
            if last_plug_state is not None and plugged != last_plug_state:
                event_name = "Plugged In" if plugged else "Unplugged"
                history = load_history()
                history.append({
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "event": event_name,
                    "battery": pct
                })
                save_history(history)
            
            last_plug_state = plugged

            # Notifications
            if pct >= high and plugged:
                if last_notified != "high":
                    notification.notify(
                        title="Battery Charged",
                        message=f"Battery has reached {pct}%. You can unplug now.",
                        app_name="Battery Monitor",
                        timeout=10
                    )
                    last_notified = "high"
            
            elif pct <= low and not plugged:
                if last_notified != "low":
                    notification.notify(
                        title="Battery Low",
                        message=f"Battery is down to {pct}%. Please plug in.",
                        app_name="Battery Monitor",
                        timeout=10
                    )
                    last_notified = "low"
            
            if (last_notified == "high" and not plugged) or \
               (last_notified == "low" and plugged) or \
               (last_notified == "low" and pct > low) or \
               (last_notified == "high" and pct < high):
                last_notified = None

            # Update System Tray Dynamic Icon
            if tray_icon_obj is not None:
                new_icon = generate_dynamic_icon(pct, plugged)
                tray_icon_obj.icon = new_icon

        time.sleep(2) # poll more frequently for charge rate updates

if __name__ == '__main__':
    # Fix Windows taskbar icon displaying generic Python logo
    if os.name == 'nt':
        myappid = 'janit.battery_monitor.desktop.1'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    api = BatteryApi()

    tray_thread = threading.Thread(target=setup_tray, daemon=True)
    tray_thread.start()
    
    monitor_thread = threading.Thread(target=notification_monitor, args=(api,), daemon=True)
    monitor_thread.start()

    html_path = resource_path(os.path.join("ui", "index.html"))
    window = webview.create_window(
        'Battery Monitor',
        url=html_path,
        js_api=api,
        width=420,
        height=540,
        resizable=True,
        frameless=True,       
        easy_drag=True
    )

    window.events.closing += on_closing
    webview.start()
