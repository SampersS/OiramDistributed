import socket
import json
import time
import shutil
import os
import subprocess

# Instellingen
PORT = 50005

# Controleer of config.json al bestaat
if not os.path.exists("config.json"):
    shutil.copy("config_template.json", "config.json")

# Jouw configuratie-woordenboek (config)
import json
with open("config.json", "r") as f:
    payload = json.load(f)

# Converteer naar JSON bytes om te verzenden
message = json.dumps(payload).encode('utf-8')

processes = []

# UDP socket opzetten voor broadcast
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

print(f"Master start met broadcasten van config (Poort {PORT})...")

#start 1 thread van dit programma, later kan je dit vervangen door 4 (max threads pi4)
script_pad = "../" + payload.get("run_folder") + "/claudeMasterCode.py"
proces = subprocess.Popen(["python", script_pad])
processes.append(proces)
print(f"Python-proces gestart met PID: {proces.pid}")

#start thread van evaluatie die om de zoveel tijd evalueert
script_pad = "../testing/evaluation.py"
proces = subprocess.Popen(["python", script_pad])
processes.append(proces)
print(f"Python-proces gestart met PID: {proces.pid}")

try:
    while True:
        # Verstuur naar het broadcast-adres van het netwerk
        sock.sendto(message, ('<broadcast>', PORT))
        time.sleep(5) # Stuur elke 5 seconden een broadcast
except KeyboardInterrupt:
    for proc in processes:
        print("[INFO] subprocess wordt afgesloten...")
        proc.terminate()
        try:
            proc.wait(timeout=3) # Wacht tot het netjes afsluit
        except subprocess.TimeoutExpired:
            proc.kill() # Forceer stop als het blijft hangen
    print("\nBroadcast gestopt.")
