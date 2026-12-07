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
sock.settimeout(1.0)  # Timeout van 1 seconde zodat de loop regelmatig processen kan controleren

print("Slave luistert naar master broadcasts...")
processes = [None, None, None, None]
current_run_folder = None

def start_all_processes(run_folder):
    """Start 4 gelijktijdige subprocessen op basis van de run_folder."""
    global processes
    script_pad = "../" + run_folder + "/claudeSlaveCode.py"
    
    # Sluit eerst eventuele oude/actieve processen netjes af
    stop_all_processes()
    
    print(f"[INFO] Start 4 gelijktijdige subprocessen op: {script_pad}")
    for i in range(4):
        try:
            # Optioneel: je kunt hier achter ["python", script_pad] eventueel een argument (zoals str(i)) meegeven 
            # als je wilt dat elk proces weet welke ID het heeft.
            p = subprocess.Popen(["python", script_pad])
            processes[i] = p
        except Exception as e:
            print(f"[ERROR] Kon subprocess {i} niet starten: {e}")

def stop_all_processes():
    """Sluit alle actieve subprocessen netjes af."""
    global processes
    for i in range(len(processes)):
        if processes[i] is not None and processes[i].poll() is None:
            print(f"[INFO] Subprocess {i} wordt afgesloten...")
            processes[i].terminate()
            try:
                processes[i].wait(timeout=3)
            except subprocess.TimeoutExpired:
                processes[i].kill()
        processes[i] = None

while True:
    try:
        # Probeer een UDP-bericht te ontvangen (met 1 seconde timeout)
        try:
            data, addr = sock.recvfrom(1024)
            message = json.loads(data.decode('utf-8'))
            print(f"[RECEIVED] From {addr}: {message}")

            filename = "config.json"
            bestaat_al = os.path.exists(filename)
            heeft_veranderingen = True

            if bestaat_al:
                try:
                    with open(filename, "r") as f:
                        oude_data = json.load(f)
                    if oude_data == message:
                        heeft_veranderingen = False
                except (json.JSONDecodeError, IOError):
                    pass

            run_folder = message.get("run_folder")
            current_run_folder = run_folder

            if heeft_veranderingen:
                with open(filename, "w") as f:
                    json.dump(message, f, indent=4)
                print("[INFO] config.json is bijgewerkt met nieuwe gegevens.")
                # Herstart alle 4 de processen bij nieuwe configuratie
                start_all_processes(run_folder)
            else:
                # Als er geen veranderingen zijn, maar er draait nog niets, start ze dan alsnog
                if all(p is None or p.poll() is not None for p in processes):
                    print(f"[INFO] Subprocessen waren niet actief en worden gestart.")
                    start_all_processes(run_folder)

        except socket.timeout:
            # Geen bericht ontvangen binnen de seconde (dit is normaal, we gaan door om processen te controleren)
            pass

        time.sleep(1)

    except json.JSONDecodeError:
        print("Ontvangen data kon niet worden gelezen als JSON.")
    except Exception as e:
        print(f"[ERROR] Er is een fout opgetreden: {e}")
