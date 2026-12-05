#!/bin/bash
#na het clonen van de juiste repo

# Controleer of het script als root wordt uitgevoerd
if [ "$EUID" -ne 0 ]; then
  echo "Fout: Voer dit script uit met sudo (bijv. sudo ./install.sh)"
  exit 1
fi

python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Verwijs direct naar de Python binary in de venv
PYTHON_BIN="$REPO_DIR/venv/bin/python"
SERVICE_FILE_TARGET="/etc/systemd/system/slave-control.service"

# Controleer of de venv en python binary wel bestaan
if [ ! -f "$PYTHON_BIN" ]; then
  echo "Fout: Kan de python binary in de venv niet vinden op: $PYTHON_BIN"
  echo "Zorg ervoor dat de venv is aangemaakt in je repo op '$REPO_DIR/venv'."
  exit 1
fi

echo "Repository gevonden op: $REPO_DIR"
echo "Genereren van systemd service met venv python..."

# Genereer het service-bestand
cat << EOF > "$SERVICE_FILE_TARGET"
[Unit]
Description=Slave Control UDP Listener Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$REPO_DIR/aansturing
ExecStart=$PYTHON_BIN $REPO_DIR/aansturing/slaveControl.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Systemd acties uitvoeren
systemctl daemon-reload
systemctl enable slave-control.service
systemctl start slave-control.service

echo "Klaar! De service draait nu met je venv Python-omgeving."