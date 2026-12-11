import sys
import io
import tkinter as tk
from tkinter import simpledialog, messagebox, scrolledtext
import multiprocessing
import queue

listen_process = None
active_processes = []

# ======================================================
# WORKER (TOP-LEVEL, REQUIRED FOR WINDOWS)
# ======================================================
def meshtastic_worker(args, out_q):
    import sys
    import io
    from meshtastic.__main__ import main as meshtastic_main

    buffer = io.StringIO()
    sys.stdout = buffer
    sys.stderr = buffer

    sys.argv = ["meshtastic"] + args
    try:
        meshtastic_main()
    except SystemExit:
        pass

    out_q.put(buffer.getvalue())


# ======================================================
# GUI LOGIC
# ======================================================
def run(args):
    if listen_process is not None and listen_process.is_alive():
        messagebox.showwarning(
            "Serial Busy",
            "Listen mode is active.\nStop it before running another command."
        )
        return

    output_box.insert(tk.END, f"\n>> meshtastic {' '.join(args)}\n")
    output_box.see(tk.END)

    out_q = multiprocessing.Queue()

    p = multiprocessing.Process(
        target=meshtastic_worker,
        args=(args, out_q)
)
    p.start()
    active_processes.append(p)

    def poll_output():
        try:
            while True:
                text = out_q.get_nowait()
                if text.strip():
                    output_box.insert(tk.END, text + "\n")
                    output_box.see(tk.END)
        except queue.Empty:
            pass

        if p.is_alive():
            root.after(100, poll_output)
        else:
            p.join()

    poll_output()


# ======================================================
# BUTTON CALLBACKS
# ======================================================
def device_info():
    run(["--info"])

def node_list():
    run(["--nodes"])

def send_message():
    msg = simpledialog.askstring("Send Message", "Enter message:")
    if msg:
        run(["--sendtext", msg])

def factory_reset():
    if messagebox.askyesno("Factory Reset", "This will reset the node.\nContinue?"):
        run(["--factory-reset"])

def set_position():
    dialog = tk.Toplevel(root)
    dialog.title("Set Fixed Position")
    dialog.geometry("300x260")
    dialog.grab_set()

    tk.Label(dialog, text="Latitude (-90 to 90)").pack()
    lat_entry = tk.Entry(dialog)
    lat_entry.pack()

    tk.Label(dialog, text="Longitude (-180 to 180)").pack()
    lon_entry = tk.Entry(dialog)
    lon_entry.pack()

    tk.Label(dialog, text="Altitude (meters)").pack()
    alt_entry = tk.Entry(dialog)
    alt_entry.pack()

    def submit():
        try:
            lat = float(lat_entry.get())
            lon = float(lon_entry.get())
            alt = int(float(alt_entry.get()))

            if not (-90 <= lat <= 90):
                raise ValueError("Latitude out of range")
            if not (-180 <= lon <= 180):
                raise ValueError("Longitude out of range")
            if not (-500 <= alt <= 9000):
                raise ValueError("Altitude out of range")

            if not messagebox.askyesno(
                "Confirm Position",
                f"Lat: {lat}\nLon: {lon}\nAlt: {alt} m\n\nApply?"
            ):
                return

            dialog.destroy()
            run([
                "--setlat", str(lat),
                "--setlon", str(lon),
                "--setalt", str(alt)
            ])

        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    tk.Button(dialog, text="Apply", command=submit).pack(pady=10)

def listen_debug():
    global listen_process

    if listen_process is not None and listen_process.is_alive():
        messagebox.showinfo(
            "Listen Active",
            "Listen mode is already running.\nStop it before running other commands."
        )
        return

    output_box.insert(tk.END, "\n>> meshtastic --listen --debug\n")
    output_box.see(tk.END)

    out_q = multiprocessing.Queue()

    listen_process = multiprocessing.Process(
        target=meshtastic_worker,
        args=(["--listen", "--debug"], out_q)
    )
    listen_process.start()

    def poll():
        try:
            while True:
                text = out_q.get_nowait()
                if text.strip():
                    output_box.insert(tk.END, text + "\n")
                    output_box.see(tk.END)
        except queue.Empty:
            pass

        if listen_process.is_alive():
            root.after(100, poll)

    poll()

def stop_listen():
    global listen_process

    if listen_process and listen_process.is_alive():
        listen_process.terminate()
        listen_process.join()
        listen_process = None
        output_box.insert(tk.END, "\n[Listen stopped]\n")
        output_box.see(tk.END)

def on_exit():
    # Stop listen mode
    global listen_process
    if listen_process and listen_process.is_alive():
        listen_process.terminate()
        listen_process.join()

    # Stop all other workers
    for p in active_processes:
        if p.is_alive():
            p.terminate()
            p.join()

    root.destroy()




# ======================================================
# MAIN (ONLY ONE!)
# ======================================================
if __name__ == "__main__":
    multiprocessing.freeze_support()

    root = tk.Tk()
    root.title("Meshtastic Smart Controller")
    root.geometry("800x500")
    root.protocol("WM_DELETE_WINDOW", on_exit)


    left = tk.Frame(root)
    left.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

    tk.Button(left, text="Device Info", width=20, command=device_info).pack(pady=4)
    tk.Button(left, text="Node List", width=20, command=node_list).pack(pady=4)
    tk.Button(left, text="Send Message", width=20, command=send_message).pack(pady=4)
    tk.Button(left, text="Set Fixed Position", width=20, command=set_position).pack(pady=4)
    tk.Button(left, text="Listen / Debug", width=20, command=listen_debug).pack(pady=4)
    tk.Button(left, text="Factory Reset", width=20, fg="red", command=factory_reset).pack(pady=10)
    tk.Button(left, text="Stop Listen", width=20, command=stop_listen).pack(pady=4)


    output_box = scrolledtext.ScrolledText(
        root,
        wrap=tk.WORD,
        width=90,
        height=30,
        bg="black",
        fg="white",
        font=("Consolas", 10)
    )
    output_box.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

    root.mainloop()
