import time
import serial
from pynput.keyboard import Controller, Key

PORT = "COM9"            # same port PlatformIO uploads to
BAUD = 115200
STEER_DEADZONE = 6.0     # degrees before A/D engages (page range is +/-35)

kb = Controller()
held = set()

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
ser.port, ser.baudrate, ser.timeout = PORT, BAUD, 0.2
ser.dtr = False          # opening the port won't reset the ESP32
ser.rts = False
ser.open()

print("Bridge running. Click the game window in Chrome so it has focus. Ctrl+C to stop.")
last_ok = time.time()

try:
    while True:
        line = ser.readline().decode(errors="ignore").strip()
        if line.startswith("S,"):
            try:
                v = line.split(",")
                steer = float(v[1])
                hold('a', steer < -STEER_DEADZONE)
                hold('d', steer > STEER_DEADZONE)
                hold('w', v[2] == "1")
                hold('s', v[3] == "1")
                hold(Key.space, v[4] == "1")
                hold(Key.shift, v[5] == "1")
                last_ok = time.time()
            except (ValueError, IndexError):
                pass
        if time.time() - last_ok > 0.5:   # serial lost: let go of everything
            release_all()
except KeyboardInterrupt:
    pass
finally:
    release_all()
    ser.close()