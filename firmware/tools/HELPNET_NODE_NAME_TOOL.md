# HELPNET Node Name Tool

This tool lets you set the symbolic code of a `helpnet1` client node from a PC over USB, without changing the firmware build each time.

It is meant for client nodes only.
Do not use it as part of the gateway workflow unless you intentionally want to change the gateway's stored owner record too.

## What It Changes

It updates the node's stored `short_name`.

Your current client firmware now uses that stored short name for:
- the home screen label, for example `Device A2`
- the HELPNET uplink sender code, for example `U,A2,78,HELP_NEEDED`

## File

Tool path:
- `tools/helpnet_node_name.py`
- `tools/helpnet_node_name_app.pyw`

## Requirements

Install Python package support on the PC:

```powershell
pip install meshtastic
```

That installs the Meshtastic Python client and its serial dependency.

Source used for this tool:
- Meshtastic Python API docs: `SerialInterface()` and `Node.setOwner(...)`
- https://python.meshtastic.org/
- https://raw.githubusercontent.com/meshtastic/python/master/meshtastic/node.py

## Basic Usage

### Easiest Windows App

Open:

- `tools\helpnet_node_name_app.pyw`

or use the Desktop launcher once I place it there for you.

The app:
- auto-detects the connected USB node
- reads the current name
- writes the new short name
- verifies it again
- releases the USB port after each action

### Terminal Version

List COM ports:

```powershell
python tools\helpnet_node_name.py --list-ports
```

Show the currently connected node identity:

```powershell
python tools\helpnet_node_name.py --show
```

Show a specific port:

```powershell
python tools\helpnet_node_name.py --port COM6 --show
```

Set the short symbolic name:

```powershell
python tools\helpnet_node_name.py --port COM6 --set-short A2
```

Set both short and long name:

```powershell
python tools\helpnet_node_name.py --port COM6 --set-short V7 --set-long "Velacheri Node"
```

If you omit `--port`, the tool tries Meshtastic auto-detect and uses the connected device it finds.

## Naming Rules

The tool accepts short names like:
- `A2`
- `V7`
- `P1`
- `P12`

Rules:
- 2 to 4 characters
- first character must be a letter
- only letters and digits are allowed

## Recommended Workflow

1. Flash the generic `helpnet1` firmware.
2. Connect the client node by USB.
3. Run:

```powershell
python tools\helpnet_node_name.py --port COM6 --set-short A2
```

4. Check the node screen and confirm it shows `Device A2`.
5. Repeat for the next field node with a different code.

## Notes

- The tool reconnects after writing and prints the saved identity again.
- If two nodes are connected by USB at the same time, use `--port COMx` explicitly.
- This tool does not reflash firmware.
- This tool does not change the gateway's hardcoded `Gateway` screen label.
