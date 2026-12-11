import sys
from meshtastic.__main__ import main as meshtastic_main
from meshtastic.tcp_interface import TCPInterface
from meshtastic.serial_interface import SerialInterface

def show_nodes():
    iface = None
    try:
        iface = SerialInterface()  # auto-detect COM
        nodes = iface.nodes.values()

        print("\n---- NODES ----")
        for n in nodes:
            user = n.get("user", {})
            pos = n.get("position", {})
            print(f"""
Node: {user.get('longName','?')}
ID:   {hex(n['num'])}
Role: {n.get('role','N/A')}
Lat:  {pos.get('latitude','N/A')}
Lon:  {pos.get('longitude','N/A')}
""")
    except Exception as exc:
        print(f"\nError reading nodes: {exc}")
    finally:
        if iface is not None:
            iface.close()


def run(args):
    print("\n>> meshtastic", " ".join(args), "\n")
    sys.argv = ["meshtastic"] + args
    try:
        meshtastic_main()
    except SystemExit:
        pass  # meshtastic calls sys.exit() normally

def menu():
    while True:
        print("\n==== MESHTASTIC SMART CLI ====")
        print("1. Device Info")
        print("2. Node List")
        print("3. Send Message")
        print("4. Factory Reset")
        print("5. Set Fixed Position")
        print("6. Listen (Debug)")
        print("0. Exit")

        c = input("Select option: ")

        if c == "1":
            run(["--info"])

        elif c == "2":
            show_nodes()

        elif c == "3":
            msg = input("Message: ")
            run(["--sendtext", msg])

        elif c == "4":
            confirm = input("Type YES to factory reset: ")
            if confirm == "YES":
                run(["--factory-reset"])

        elif c == "5":
            lat = input("Latitude: ")
            lon = input("Longitude: ")
            alt = input("Altitude (m): ")
            run(["--setlat", lat, "--setlon", lon, "--setalt", alt])

        elif c == "6":
            run(["--listen", "--debug"])

        elif c == "0":
            break

        else:
            print("Invalid option")

if __name__ == "__main__":
    menu()
