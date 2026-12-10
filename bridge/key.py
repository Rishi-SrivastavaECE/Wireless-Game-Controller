import time
import serial
import serial.tools.list_ports
from pynput.keyboard import Controller, Key

# ---------- settings ----------
PORT = None              # None = find it automatically; or e.g. "COM3"
BAUD = 115200
STEER_THRESHOLD = 6.0    # degrees of steering before A/D counts as pressed

# ---------- control mapping: control name -> key ----------
KEYS = {
    "left":       'a',
    "right":      'd',
    "accelerate": 'w',
    "reverse":    's',
    "jump":       Key.space,
    "boost":      Key.shift,
}

kb = Controller()
held = set()

def find_port():
    for p in serial.tools.list_ports.comports():
        if any(k in (p.description or "").upper() for k in ("CP210", "CH340", "USB SERIAL", "USB-SERIAL")):
            return p.device
    raise SystemExit("ESP32 not found. Check the cable, or set PORT by hand.")

def hold(key, on):
    if on and key not in held:
        kb.press(key)
        held.add(key)
    elif not on and key in held:
        kb.release(key)
        held.discard(key)

def release_all():
    for k in list(held):
        kb.release(k)
    held.clear()

ser = serial.Serial()
ser.port = PORT or find_port()
ser.baudrate = BAUD
ser.timeout = 0.2
ser.dtr = False          # opening the port must not reset the ESP32
ser.rts = False
ser.open()

print("Connected on", ser.port, "- click the game window so it has focus. Ctrl+C to stop.")
last_ok = time.time()

try:
    while True:
        line = ser.readline().decode(errors="ignore").strip()

        if line.startswith("S,"):
            try:
                v = line.split(",")
                steer = float(v[1])
                hold(KEYS["left"],       steer < -STEER_THRESHOLD)
                hold(KEYS["right"],      steer >  STEER_THRESHOLD)
                hold(KEYS["accelerate"], v[2] == "1")
                hold(KEYS["reverse"],    v[3] == "1")
                hold(KEYS["jump"],       v[4] == "1")
                hold(KEYS["boost"],      v[5] == "1")
                last_ok = time.time()
            except (ValueError, IndexError):
                pass                     # a damaged line: ignore it

        if time.time() - last_ok > 0.5:  # no valid data for half a second
            release_all()
except KeyboardInterrupt:
    pass
finally:
    release_all()                        # never leave a key stuck down
    ser.close()