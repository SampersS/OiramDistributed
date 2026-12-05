import socket
import json
import time

# Instellingen
PORT = 50005
# Gegevens die je wilt meesturen
payload = {
    "master_ip": "192.168.1.50",
    "cluster_env": "production",
    "extra_info": "vrij veld voor extra data"
}
message = json.dumps(payload).encode('utf-8')

# UDP socket opzetten voor broadcast
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

print("Master start met broadcasten...")

try:
    while True:
        # Verstuur naar het broadcast-adres van het netwerk
        sock.sendto(message, ('<broadcast>', PORT))
        time.sleep(5) # Stuur elke 5 seconden een broadcast
except KeyboardInterrupt:
    print("Gestopt.")