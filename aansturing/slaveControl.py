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
        
        master_ip = message.get("master_ip")
        env = message.get("cluster_env")
        extra = message.get("extra_info")
        
        print(f"[GEVONDEN] Master IP is: {master_ip} (Extra: {extra})")
        
        # Vanaf hier kun je nu veilig je echte Redis-verbinding starten!
        # bijvoorbeeld: r = redis.Redis(host=master_ip, port=6379)
        
        break # Stop met luisteren zodra de master gevonden is (optioneel)
        
    except json.JSONDecodeError:
        print("Ontvangen data kon niet worden gelezen als JSON.")