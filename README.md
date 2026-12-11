# Helpnet1 — Disaster Relief LoRa Mesh & Cloud Relay System

**Helpnet1** is an off-grid disaster-relief LoRa communication network built on **ESP32 + SX1278 (433 MHz)** hardware. It pairs dedicated **Field (End) Node** and **Gateway Node** firmware with a **Raspberry Pi serial-to-MQTT cloud relay**, host CLI/GUI management utilities, and a discrete-event mesh simulator.

![Helpnet1 Architecture Diagram](docs/architecture.jpg)

---

## Table of Contents

- [System Overview](#system-overview)
- [How Helpnet1 Differs from Stock Meshtastic](#how-helpnet1-differs-from-stock-meshtastic)
- [Repository Structure](#repository-structure)
- [Hardware Configuration](#hardware-configuration)
- [Build & Flash Firmware](#build--flash-firmware)
- [Host CLI, GUI & Simulator](#host-cli-gui--simulator)
- [Credits & Upstream Base](#credits--upstream-base)

---

## System Overview

Helpnet1 separates field messaging from cloud backhaul across three tiers:

1. **Field Node (`helpnet1`):** Portable ESP32 + SX1278 node with an OLED screen and single push-button (`GPIO17`). Sends structured emergency status uplinks over LoRa:
   ```text
   U,<SHORTNAME>,<BATTERY_PERCENT>,<MESSAGE>
   ```
2. **Gateway Node (`helpnet1_gateway`):** Stationary LoRa gateway positioned at the edge of the off-grid zone. Broadcasts periodic `"HB1"` heartbeats so field nodes know a gateway is reachable, receives uplinks, and emits `HELPNET1_UPLINK:<payload>` lines over wired USB serial (`115200` baud).
3. **Raspberry Pi Cloud Relay (Internet-Connected Zone):** Wired directly via USB serial to the Gateway Node. A Python reader monitors the gateway's serial logs, parses **timestamp (`time`)**, **node name (`name`)**, and **message (`msg`)**, and publishes them over **MQTT** to the cloud broker and dashboard.

---

## How Helpnet1 Differs from Stock Meshtastic

While Helpnet1 retains Meshtastic's LoRa physical layer (`RadioLib`/SX1278), Protobuf framing, and `PhoneAPI` serial/BLE/TCP compatibility, its **routing model, UI, and cloud bridge** are redesigned for emergency response:

| Aspect | Stock Meshtastic | Helpnet1 |
| :--- | :--- | :--- |
| **Network Topology** | Symmetric peer-to-peer mesh | **Gateway-centric uplink architecture** via [`HelpnetUplinkModule`](firmware/src/modules/HelpnetUplinkModule.cpp) on `PRIVATE_APP` |
| **Gateway Discovery** | None (general flooding) | Gateway broadcasts `"HB1"` heartbeats; field nodes track gateway liveness (`HELPNET1_GATEWAY_TIMEOUT_MS=240000`) and queue or fallback-broadcast if offline |
| **User Interface** | Multi-screen (clock, node list, GPS, LoRa stats, WiFi, etc.) | **Locked emergency UI** in [`Screen.cpp`](firmware/src/graphics/Screen.cpp) & [`CannedMessageModule.cpp`](firmware/src/modules/CannedMessageModule.cpp) opening directly to canned messages under a `"HELPNET"` top bar + gateway status menu ([`MenuHandler.cpp`](firmware/src/graphics/draw/MenuHandler.cpp)) |
| **Cloud Backhaul** | Node-hosted WiFi MQTT | **Wired USB Serial → Raspberry Pi Python relay → Cloud MQTT**, allowing the gateway ESP32 to disable WiFi, BLE, and HTTPS |
| **Hardware Profile** | Multi-board defaults | Fixed `EU_433` (`433.0 MHz`), `NO_GPS=1`, `SCREEN_ON_TIME=0`, `MESHTASTIC_DISABLE_DEEP_SLEEP=1`, and external button on `GPIO17` |

---

## Repository Structure

```text
helpnet1/
├── docs/
│   └── architecture.jpg       # System & cloud-relay block diagram
├── firmware/                  # PlatformIO ESP32 LoRa firmware
│   ├── platformio.ini         # Environments: helpnet1 (end node) & helpnet1_gateway
│   ├── variants/esp32/helpnet1/
│   │   └── variant.h          # Pin mapping & RF/display settings
│   └── src/
│       ├── modules/HelpnetUplinkModule.{h,cpp}  # HB1 heartbeat & U,... uplink routing
│       ├── modules/CannedMessageModule.{h,cpp}  # Field-node canned message UI
│       └── graphics/                            # Helpnet1 boot logo, OLED UI & menus
└── cli/                       # Host utilities & mesh simulator
    ├── meshctl.py             # Interactive terminal CLI wrapper
    ├── meshctl_gui.py         # Tkinter desktop GUI controller
    └── meshtasticator/        # Discrete-event LoRa mesh simulator
```

---

## Hardware Configuration

Defined in [`firmware/variants/esp32/helpnet1/variant.h`](firmware/variants/esp32/helpnet1/variant.h):

| Component | Details / Pin Mapping |
| :--- | :--- |
| **MCU** | ESP32 DevKit V1 (`esp32doit-devkit-v1`) |
| **LoRa Radio** | SX1278 (`USE_RF95`, `433.0 MHz`, `EU_433` / `MESHTASTIC_REGION=2`) |
| **LoRa SPI** | `MOSI=GPIO27`, `MISO=GPIO19`, `SCK=GPIO5`, `CS=GPIO18` |
| **LoRa Control** | `DIO0=GPIO26`, `DIO1=GPIO33`, `DIO2=GPIO32`, `RESET=GPIO23` |
| **OLED Display** | SSD1306 128×64 I2C (`SDA=GPIO21`, `SCL=GPIO22`, addr `0x3C`) |
| **Inputs & Status** | `GPIO0` (Boot), `GPIO17` (External button to GND), `GPIO2` (LED), `GPIO35` (Battery ADC, `1.47x`) |

---

## Build & Flash Firmware

Requires [PlatformIO](https://platformio.org/). Compiled factory images are generated at `firmware/.pio/build/<env>/firmware.factory.bin` (flashable at `0x0`).

### Firmware Build Targets ([`firmware/platformio.ini`](firmware/platformio.ini))

| Environment | Role | Key Flags |
| :--- | :--- | :--- |
| `helpnet1` *(default)* | Field / End Node | `HELPNET1_GATEWAY_NODE=0`, `HELPNET1_GATEWAY_ID=0xA57002DCUL`, `HELPNET1_ALLOW_NO_GATEWAY=1` *(set to `0` for strict offline queueing)* |
| `helpnet1_gateway` | Gateway Node | `HELPNET1_GATEWAY_NODE=1`, `ENABLE_HELPNET1_SCREEN=1`, WiFi/BLE/HTTPS disabled |

> **Note:** Before building `helpnet1_gateway`, update the placeholder `USERPREFS_MQTT_ADDRESS`, `USERPREFS_MQTT_USERNAME`, and `USERPREFS_MQTT_PASSWORD` flags in [`firmware/platformio.ini`](firmware/platformio.ini) if using on-device MQTT settings.

```bash
cd firmware

# Build End Node (default)
pio run -e helpnet1

# Flash End Node via USB
pio run -e helpnet1 -t upload

# Build & Flash Gateway Node
pio run -e helpnet1_gateway -t upload

# Open serial monitor (115200 baud)
pio device monitor -b 115200
```

---

## Host CLI, GUI & Simulator

### Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install meshtastic
```

### Usage

- **Interactive Terminal CLI:** `python cli/meshctl.py`
- **Desktop GUI Controller:** `python cli/meshctl_gui.py`
- **Direct CLI Commands:**
  - USB Serial (auto-detect): `meshtastic --info`
  - WiFi / TCP: `meshtastic --host helpnet.local --info`
  - BLE: `meshtastic --ble-scan`
- **Mesh Simulator (`cli/meshtasticator/`):**
  ```bash
  cd cli/meshtasticator
  pip install -r requirements.txt
  python batchSim.py
  ```

---

## Credits & Upstream Base

Helpnet1 is built on top of the open-source **[Meshtastic](https://meshtastic.org/)** project:
- **Firmware base:** Derived from Meshtastic Firmware `2.7.15` (LoRa HAL/RadioLib integration, Protobuf definitions, `NodeDB`, `MeshService`, and `PhoneAPI` serial/BLE/TCP transport).
- **Host CLI & Simulator base:** Uses the [`meshtastic`](https://github.com/meshtastic/python) Python library (`v2.6.4`) and [`meshtasticator`](https://github.com/meshtastic/Meshtasticator) simulator.

Full credit goes to the Meshtastic authors and contributors for the underlying mesh stack upon which Helpnet1 was developed.
