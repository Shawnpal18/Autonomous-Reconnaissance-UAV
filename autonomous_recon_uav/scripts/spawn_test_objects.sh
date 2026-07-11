#!/bin/bash

# This script spawns local textured billboard objects dynamically into a running Gazebo world.
# Usage: ./spawn_test_objects.sh [world_name] (default is 'default')

WORLD_NAME=${1:-default}
echo "========================================================="
echo "   RECON F450 - DYNAMIC MODEL SPAWNER (Gazebo Sim)"
echo "========================================================="
echo "Targeting Gazebo world: '$WORLD_NAME'..."

names=(
  "suv"
  "pickup"
  "hatchback"
  "walking_person"
  "casual_female"
)

textures=(
  "/home/darkwayne5566/autonomous_recon_uav/assets/texture/suv_texture.png"
  "/home/darkwayne5566/autonomous_recon_uav/assets/texture/suv_texture.png"
  "/home/darkwayne5566/autonomous_recon_uav/assets/texture/car_texture.png"
  "/home/darkwayne5566/autonomous_recon_uav/assets/texture/person_texture.png"
  "/home/darkwayne5566/autonomous_recon_uav/assets/texture/person_texture.png"
)

sizes=(
  "4.0 0.05 2.0"
  "4.0 0.05 2.0"
  "3.5 0.05 1.7"
  "0.05 1.0 2.0"
  "0.05 1.0 2.0"
)

poses=(
  "8.0 2.0 1.0 0 0 3.14"
  "12.0 -2.0 1.0 0 0 0"
  "15.0 0.0 0.85 0 0 1.57"
  "6.0 -1.0 1.0 0 0 3.14"
  "5.0 1.0 1.0 0 0 3.14"
)

# Spawn each model via Gazebo entity factory service
for i in "${!names[@]}"; do
  name="${names[$i]}"
  texture="${textures[$i]}"
  size="${sizes[$i]}"
  pose="${poses[$i]}"
  
  echo "[Spawn] Requesting $name at pose: $pose..."
  
  sdf_req="<sdf version=\"1.9\">
    <model name=\"$name\">
      <static>true</static>
      <pose>$pose</pose>
      <link name=\"link\">
        <collision name=\"collision\">
          <geometry>
            <box>
              <size>$size</size>
            </box>
          </geometry>
        </collision>
        <visual name=\"visual\">
          <geometry>
            <box>
              <size>$size</size>
            </box>
          </geometry>
          <material>
            <diffuse>1 1 1 1</diffuse>
            <specular>0.4 0.4 0.4 1</specular>
            <pbr>
              <metal>
                <albedo_map>$texture</albedo_map>
              </metal>
            </pbr>
          </material>
        </visual>
      </link>
    </model>
  </sdf>"
  
  # Remove newlines and compress spaces for the command
  sdf_compressed=$(echo "$sdf_req" | tr -d '\n' | sed 's/  */ /g')
  
  gz service -s /world/"$WORLD_NAME"/create \
    --reqtype gz.msgs.EntityFactory \
    --reptype gz.msgs.Boolean \
    --timeout 3000 \
    --req "sdf: '$sdf_compressed'"
  
  if [ $? -eq 0 ]; then
    echo "[Success] Spawn request sent for $name"
  else
    echo "[Error] Failed to send spawn request for $name"
  fi
  sleep 0.5
done

echo "Done spawning test objects."
