# Wireless Game Controller (ESP32)

Turn your phone into a motion game controller. Tilt to steer, hold on-screen buttons to accelerate, reverse, jump and boost, and a game running in Chrome on your laptop responds as if you were pressing the keyboard.

Game Link: https://poki.com/en/g/rocket-soccer-derby

Built for the [SiliconPen](https://www.siliconpen.com) ESP32 series.

- **Just want it working?** Follow the [Quick Start](#quick-start) below. About ten minutes.
- **Want to understand how and why it works?** Read the article: **[Part 2: Build a Wi-Fi Game Controller with ESP32](#)** *(link coming soon)*, which builds this project step by step and ends with a "Make it your own" toolkit for building controllers for any game.
- **New to ESP32 Wi-Fi?** Start with the previous article: [ESP32 Wi-Fi: From Fundamentals to Implementation](https://www.siliconpen.com/posts/esp32-wi-fi-from-fundamentals-to-implementation.html).

Check if the motion sensor in your phone is available to use: https://rishi-srivastavaece.github.io/motion-controller-test/

---

## How it works

```
Phone ──Wi-Fi (HTTPS)──► ESP32 ──USB serial──► Laptop (Python) ──keyboard──► Browser game
```

| Device | Job |
|---|---|
| **Phone** | Reads its tilt sensor and your touches, and sends them to the ESP32 |
| **ESP32** | Creates its own Wi-Fi network, serves the controller page, receives the controls, and forwards them over USB |
| **Laptop** | A small Python script reads the USB data and presses the matching keys |

Only the phone joins the ESP32's Wi-Fi. The laptop talks to it over the USB cable, so the laptop keeps its internet connection.

**Why HTTPS?** Phone browsers only give motion-sensor data to pages loaded over HTTPS. That's why the ESP32 runs a secure server with a self-signed certificate, and why your phone will show a warning (see [Quick Start](#quick-start), step 4).

---

## Controls

| Control | Key pressed |
|---|---|
| Tilt left | `A` |
| Tilt right | `D` |
| ACCELERATE (hold) | `W` |
| REVERSE (hold) | `S` |
| JUMP (hold) | `Space` |
| BOOST (hold) | `Shift` |

---

## What you need

- An **ESP32 DevKit** (the `esp32dev` board) and a **USB data cable** (some cables only charge)
- A **smartphone** with a motion sensor and a modern browser (Chrome on Android, Safari on iPhone)
- A **laptop** with:
  - [VS Code](https://code.visualstudio.com/) and the [PlatformIO extension](https://platformio.org/install/ide?install=vscode)
  - [Python 3](https://www.python.org/downloads/)
- A **keyboard-controlled game** that runs in Chrome (W/A/S/D, Space, Shift)

**Tested with:** *[fill in: OS, Python version, phone models and browsers, PlatformIO platform version]*

---

## Quick start

### 1. Get the code

```bash
git clone https://github.com/Rishi-SrivastavaECE/Wireless-Game-Controller.git
```

Open the **folder that contains `platformio.ini`** in VS Code (File → Open Folder). Opening a parent folder can break PlatformIO.

### 2. Upload to the ESP32 (two uploads, both needed)

Plug in the ESP32. Then run these in order, from the PlatformIO sidebar (Project Tasks → `esp32dev`) or the terminal:

| Step | PlatformIO sidebar | Terminal |
|---|---|---|
| Upload the **web page** | Platform → **Upload Filesystem Image** | `pio run -t uploadfs` |
| Upload the **firmware** | General → **Upload** | `pio run -t upload` |

> The page and the firmware are stored separately. Change the page, upload the filesystem image. Change the C++ code, upload the firmware. If something seems stuck on an old version, you probably skipped one.

### 3. Check that the ESP32 is running

Open the serial monitor (PlatformIO → Monitor, or `pio device monitor`). You should see:

```
=== HTTPS BUILD ===
...
5. server.start() returned
Running: yes
```

followed by a fast stream of lines like `S,0.0,0,0,0,0`.

**Now close the serial monitor.** Only one program can use the USB port at a time, and the Python script needs it.

### 4. Connect the phone

1. Join the Wi-Fi network **`SiliconPen_Controller`** (password `12345678`).
   - If the phone says "no internet" and offers to switch networks, choose **stay connected** (or turn off mobile data while testing).
2. Open **`https://192.168.4.1`** in the phone's browser. Type the `https://` yourself.
3. You'll see a warning such as *"Your connection is not private"*. **This is expected.** The ESP32 signs its own certificate, which browsers don't recognise. Tap **Advanced** (or *Show Details*), then proceed to the site.

### 5. Enable the sensor and calibrate

1. Turn the phone to **landscape**.
2. Tap **ENABLE MOTION SENSOR**. The status should change to `SENSOR ACTIVE`, then `LINK OK · xx ms`.
   - iPhones show a permission pop-up. Tap Allow.
3. Hold the phone the way you'll play, then tap **CALIBRATE NEUTRAL**. Steering stays at 0 until you do.
4. Tune **SENSITIVITY** and **DEAD ZONE** to taste.

### 6. Start the Python bridge

```bash
pip install pyserial pynput
```

Find your ESP32's port:

```bash
python -m serial.tools.list_ports
```

Open the Python script in `bridge/` and set `PORT` to your port (for example `"COM3"` on Windows or `"/dev/ttyUSB0"` on Linux). The script has been updated with auto port detection, set the port manually if that doesn't work. Then run it:

```bash
python bridge/key.py
```

You should see `Bridge running...`.

### 7. Play

Open your game in Chrome and **click inside the game window** so it has keyboard focus. Tilt and hold the buttons.

To stop, press `Ctrl+C` in the terminal. The script releases all keys before it exits.

---

## Troubleshooting

Work through the chain from left to right and stop at the first thing that fails.

| Check | Expected | If not |
|---|---|---|
| Page status line | `LINK OK · xx ms` | See "Phone and page" below |
| Serial monitor, while holding ACCELERATE | `S,0.0,1,0,0,0` (third field is `1`) | See "ESP32 and serial" |
| Python script | `Bridge running...` with no error | See "Python" |
| Game | Reacts to the controls | See "Game" |

### Phone and page

| Symptom | Likely cause | Fix |
|---|---|---|
| "Your connection is not private" | Expected: self-signed certificate | Advanced → proceed |
| Page won't open | Wrong address, or phone left the Wi-Fi | Use `https://192.168.4.1`. Stay connected to `SiliconPen_Controller` |
| `http://192.168.4.1` doesn't load | Expected: the server only speaks HTTPS | Use `https://` |
| Angle never moves / sensor unavailable | Sensor permission or page not secure | Open the page over `https://`. On Android Chrome, check the site's *Motion sensors* permission. On iPhone, close the tab and allow the prompt again |
| Steering stays at 0° | Not calibrated | Tap **CALIBRATE NEUTRAL** |
| Steers the wrong way | Phone orientation | Calibrate again, or swap `a` and `d` in the bridge script |
| Status says `LINK LOST` | Requests are failing | Check you accepted the certificate warning and that the firmware is uploaded |
| You changed the page but see the old one | The ESP32 serves its stored copy | Run **Upload Filesystem Image**, then reload (try a private tab) |

### ESP32 and serial

| Symptom | Likely cause | Fix |
|---|---|---|
| `index.html missing` in the monitor | Filesystem image not uploaded | Run **Upload Filesystem Image** |
| No `S,` lines | Firmware not uploaded, or wrong port | Run **Upload**. Check the port |
| `S,` lines appear but never change | The phone isn't sending | Check the page status for `LINK OK` |
| Build error `hwcrypto/sha.h: No such file` | The HTTPS library needs a one-line fix | The patched library is in `lib/`. Make sure it's there and that `platformio.ini` does not also list it under `lib_deps` |
| Upload fails ("port busy") | Serial monitor or the Python script is open | Close them and try again |

### Python

| Symptom | Likely cause | Fix |
|---|---|---|
| `could not open port` | Wrong `PORT` | List ports with `python -m serial.tools.list_ports` and edit `PORT` |
| "Access denied" / `PermissionError` | Another program has the port | Close the serial monitor |
| `ModuleNotFoundError` | Packages installed for a different Python | `python -m pip install pyserial pynput` |
| macOS: nothing happens | Terminal lacks keyboard-control permission | Grant it in System Settings → Privacy & Security (Accessibility / Input Monitoring) |

### Game

| Symptom | Likely cause | Fix |
|---|---|---|
| Nothing happens in the game | The game window doesn't have focus | Click inside the game after starting the script |
| A text editor shows one letter per press, not a stream | Normal: the script holds a key down but doesn't auto-repeat it | Test in the game. Games read whether a key is *down* |
| BOOST does nothing | The game wants *left* Shift specifically | In the bridge script, change `Key.shift` to `Key.shift_l` |
| Car twitches left and right | Steering sits on the threshold | Raise the DEAD ZONE slider, or `STEER_DEADZONE` in the script |
| Car keeps driving after the phone locks | Failsafe not working | The ESP32 releases everything after 0.5 s without data. Check the firmware is the current version |
| Noticeable delay | Expected with HTTPS request/response | See [Known limitations](#known-limitations) |

---

## Project structure

```
.
├── platformio.ini        # build settings for the ESP32
├── src/main.cpp          # firmware: Wi-Fi access point, HTTPS server, serial output
├── data/index.html       # the controller web page (uploaded to the ESP32's flash)
├── include/
│   ├── cert.h            # TLS certificate (public)
│   └── key.h             # TLS private key (DEMO KEY, see the security note)
├── lib/                  # HTTPS server library, with a one-line compatibility fix
└── bridge/               # Python script: serial in, key presses out
```

---

## Security note

`include/key.h` is the certificate's private key, and it is **published in this repository** so the project works out of the box. That is fine for a demo on your desk. **Never reuse this key for a real device or service.** Anyone can read it. The Wi-Fi password (`12345678`) is also a demo value, so change `ssid` and `password` in `src/main.cpp` if you want to.

### Generate your own certificate (optional)

You'll need to do this if you change the ESP32's IP address (the IP is baked into the certificate). Run in a folder of your choice:

```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
  -keyout key.pem -out cert.pem \
  -subj "/CN=SiliconPen" \
  -addext "subjectAltName=IP:192.168.4.1"
openssl x509 -in cert.pem -outform DER -out cert.der
openssl rsa  -in key.pem  -outform DER -out key.der
```

On **Windows Git Bash**, put `MSYS_NO_PATHCONV=1` in front of the first command, or the `/CN=...` argument is rewritten as a file path.

Then convert `cert.der` and `key.der` into the C arrays `cert.h` and `key.h` (`cert_der`, `cert_der_len`, `key_der`, `key_der_len`) and replace the files in `include/`. The article explains every step and what a certificate really is.

---

## Known limitations

- **Some lag.** Every update is a separate HTTPS request and response, so latency is noticeable and varies. A WebSocket version, which keeps one connection open, is planned as a follow-up, with a side-by-side comparison.
- **Steering is on/off.** Keyboard keys are either down or up, so any tilt beyond the threshold is a full turn. For smooth steering you'd need a virtual gamepad (covered in the article's "Make it your own" section).
- **One phone at a time** works best. The ESP32 can only hold a few secure connections.
- **Tested on Windows.** The Python bridge should work on Linux and macOS, but they are untested.

---

## Make it your own

The controller is built from separate blocks (phone, state line, ESP32, serial, key mapping), so changing games usually means editing one place:

- **Different keys or a different game:** edit the key mapping in the bridge script.
- **More buttons or values:** the phone, the ESP32 and the Python script share one line of text, `steering,accelerate,reverse,jump,boost`. Add a field in all three places, at the end.
- **Look and feel:** colours and layout are in `data/index.html`. Remember to run **Upload Filesystem Image** after editing it.

> **If you edit the page:** don't block `touchstart` on the Enable and Calibrate buttons. Doing so cancels their click and they stop responding. Apply it only to the hold-buttons.

The article walks through each of these in detail.

---

## License

MIT License

## Credits

Built by [Rishi](https://www.siliconpen.com) for the SiliconPen ESP32 series. The HTTPS server uses the [esp32_https_server](https://github.com/fhessel/esp32_https_server) library by Frank Hessel.
