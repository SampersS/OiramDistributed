import socket
import json
import time

# Instellingen
PORT = 50005

# Jouw configuratie-woordenboek (config)
payload = {
    "master_ip": "192.168.137.155",
    "redis_port": 6379,
    "q_key": "queue_v3"
}

# Converteer naar JSON bytes om te verzenden
message = json.dumps(payload).encode('utf-8')

# UDP socket opzetten voor broadcast
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

print(f"Master start met broadcasten van config (Poort {PORT})...")

try:
    while True:
        # Verstuur naar het broadcast-adres van het netwerk
        sock.sendto(message, ('<broadcast>', PORT))
        time.sleep(5) # Stuur elke 5 seconden een broadcast
except KeyboardInterrupt:
    print("\nBroadcast gestopt.")
