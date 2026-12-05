import socket
import json

PORT = 50005

# Luister-socket opzetten
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(('', PORT))

print("Slave luistert naar master broadcasts...")

while True:
    data, addr = sock.recvfrom(1024) # Ontvang maximaal 1024 bytes
    try:
        message = json.loads(data.decode('utf-8'))

        print(f"[RECEIVED] From {addr}: {message}")

        # Sla de JSON data op in een bestand
        filename = "config.json"
        with open(filename, "w") as f:
            json.dump(message, f, indent=4)

        break

    except json.JSONDecodeError:
        print("Ontvangen data kon niet worden gelezen als JSON.")
