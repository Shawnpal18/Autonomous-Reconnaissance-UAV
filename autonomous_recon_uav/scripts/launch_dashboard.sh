#!/bin/bash

# Resolve directory of this script (autonomous_recon_uav/scripts/)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( dirname "$SCRIPT_DIR" )"

echo "========================================================"
echo "   RECON CONTROL STATION (RCS) v1.0 - PORTFOLIO LAUNCH"
echo "========================================================"

# Check and install python dependencies if missing
python3 -c "import PyQt6" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[Env] PyQt6 not found. Installing via pip..."
    pip3 install PyQt6 --user
fi

python3 -c "import psutil" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[Env] psutil not found. Installing via pip..."
    pip3 install psutil --user
fi

# Execute Python app
echo "[Run] Starting Recon Control Station..."
python3 "$PROJECT_ROOT/launcher/main.py" "$@"
