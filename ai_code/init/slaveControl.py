import json
import os
import time
import subprocess
import socket

PORT = 50005

# Luister-socket opzetten
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(('', PORT))

print("Slave luistert naar master broadcasts...")
huidig_proces = None

while True:
    try:
        data, addr = sock.recvfrom(1024)  # Ontvang maximaal 1024 bytes
        message = json.loads(data.decode('utf-8'))

        print(f"[RECEIVED] From {addr}: {message}")

        filename = "config.json"
        bestaat_al = os.path.exists(filename)
        heeft_veranderingen = True

        if bestaat_al:
            try:
                with open(filename, "r") as f:
                    oude_data = json.load(f)
                
                # Vergelijk oude data met het nieuwe bericht
                if oude_data == message:
                    heeft_veranderingen = False
            except (json.JSONDecodeError, IOError):
                pass

        script_pad = "../" + message.get("run_folder") + "/claudeSlaveCode.py"
        # Als er veranderingen zijn (of het bestand bestaat nog niet)
        if heeft_veranderingen:
            with open(filename, "w") as f:
                json.dump(message, f, indent=4)
            print("[INFO] config.json is bijgewerkt met nieuwe gegevens.")

            # Als het subprocess al draait, stop het dan eerst voordat we het herstarten
            if huidig_proces is not None and huidig_proces.poll() is None:
                print("[INFO] Configuratie gewijzigd: subprocess wordt afgesloten...")
                huidig_proces.terminate()
                try:
                    huidig_proces.wait(timeout=3) # Wacht tot het netjes afsluit
                except subprocess.TimeoutExpired:
                    huidig_proces.kill() # Forceer stop als het blijft hangen

            # Start het subprocess op het opgegeven pad
            print(f"[INFO] Start subprocess op: {script_pad}")
            huidig_proces = subprocess.Popen(["python", script_pad])
        else:
            # Zorg dat het proces alsnog draait als het om een andere reden nog niet gestart was
            if huidig_proces is None or huidig_proces.poll() is not None:
                print(f"[INFO] Subprocess was niet actief en wordt gestart: {script_pad}")
                huidig_proces = subprocess.Popen(["python", script_pad])

        connectionState = True

        if connectionState:
            time.sleep(5)

    except json.JSONDecodeError:
        print("Ontvangen data kon niet worden gelezen als JSON.")
    except Exception as e:
        print(f"[ERROR] Er is een fout opgetreden: {e}")
