#!/bin/bash

# Resolve directory of this script (autonomous_recon_uav/scripts/)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( dirname "$SCRIPT_DIR" )"

echo "========================================================="
echo "   RECON CONTROL STATION (RCS) - YOLO DETECTION TEST"
echo "========================================================="
echo "[Env] Setting PX4_GZ_WORLD=yolo_test"
export PX4_GZ_WORLD=yolo_test

# Make sure the world file is in PX4-Autopilot/Tools/simulation/gz/worlds/
PX4_DIR="/home/darkwayne5566/PX4-Autopilot"
WORLD_SRC="$PROJECT_ROOT/worlds/yolo_test.sdf"
WORLD_DST="$PX4_DIR/Tools/simulation/gz/worlds/yolo_test.sdf"

if [ -f "$WORLD_SRC" ]; then
    if [ -d "$PX4_DIR" ]; then
        echo "[Setup] Synchronizing yolo_test.sdf world to PX4..."
        cp "$WORLD_SRC" "$WORLD_DST"
    else
        echo "[Warning] PX4 directory not found at $PX4_DIR. Make sure to copy the world file manually."
    fi
else
    echo "[Error] Source world file not found at $WORLD_SRC"
fi

# Execute the launch dashboard script
echo "[Run] Starting launcher dashboard..."
exec "$PROJECT_ROOT/scripts/launch_dashboard.sh" "$@"
