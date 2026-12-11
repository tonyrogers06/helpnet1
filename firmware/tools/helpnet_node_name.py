#!/usr/bin/env python3
"""
Minimal USB provisioning tool for HELPNET client-node identity.

This tool reads or updates the connected node's stored short name so the
client firmware can use it for:
- the home-screen label ("Device A2")
- the HELPNET uplink payload sender code
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from contextlib import contextmanager

try:
    from serial.tools import list_ports
except ImportError as exc:  # pragma: no cover - import guard for user machines
    raise SystemExit(
        "pyserial is required. Install dependencies with: pip install meshtastic"
    ) from exc

try:
    from meshtastic.serial_interface import SerialInterface
except ImportError as exc:  # pragma: no cover - import guard for user machines
    raise SystemExit(
        "meshtastic is required. Install dependencies with: pip install meshtastic"
    ) from exc


SYMBOLIC_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]{1,3}$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read or set the HELPNET client-node symbolic name over USB."
    )
    parser.add_argument(
        "--port",
        help="Serial port such as COM6. If omitted, the tool tries Meshtastic auto-detect.",
    )
    parser.add_argument(
        "--list-ports",
        action="store_true",
        help="List available serial ports and exit.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Show the current node identity and exit.",
    )
    parser.add_argument(
        "--set-short",
        metavar="CODE",
        help="Set the node short name, for example A2, V7, or P1.",
    )
    parser.add_argument(
        "--set-long",
        metavar="TEXT",
        help="Optionally set the long name at the same time.",
    )
    parser.add_argument(
        "--verify-delay",
        type=float,
        default=2.0,
        help="Seconds to wait before reconnecting to verify the saved name. Default: 2.0",
    )
    return parser.parse_args()


def list_serial_ports() -> int:
    ports = list(list_ports.comports())
    if not ports:
        print("No serial ports found.")
        return 1

    print("Available serial ports:")
    for port in ports:
        description = f" - {port.description}" if port.description else ""
        print(f"  {port.device}{description}")
    return 0


@contextmanager
def open_interface(port: str | None):
    iface = None
    try:
        iface = SerialInterface(devPath=port) if port else SerialInterface()
        yield iface
    finally:
        if iface is not None:
            try:
                iface.close()
            except Exception:
                pass


def _pick(dictionary: dict, *keys: str) -> str:
    for key in keys:
        value = dictionary.get(key)
        if value:
            return str(value)
    return ""


def get_local_user(interface) -> dict:
    node_num = getattr(interface.localNode, "nodeNum", None)
    if node_num is None:
        raise RuntimeError("Could not determine the local node number.")

    nodes_by_num = getattr(interface, "nodesByNum", None) or {}
    node_info = nodes_by_num.get(node_num)
    if isinstance(node_info, dict):
        user = node_info.get("user")
        if isinstance(user, dict):
            return user

    nodes = getattr(interface, "nodes", None) or {}
    for node_info in nodes.values():
        if not isinstance(node_info, dict):
            continue
        if node_info.get("num") == node_num and isinstance(node_info.get("user"), dict):
            return node_info["user"]

    raise RuntimeError("Could not read the local node owner information.")


def print_identity(interface, header: str) -> None:
    user = get_local_user(interface)
    node_num = getattr(interface.localNode, "nodeNum", 0)
    short_name = _pick(user, "shortName", "short_name")
    long_name = _pick(user, "longName", "long_name")
    node_id = _pick(user, "id")

    print(header)
    print(f"  Node number : 0x{int(node_num):08X}")
    print(f"  Node ID     : {node_id or '(unknown)'}")
    print(f"  Short name  : {short_name or '(empty)'}")
    print(f"  Long name   : {long_name or '(empty)'}")


def validate_symbolic_name(name: str) -> str:
    cleaned = name.strip().upper()
    if not SYMBOLIC_NAME_RE.fullmatch(cleaned):
        raise ValueError(
            "Invalid short name. Use 2 to 4 characters, start with a letter, "
            "and use only letters or digits, for example A2, V7, or P12."
        )
    return cleaned


def set_identity(port: str | None, short_name: str, long_name: str | None, verify_delay: float) -> int:
    short_name = validate_symbolic_name(short_name)

    with open_interface(port) as interface:
        print_identity(interface, "Current node identity:")
        print("")
        print(f"Setting short name to {short_name}...")
        if long_name:
            print(f"Setting long name to {long_name}...")
        interface.localNode.setOwner(short_name=short_name, long_name=long_name)

    time.sleep(max(verify_delay, 0.0))

    with open_interface(port) as interface:
        print("")
        print_identity(interface, "Verified node identity after reconnect:")

    return 0


def main() -> int:
    args = parse_args()

    if args.list_ports:
        return list_serial_ports()

    if args.set_short and args.show:
        print("Use either --show or --set-short, not both.")
        return 2

    if args.set_long and not args.set_short:
        print("--set-long can only be used together with --set-short.")
        return 2

    if args.show or not args.set_short:
        with open_interface(args.port) as interface:
            print_identity(interface, "Current node identity:")
        return 0

    try:
        return set_identity(args.port, args.set_short, args.set_long, args.verify_delay)
    except ValueError as exc:
        print(str(exc))
        return 2
    except Exception as exc:
        print(f"Failed to communicate with the node: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
