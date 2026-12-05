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

