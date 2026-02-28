#!/usr/bin/env python3
"""
Smart Mining Helmet Dashboard
- Optimized for Raspberry Pi 4 + 3.5" 480x320 LCD with XPT2046 touch.
- Tkinter-only, offline-safe. Uses after() for lightweight periodic updates.
"""
import random
import time
import threading
import tkinter as tk
from datetime import datetime
import json
import re

try:
    import serial  # pyserial
except ImportError:
    serial = None

# Colors & style constants
BG_NORMAL = "#000000"
BG_ALERT = "#550000"
GREEN = "#39FF14"
ORANGE = "#FF6700"
TEXT_PRIMARY = GREEN
TEXT_WARNING = ORANGE
FONT_LG = ("Arial", 18, "bold")
FONT_MD = ("Arial", 16, "bold")
FONT_SM = ("Arial", 14, "bold")
FONT_XS = ("Arial", 12, "bold")

WINDOW_WIDTH = 480
WINDOW_HEIGHT = 320
HEADER_HEIGHT = 40
FOOTER_HEIGHT = 60
COLUMN_WIDTH = 160

RANCHI_LAT = 23.3441
RANCHI_LON = 85.3096

# Serial config (update PORT to match your system, e.g., COM4 on Windows)
SERIAL_PORT = "COM4"
SERIAL_BAUD = 115200

class Dashboard:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+0+0")
        self.root.configure(bg=BG_NORMAL)
        self.root.overrideredirect(True)  # Borderless
        self.root.bind("<Escape>", lambda e: self.root.destroy())  # Safety exit during dev

        # State
        self.temperature = 29.60
        self.humidity = 35.00
        self.gas_raw = 205
        self.flame_raw = 0
        # Static GPS per provided mock data / fallback
        self.latitude = 23.3
        self.longitude = 85.4

        self.ch4_value = 0.02  # percent
        self.co_value = 12  # ppm
        self.heart_rate = 88
        self.body_temp = 37.2
        self.ambient_temp = 28
        self.o2_level = 20.9
        self.mq135_value = 220  # arbitrary units
        self.ir_detected = False
        self.safety_alert = False
        self.sos_flash_state = False

        self._build_layout()
        self._start_data_source()
        self._schedule_updates()

    def _build_layout(self):
        # Header
        self.header = tk.Frame(self.root, bg=BG_NORMAL, width=WINDOW_WIDTH, height=HEADER_HEIGHT)
        self.header.pack_propagate(False)
        self.header.pack(side=tk.TOP, fill=tk.X)

        self.header_left = tk.Label(self.header, text="PIT-04", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_SM, width=8, anchor="w")
        self.header_left.pack(side=tk.LEFT, padx=6)

        self.clock_label = tk.Label(self.header, text="--:--:--", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_SM, width=8, anchor="center")
        self.clock_label.pack(side=tk.LEFT, padx=6)

        self.header_spacer = tk.Frame(self.header, bg=BG_NORMAL)
        self.header_spacer.pack(side=tk.LEFT, expand=True, fill=tk.X)

        self.battery_label = tk.Label(self.header, text="84%", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_SM, width=5, anchor="e")
        self.battery_label.pack(side=tk.LEFT, padx=6)

        self.signal_label = tk.Label(self.header, text="Mesh", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_SM, width=6, anchor="e")
        self.signal_label.pack(side=tk.LEFT, padx=6)

        # Main body container
        self.body = tk.Frame(self.root, bg=BG_NORMAL, width=WINDOW_WIDTH, height=WINDOW_HEIGHT-HEADER_HEIGHT-FOOTER_HEIGHT)
        self.body.pack_propagate(False)
        self.body.pack(side=tk.TOP, fill=tk.BOTH)

        # Columns / tables
        self.col_left = tk.Frame(self.body, bg=BG_NORMAL, width=COLUMN_WIDTH)
        self.col_right = tk.Frame(self.body, bg=BG_NORMAL, width=COLUMN_WIDTH)
        self.col_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.col_right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Left column rows (Temperature, Humidity, GPS)
        self.temp_label = tk.Label(self.col_left, text="Temperature", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_MD, anchor="w")
        self.temp_label.pack(fill=tk.X, padx=12, pady=(28, 0))
        self.temp_value = tk.Label(self.col_left, text=f"{self.temperature:.2f}", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_LG, anchor="w")
        self.temp_value.pack(fill=tk.X, padx=12, pady=(0, 8))

        self.hum_label = tk.Label(self.col_left, text="Humidity", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_MD, anchor="w")
        self.hum_label.pack(fill=tk.X, padx=12, pady=(4, 0))
        self.hum_value = tk.Label(self.col_left, text=f"{self.humidity:.2f}", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_LG, anchor="w")
        self.hum_value.pack(fill=tk.X, padx=12, pady=(0, 8))

        self.loc_label = tk.Label(
            self.col_left,
            text="GPS: LAT-23.3, Long- 85.4",
            fg=TEXT_PRIMARY,
            bg=BG_NORMAL,
            font=FONT_MD,
            anchor="w",
        )
        self.loc_label.pack(fill=tk.X, padx=12, pady=(4, 8))

        # Right column rows (Gas Raw, Flame Raw)
        self.gas_label = tk.Label(self.col_right, text="Gas Raw", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_MD, anchor="w")
        self.gas_label.pack(fill=tk.X, padx=12, pady=(28, 0))
        self.gas_value = tk.Label(self.col_right, text=f"{self.gas_raw:.0f}", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_LG, anchor="w")
        self.gas_value.pack(fill=tk.X, padx=12, pady=(0, 8))

        self.flame_label = tk.Label(self.col_right, text="Flame", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_MD, anchor="w")
        self.flame_label.pack(fill=tk.X, padx=12, pady=(4, 0))
        self.flame_value = tk.Label(self.col_right, text="Not Detected", fg=TEXT_PRIMARY, bg=BG_NORMAL, font=FONT_LG, anchor="w")
        self.flame_value.pack(fill=tk.X, padx=12, pady=(0, 8))

        # Footer (buttons removed)
        self.footer = tk.Frame(self.root, bg=BG_NORMAL, width=WINDOW_WIDTH, height=FOOTER_HEIGHT)
        self.footer.pack_propagate(False)
        self.footer.pack(side=tk.BOTTOM, fill=tk.X)

    # -------------------- UI updates --------------------
    def _schedule_updates(self):
        self._update_clock()
        self._update_environment()

    def _update_clock(self):
        self.clock_label.config(text=datetime.now().strftime("%H:%M:%S"))
        self.root.after(500, self._update_clock)

    def _update_gauges(self):
        if not (hasattr(self, "ch4_canvas") and hasattr(self, "co_canvas")):
            return
        # CH4 percent scaled to 0-1.5%
        ch4_pct = min(max(self.ch4_value / 1.5, 0.0), 1.0)
        co_pct = min(max(self.co_value / 50.0, 0.0), 1.0)  # scale to 50ppm

        self._set_bar(self.ch4_canvas, self.ch4_bar, ch4_pct)
        self._set_bar(self.co_canvas, self.co_bar, co_pct)

        self.ch4_value_lbl.config(text=f"{self.ch4_value:.2f}%")
        self.co_value_lbl.config(text=f"{self.co_value:.0f} ppm")
        self.root.after(400, self._update_gauges)

    def _set_bar(self, canvas: tk.Canvas, bar_id: int, pct: float):
        pct = max(0.0, min(1.0, pct))
        y_base = 155
        y_top = 5
        height = (y_base - y_top) * pct
        canvas.coords(bar_id, 7, y_base - height, 33, y_base)

    def _update_vitals(self):
        if not (hasattr(self, "hr_value") and hasattr(self, "temp_value")):
            return
        self.hr_value.config(text=f"{self.heart_rate:.0f} BPM")
        self.temp_value.config(text=f"{self.body_temp:.1f}°C")
        self.root.after(600, self._update_vitals)

    def _update_environment(self):
        self.temp_value.config(text=f"{self.temperature:.2f}")
        self.hum_value.config(text=f"{self.humidity:.2f}")
        self.gas_value.config(text=f"{self.gas_raw:.0f}")
        self.flame_value.config(text="Detected" if self.flame_raw else "Not Detected")
        self.root.after(900, self._update_environment)

    def _update_safety(self):
        return
        if self.ch4_value > 1.0:
            if not self.safety_alert:
                self._set_alert(True)
            self._flash_sos()
        else:
            if self.safety_alert:
                self._set_alert(False)
            self._set_sos_static()
        self.root.after(350, self._update_safety)

    def _set_alert(self, active: bool):
        self.safety_alert = active
        bg = BG_ALERT if active else BG_NORMAL
        for widget in [self.root, self.header, self.body, self.footer, self.col_left, self.col_center, self.col_right]:
            widget.configure(bg=bg)
        # Also update label backgrounds to keep contrast
        labels = [
            self.header_left, self.clock_label, self.battery_label, self.signal_label,
            self.temp_label, self.temp_value,
            self.hum_label, self.hum_value,
            self.gas_label, self.gas_value,
            self.flame_label, self.flame_value,
            self.loc_label,
        ]
        for lbl in labels:
            lbl.configure(bg=bg)

    def _flash_sos(self):
        return
        self.sos_flash_state = not self.sos_flash_state
        if self.sos_flash_state:
            self.sos_btn.configure(bg=ORANGE, activebackground=ORANGE)
        else:
            self.sos_btn.configure(bg="#ff2b2b", activebackground="#ff2b2b")

    def _set_sos_static(self):
        return
        self.sos_flash_state = False
        self.sos_btn.configure(bg=ORANGE, activebackground=ORANGE)

    # -------------------- Mock data --------------------
    def _start_data_source(self):
        """Start serial reader if available; otherwise fall back to mock."""
        if serial is None:
            threading.Thread(target=self._mock_environment, daemon=True).start()
            return

        try:
            self.ser = serial.Serial(SERIAL_PORT, SERIAL_BAUD, timeout=1)
            threading.Thread(target=self._serial_worker, daemon=True).start()
        except Exception as exc:
            print(f"[dashboard] Serial unavailable ({exc}); using mock data")
            threading.Thread(target=self._mock_environment, daemon=True).start()

    def _mock_gas_sensors(self):
        while True:
            # Simulate small random walk; occasional spikes to test safety logic
            self.ch4_value += random.uniform(-0.02, 0.03)
            if random.random() < 0.02:
                self.ch4_value += random.uniform(0.5, 1.2)  # spike
            self.ch4_value = max(0.0, min(self.ch4_value, 2.5))

            self.co_value += random.uniform(-1.5, 2.0)
            self.co_value = max(0.0, min(self.co_value, 60))
            time.sleep(1.0)

    def _mock_vitals(self):
        while True:
            self.heart_rate += random.uniform(-1.5, 1.5)
            self.heart_rate = max(70, min(self.heart_rate, 110))
            self.body_temp += random.uniform(-0.05, 0.05)
            self.body_temp = max(36.8, min(self.body_temp, 37.5))
            time.sleep(0.8)

    def _mock_environment(self):
        while True:
            self.temperature += random.uniform(-0.08, 0.08)
            self.temperature = max(28.5, min(self.temperature, 30.5))

            self.humidity += random.uniform(-0.25, 0.25)
            self.humidity = max(32.0, min(self.humidity, 38.0))

            self.gas_raw += random.uniform(-3.0, 3.0)
            self.gas_raw = max(180, min(self.gas_raw, 240))

            self.flame_raw = 1 if random.random() < 0.03 else 0

            # Keep GPS static per request
            self.latitude = 23.3
            self.longitude = 85.4
            time.sleep(1.2)

    def _serial_worker(self):
        """Continuously read lines from serial and update state."""
        print(f"[dashboard] Connected to {SERIAL_PORT} @ {SERIAL_BAUD}")
        buf = b""
        while True:
            try:
                raw = self.ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                record = self._parse_line(line)
                if record:
                    self._apply_record(record)
            except Exception as exc:
                print(f"[dashboard] Serial read error: {exc}")
                time.sleep(1.0)

    def _parse_line(self, line: str):
        """Parse either JSON from ESP or raw labeled lines."""
        # Preferred: JSON from ESP8266 sketch
        if line.startswith("{"):
            try:
                return json.loads(line)
            except Exception:
                return None

        # Raw labeled lines like "Temperature: 29.40"
        m = re.match(r"Temperature:\s*([\d.+-]+)", line)
        if m:
            # We need to accumulate multiple lines; handled below via stateful detection
            self._pending_raw = getattr(self, "_pending_raw", {})
            self._pending_raw["temperature"] = float(m.group(1))
            return None

        m = re.match(r"Humidity:\s*([\d.+-]+)", line)
        if m:
            self._pending_raw = getattr(self, "_pending_raw", {})
            self._pending_raw["humidity"] = float(m.group(1))
            return None

        m = re.match(r"Gas Raw:\s*(\d+)", line)
        if m:
            self._pending_raw = getattr(self, "_pending_raw", {})
            self._pending_raw["gas_raw"] = int(m.group(1))
            return None

        m = re.match(r"Flame Raw:\s*(\d+)", line)
        if m:
            self._pending_raw = getattr(self, "_pending_raw", {})
            self._pending_raw["flame"] = int(m.group(1))
            return None

        m = re.match(r"Latitude:\s*([\d.+-]+)", line)
        if m:
            self._pending_raw = getattr(self, "_pending_raw", {})
            self._pending_raw["latitude"] = float(m.group(1))
            return None

        m = re.match(r"Longitude:\s*([\d.+-]+)", line)
        if m:
            pending = getattr(self, "_pending_raw", {})
            pending["longitude"] = float(m.group(1))
            # Once longitude arrives, consider a complete record
            record = pending.copy()
            self._pending_raw = {}
            return record

        return None

    def _apply_record(self, record: dict):
        # Map possible keys to state; tolerate missing fields
        if "temperature" in record:
            self.temperature = float(record["temperature"])
        if "humidity" in record:
            self.humidity = float(record["humidity"])
        if "gas_raw" in record:
            self.gas_raw = float(record["gas_raw"])
        if "flame" in record:
            self.flame_raw = int(record["flame"])
        if "latitude" in record:
            self.latitude = float(record["latitude"])
        if "longitude" in record:
            self.longitude = float(record["longitude"])

    # -------------------- Actions --------------------
    def toggle_flashlight(self):
        return
        self.flashlight_state = not self.flashlight_state
        if self.flashlight_state:
            self.flashlight_btn.configure(text="FLASHLIGHT ON", bg=GREEN, fg=BG_NORMAL)
        else:
            self.flashlight_btn.configure(text="FLASHLIGHT", bg=GREEN, fg=BG_NORMAL)

    def trigger_sos(self):
        return
        # Placeholder for integration with actual SOS signaling hardware.
        self.sos_btn.configure(text="SOS SENT", bg="#ff2b2b", activebackground="#ff2b2b")
        self.root.after(2000, lambda: self.sos_btn.configure(text="SOS ALERT", bg=ORANGE, activebackground=ORANGE))




def main():
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
