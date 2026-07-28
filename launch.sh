#!/bin/bash
# Launcher script for Linux / macOS

echo "========================================="
echo "   Geestu-Pic - Dataset Prep Tool"
echo "========================================="

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 n'est pas installé. Veuillez installer Python 3."
    exit 1
fi

# Create virtualenv if needed
if [ ! -d ".venv" ]; then
    echo "[INFO] Création de l'environnement virtuel (.venv)..."
    python3 -m venv .venv
fi

# Activate virtualenv
source .venv/bin/activate

# Install dependencies
echo "[INFO] Vérification et installation des dépendances..."
pip install --quiet -r requirements.txt

# Run application
echo "[INFO] Lancement de l'application..."
python app.py
