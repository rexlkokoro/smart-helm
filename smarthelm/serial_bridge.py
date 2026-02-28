"""Serial-to-web bridge for Smart Helmet data.

- Reads ESP8266 data from COM (JSON preferred, raw labeled supported).
- Serves HTTP endpoints:
  * /latest -> JSON snapshot
  * /stream -> Server-Sent Events (SSE) pushing latest once per second

Usage:
    pip install pyserial
    python serial_bridge.py --port COM4 --baud 115200 --host 0.0.0.0 --http-port 8787

Frontend can connect to http://<host>:8787/stream for live updates.
"""
import argparse
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

try:
    import serial  # type: ignore
except ImportError:
    serial = None

LATEST = {
    "temperature": None,
    "humidity": None,
    "gas_raw": None,
    "flame": None,
    "latitude": 23.3,
    "longitude": 85.4,
}
LATEST_LOCK = threading.Lock()


def parse_line(line: str):
    # Preferred JSON
    if line.startswith("{"):
        try:
            return json.loads(line)
        except Exception:
            return None

    pending = {}
    m = re.match(r"Temperature:\s*([\d.+-]+)", line)
    if m:
        pending["temperature"] = float(m.group(1))
        return pending
    m = re.match(r"Humidity:\s*([\d.+-]+)", line)
    if m:
        pending["humidity"] = float(m.group(1))
        return pending
    m = re.match(r"Gas Raw:\s*(\d+)", line)
    if m:
        pending["gas_raw"] = int(m.group(1))
        return pending
    m = re.match(r"Flame Raw:\s*(\d+)", line)
    if m:
        pending["flame"] = int(m.group(1))
        return pending
    m = re.match(r"Latitude:\s*([\d.+-]+)", line)
    if m:
        pending["latitude"] = float(m.group(1))
        return pending
    m = re.match(r"Longitude:\s*([\d.+-]+)", line)
    if m:
        pending["longitude"] = float(m.group(1))
        return pending
    return None


def serial_worker(port: str, baud: int):
    if serial is None:
        print("pyserial not installed; serial bridge disabled")
        return
    try:
        ser = serial.Serial(port, baud, timeout=1)
        print(f"[bridge] connected to {port} @ {baud}")
    except Exception as exc:
        print(f"[bridge] failed to open serial: {exc}")
        return

    partial = {}
    while True:
        try:
            raw = ser.readline()
            if not raw:
                continue
            line = raw.decode("utf-8", errors="ignore").strip()
            if not line:
                continue
            rec = parse_line(line)
            if rec is None:
                continue
            partial.update(rec)
            # Assume a record is complete once we have longitude or JSON provided all
            complete = ("longitude" in rec) or line.startswith("{")
            if complete:
                with LATEST_LOCK:
                    LATEST.update(partial)
                partial = {}
        except Exception as exc:
            print(f"[bridge] serial read error: {exc}")
            time.sleep(1)


class Handler(BaseHTTPRequestHandler):
    def _set_headers(self, status=200, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def do_GET(self):  # noqa: N802
        if self.path.startswith("/stream"):
            return self._stream()
        if self.path.startswith("/latest"):
            with LATEST_LOCK:
                data = dict(LATEST)
            self._set_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
            return
        self._set_headers(404)
        self.wfile.write(b"Not found")

    def log_message(self, format, *args):  # suppress noisy logs
        return

    def _stream(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        try:
            while True:
                with LATEST_LOCK:
                    data = json.dumps(LATEST)
                self.wfile.write(f"data: {data}\n\n".encode("utf-8"))
                self.wfile.flush()
                time.sleep(1.0)
        except Exception:
            return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="COM4")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--http-port", type=int, default=8787)
    args = parser.parse_args()

    threading.Thread(target=serial_worker, args=(args.port, args.baud), daemon=True).start()
    server = HTTPServer((args.host, args.http_port), Handler)
    print(f"[bridge] HTTP on http://{args.host}:{args.http_port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
