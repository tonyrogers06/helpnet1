#!/usr/bin/env python3
"""
Minimal HELPNET client-node naming app for Windows.

This app auto-detects the connected USB node, shows the current identity,
lets the user set a short symbolic code like A2 or V7, then closes the
serial connection after each action.
"""

from __future__ import annotations

import time
import tkinter as tk
from tkinter import messagebox

IMPORT_ERROR = None

try:
    from helpnet_node_name import _pick, get_local_user, open_interface, validate_symbolic_name
except BaseException as exc:  # pragma: no cover - GUI import guard
    IMPORT_ERROR = str(exc)


class HelpnetNodeNameApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("HELPNET Node Name Tool")
        self.root.resizable(False, False)

        self.status_var = tk.StringVar(value="Connect one client node by USB, then click Refresh.")
        self.node_num_var = tk.StringVar(value="-")
        self.node_id_var = tk.StringVar(value="-")
        self.short_name_var = tk.StringVar(value="-")
        self.long_name_var = tk.StringVar(value="-")

        self.new_short_var = tk.StringVar()
        self.new_long_var = tk.StringVar()

        self._build_ui()

        if IMPORT_ERROR:
            self._set_status("Dependency error. Install meshtastic first.", error=True)
            messagebox.showerror(
                "HELPNET Node Name Tool",
                "This app needs the Meshtastic Python package.\n\n"
                "Run this once in PowerShell inside the project folder:\n"
                "pip install meshtastic\n\n"
                f"Details: {IMPORT_ERROR}",
            )

    def _build_ui(self) -> None:
        outer = tk.Frame(self.root, padx=14, pady=14)
        outer.pack(fill="both", expand=True)

        title = tk.Label(outer, text="HELPNET Client Node Naming", font=("Segoe UI", 12, "bold"))
        title.grid(row=0, column=0, columnspan=2, sticky="w")

        tk.Label(
            outer,
            text="This app auto-detects the connected USB node.\nIt opens the port only while reading or writing.",
            justify="left",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 12))

        info = tk.LabelFrame(outer, text="Current Node")
        info.grid(row=2, column=0, columnspan=2, sticky="ew")
        info.columnconfigure(1, weight=1)

        self._add_info_row(info, 0, "Node number:", self.node_num_var)
        self._add_info_row(info, 1, "Node ID:", self.node_id_var)
        self._add_info_row(info, 2, "Short name:", self.short_name_var)
        self._add_info_row(info, 3, "Long name:", self.long_name_var)

        edit = tk.LabelFrame(outer, text="Set Client Node Name")
        edit.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        edit.columnconfigure(1, weight=1)

        tk.Label(edit, text="Short name:").grid(row=0, column=0, sticky="w", padx=8, pady=(8, 4))
        self.short_entry = tk.Entry(edit, textvariable=self.new_short_var, width=18)
        self.short_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=(8, 4))

        tk.Label(edit, text="Long name:").grid(row=1, column=0, sticky="w", padx=8, pady=(4, 8))
        self.long_entry = tk.Entry(edit, textvariable=self.new_long_var, width=28)
        self.long_entry.grid(row=1, column=1, sticky="ew", padx=(0, 8), pady=(4, 8))

        hint = tk.Label(
            edit,
            text="Short name rules: 2 to 4 chars, start with a letter, letters/digits only.\nExamples: A2, V7, P12",
            justify="left",
        )
        hint.grid(row=2, column=0, columnspan=2, sticky="w", padx=8, pady=(0, 8))

        actions = tk.Frame(outer)
        actions.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 0))

        self.refresh_button = tk.Button(actions, text="Refresh", width=14, command=self.refresh_identity)
        self.refresh_button.pack(side="left")

        self.save_button = tk.Button(actions, text="Set Name", width=14, command=self.set_identity)
        self.save_button.pack(side="left", padx=8)

        self.close_button = tk.Button(actions, text="Close", width=14, command=self.root.destroy)
        self.close_button.pack(side="right")

        self.status_label = tk.Label(
            outer,
            textvariable=self.status_var,
            justify="left",
            wraplength=420,
            anchor="w",
            fg="#0b4f1d",
        )
        self.status_label.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(12, 0))

    def _add_info_row(self, parent: tk.Widget, row: int, label: str, value_var: tk.StringVar) -> None:
        tk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=8, pady=4)
        tk.Label(parent, textvariable=value_var, anchor="w").grid(row=row, column=1, sticky="w", padx=(0, 8), pady=4)

    def _set_busy(self, busy: bool) -> None:
        state = "disabled" if busy else "normal"
        self.refresh_button.config(state=state)
        self.save_button.config(state=state)
        self.close_button.config(state=state)
        self.short_entry.config(state=state)
        self.long_entry.config(state=state)
        self.root.update_idletasks()

    def _set_status(self, text: str, error: bool = False) -> None:
        self.status_var.set(text)
        color = "#8b0000" if error else "#0b4f1d"
        self.status_label.config(fg=color)

    def refresh_identity(self) -> None:
        if IMPORT_ERROR:
            return

        self._set_busy(True)
        self._set_status("Reading connected node...")

        try:
            with open_interface(None) as interface:
                user = get_local_user(interface)
                node_num = getattr(interface.localNode, "nodeNum", 0)

            self.node_num_var.set(f"0x{int(node_num):08X}")
            self.node_id_var.set(_pick(user, "id") or "(unknown)")
            self.short_name_var.set(_pick(user, "shortName", "short_name") or "(empty)")
            self.long_name_var.set(_pick(user, "longName", "long_name") or "(empty)")
            self.new_short_var.set(_pick(user, "shortName", "short_name"))
            self.new_long_var.set(_pick(user, "longName", "long_name"))
            self._set_status("Node read complete. The USB port has been released.")
        except Exception as exc:
            self._set_status(f"Could not read the node: {exc}", error=True)
            messagebox.showerror("HELPNET Node Name Tool", f"Could not read the node.\n\n{exc}")
        finally:
            self._set_busy(False)

    def set_identity(self) -> None:
        if IMPORT_ERROR:
            return

        short_name = self.new_short_var.get().strip()
        long_name = self.new_long_var.get().strip()

        try:
            short_name = validate_symbolic_name(short_name)
        except ValueError as exc:
            self._set_status(str(exc), error=True)
            messagebox.showwarning("HELPNET Node Name Tool", str(exc))
            return

        self._set_busy(True)
        self._set_status(f"Writing {short_name} to the connected node...")

        try:
            with open_interface(None) as interface:
                interface.localNode.setOwner(short_name=short_name, long_name=(long_name or None))

            time.sleep(2.0)

            with open_interface(None) as interface:
                user = get_local_user(interface)
                node_num = getattr(interface.localNode, "nodeNum", 0)

            saved_short = _pick(user, "shortName", "short_name") or "(empty)"
            saved_long = _pick(user, "longName", "long_name") or "(empty)"
            self.node_num_var.set(f"0x{int(node_num):08X}")
            self.node_id_var.set(_pick(user, "id") or "(unknown)")
            self.short_name_var.set(saved_short)
            self.long_name_var.set(saved_long)
            self.new_short_var.set(saved_short if saved_short != "(empty)" else "")
            self.new_long_var.set(saved_long if saved_long != "(empty)" else "")
            self._set_status("Name updated successfully. The USB port has been released.")
            messagebox.showinfo(
                "HELPNET Node Name Tool",
                f"Saved successfully.\n\nShort name: {saved_short}\nLong name: {saved_long}",
            )
        except Exception as exc:
            self._set_status(f"Could not write the node: {exc}", error=True)
            messagebox.showerror("HELPNET Node Name Tool", f"Could not write the node.\n\n{exc}")
        finally:
            self._set_busy(False)


def main() -> None:
    root = tk.Tk()
    HelpnetNodeNameApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
