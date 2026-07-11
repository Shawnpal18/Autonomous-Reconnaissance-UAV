#!/usr/bin/env python3
"""
Autonomous Reconnaissance Mission Script (Phase 2)
==================================================
Project: Autonomous Recon UAV
Role: Mission flight controller using MAVSDK

This script connects to the PX4 SITL simulation, waits for a valid global position/home position,
generates a lawnmower grid search (grid pattern) relative to the actual home position of the drone,
uploads the mission plan, arms the drone, takes off to a target altitude, and executes the mission.
Upon completing the mission, the drone automatically performs Return-To-Launch (RTL) and lands.

This script operates independently of the ROS2 vision pipeline. The ROS2 YOLO node
continues detecting objects and logging their GPS locations independently.

Usage:
    python3 mission/recon_grid_mission.py [options]
"""

import sys
import math
import asyncio
import argparse
import logging
from mavsdk import System
from mavsdk.mission import MissionItem, MissionPlan

# Configure logging for professional and readable console output
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("ReconMission")

# Earth's equatorial radius in meters (WGS-84)
EARTH_RADIUS_M = 6378137.0


def add_meters_to_gps(lat_home: float, lon_home: float, d_north: float, d_east: float) -> tuple[float, float]:
    """
    Translates a local coordinate offset (North, East in meters) into GPS coordinates (Latitude, Longitude)
    using a flat-earth Equirectangular projection relative to the home/origin position.
    
    This approximation is extremely accurate (within millimeters) for localized flights up to several kilometers.
    
    Mathematical Formulation:
        d_lat = d_north / R
        d_lon = d_east / (R * cos(lat_home))
        lat_new = lat_home + d_lat * (180 / pi)
        lon_new = lon_home + d_lon * (180 / pi)
        
    Args:
        lat_home (float): Home latitude in decimal degrees.
        lon_home (float): Home longitude in decimal degrees.
        d_north (float): Displacement north in meters (can be negative for south).
        d_east (float): Displacement east in meters (can be negative for west).
        
    Returns:
        tuple[float, float]: (new_latitude, new_longitude) in decimal degrees.
    """
    # Convert offsets in meters to offsets in radians
    d_lat_rad = d_north / EARTH_RADIUS_M
    d_lon_rad = d_east / (EARTH_RADIUS_M * math.cos(math.radians(lat_home)))
    
    # Translate radians to degrees and add to home origin coordinates
    lat_new = lat_home + math.degrees(d_lat_rad)
    lon_new = lon_home + math.degrees(d_lon_rad)
    
    return lat_new, lon_new


def generate_lawnmower_grid(length: float, width: float, step: float) -> list[tuple[float, float]]:
    """
    Generates a list of local (North, East) relative coordinates in meters representing
    a lawnmower grid search pattern starting at relative (0.0, 0.0).
    
    The pattern traverses parallel lines in the North-South direction, stepping Eastwards.
    
    Args:
        length (float): Length of the search area (North-South dimension) in meters.
        width (float): Width of the search area (East-West dimension) in meters.
        step (float): Leg/sweep spacing (distance between parallel passes) in meters.
        
    Returns:
        list[tuple[float, float]]: List of (North, East) relative coordinates in meters.
    """
    waypoints = []
    current_east = 0.0
    going_north = True
    
    # Iterate across the width of the grid by the specified step size
    while current_east <= width:
        if going_north:
            waypoints.append((0.0, current_east))
            waypoints.append((length, current_east))
        else:
            waypoints.append((length, current_east))
            waypoints.append((0.0, current_east))
            
        current_east += step
        going_north = not going_north  # Alternate direction for next pass
        
    return waypoints


async def run_mission(args) -> None:
    """
    Orchestrates the autonomous UAV reconnaissance flight mission.
    """
    logger.info("Initializing Reconnaissance Mission Controller...")
    
    # Initialize the MAVSDK System object
    drone = System()
    
    # Connect to the PX4 Autopilot SITL
    logger.info(f"Connecting to PX4 SITL at: {args.address}")
    await drone.connect(system_address=args.address)
    
    # Wait for the connection to establish
    logger.info("Waiting for drone connection...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            logger.info("Drone connection established successfully!")
            break
            
    # Wait for global position and home position lock to ensure GPS reliability
    logger.info("Waiting for global position estimate and home location GPS lock...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            logger.info("GPS global position and home location estimates are OK!")
            break
            
    # Retrieve the actual Home Position from telemetry
    logger.info("Fetching current PX4 home position...")
    home_lat = None
    home_lon = None
    async for home_pos in drone.telemetry.home():
        home_lat = home_pos.latitude_deg
        home_lon = home_pos.longitude_deg
        logger.info(f"PX4 Home Position coordinates: Lat = {home_lat:.6f}, Lon = {home_lon:.6f}, Alt = {home_pos.absolute_altitude_m:.2f} m AMSL")
        break
        
    if home_lat is None or home_lon is None:
        logger.error("Failed to retrieve valid home position. Aborting mission.")
        return

    # Generate the relative lawnmower waypoints in meters
    local_waypoints = generate_lawnmower_grid(args.length, args.width, args.step)
    logger.info(f"Generated {len(local_waypoints)} local grid offsets:")
    for i, pt in enumerate(local_waypoints):
         logger.info(f"  Waypoint {i+1}: North = {pt[0]:.1f} m, East = {pt[1]:.1f} m")

    # Convert relative local waypoints into global GPS coordinates
    mission_items = []
    for pt in local_waypoints:
        lat, lon = add_meters_to_gps(home_lat, home_lon, pt[0], pt[1])
        
        # Build the MAVSDK MissionItem for each waypoint
        item = MissionItem(
            latitude_deg=lat,
            longitude_deg=lon,
            relative_altitude_m=args.altitude,
            speed_m_s=args.speed,
            is_fly_through=True,                 # Do not stop at waypoint, maintain continuous smooth flight
            gimbal_pitch_deg=float('nan'),       # Let PX4 handle gimbal default or nan for ignored
            gimbal_yaw_deg=float('nan'),         # Ignored gimbal yaw control
            camera_action=MissionItem.CameraAction.NONE,
            loiter_time_s=0.0,
            camera_photo_interval_s=0.0,
            acceptance_radius_m=1.5,             # 1.5 meters acceptance radius for waypoint arrival
            yaw_deg=float('nan'),                # Let drone align to path automatically
            camera_photo_distance_m=0.0,
            vehicle_action=MissionItem.VehicleAction.NONE
        )
        mission_items.append(item)
        
    # Assemble the final mission plan
    mission_plan = MissionPlan(mission_items)
    
    # Clear any active mission from the drone's memory before upload
    logger.info("Clearing any existing mission on the drone...")
    await drone.mission.clear_mission()
    
    # Upload the newly generated grid mission plan
    logger.info(f"Uploading lawnmower grid mission containing {len(mission_items)} waypoints...")
    await drone.mission.upload_mission(mission_plan)
    logger.info("Mission plan successfully uploaded.")

    # Configure drone to Return to Launch (RTL) after completing the mission
    logger.info("Setting action 'Return to Launch (RTL)' upon mission completion...")
    await drone.mission.set_return_to_launch_after_mission(True)

    # Arm the drone
    logger.info("Arming motors...")
    try:
        await drone.action.arm()
        logger.info("Motors armed successfully.")
    except Exception as e:
        logger.error(f"Failed to arm drone: {e}. Aborting mission.")
        return

    # Set takeoff altitude and execute takeoff
    logger.info(f"Configuring takeoff altitude to {args.altitude:.1f} meters...")
    await drone.action.set_takeoff_altitude(args.altitude)
    
    logger.info("Taking off...")
    try:
        await drone.action.takeoff()
    except Exception as e:
        logger.error(f"Takeoff command failed: {e}. Aborting mission.")
        return

    # Monitor takeoff altitude progress with a fixed wait of 9 seconds
    logger.info("Climbing to takeoff altitude (waiting 9 seconds)...")
    
    async def log_altitude():
        import time
        try:
            last_log_time = 0.0
            async for pos in drone.telemetry.position():
                current_time = time.time()
                if current_time - last_log_time >= 1.0:
                    logger.info(f"  Current Relative Altitude: {pos.relative_altitude_m:.2f} m")
                    last_log_time = current_time
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.warning(f"Error logging altitude: {e}")

    # Start the altitude logger task in the background
    log_task = asyncio.create_task(log_altitude())
    
    # Wait a fixed 9.0 seconds for takeoff climb
    await asyncio.sleep(9.0)
    
    # Cancel the logger task cleanly
    log_task.cancel()
    try:
        await log_task
    except Exception:
        pass
    
    logger.info("Takeoff wait complete. Proceeding to grid mission...")

    # Start the mission execution
    logger.info("Starting autonomous grid search mission execution...")
    try:
        await drone.mission.start_mission()
        logger.info("Grid mission started. Drone is on route.")
    except Exception as e:
        logger.error(f"Failed to start mission: {e}. Aborting mission.")
        return

    # Wait a brief moment for PX4 to update the mission progress state and transition modes
    await asyncio.sleep(2.0)

    # Monitor mission progress until finish
    mission_started_tracking = False
    async for progress in drone.mission.mission_progress():
        # Filter out stale completed reports at the very beginning of connection
        if progress.current == progress.total and not mission_started_tracking:
            logger.debug("Ignoring initial stale completed progress report.")
            continue
            
        mission_started_tracking = True
        
        # Display progress. MAVSDK current is 0-based, so current + 1 represents the active waypoint.
        # When current equals total, the mission is finished.
        if progress.current < progress.total:
            logger.info(f"Mission Progress: Flying to Waypoint {progress.current + 1} of {progress.total}")
        else:
            logger.info(f"Mission Progress: {progress.current} of {progress.total} (Finished)")
            
        if progress.current == progress.total:
            logger.info("All grid search waypoints reached!")
            break
            
    # Verify mission is finished
    is_finished = await drone.mission.is_mission_finished()
    if is_finished:
        logger.info("Mission plugin reports: Finished.")
    
    # Wait for the drone to execute Return To Launch and land
    logger.info("Initiating Return To Launch (RTL)...")
    try:
        await drone.action.return_to_launch()
    except Exception as e:
        logger.warning(f"RTL command error or already active: {e}")

    logger.info("Waiting for drone to land and disarm...")
    async for is_armed in drone.telemetry.armed():
        if not is_armed:
            logger.info("Drone successfully landed and disarmed. Mission completed successfully!")
            break
        await asyncio.sleep(1.0)


def main():
    """
    Main entry point for parsing command line arguments and running the async mission.
    """
    parser = argparse.ArgumentParser(
        description="Autonomous Reconnaissance Grid Mission controller using MAVSDK.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--address",
        type=str,
        default="udp://:14540",
        help="MAVLink connection system address (e.g., udp://:14540 for SITL)."
    )
    parser.add_argument(
        "--length",
        type=float,
        default=30.0,
        help="Length of the search area (North-South) in meters."
    )
    parser.add_argument(
        "--width",
        type=float,
        default=20.0,
        help="Width of the search area (East-West) in meters."
    )
    parser.add_argument(
        "--step",
        type=float,
        default=10.0,
        help="Row spacing (step width between parallel passes) in meters."
    )
    parser.add_argument(
        "--altitude",
        type=float,
        default=10.0,
        help="Flight and takeoff altitude in meters (relative)."
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=2.0,
        help="Target flight speed in meters per second."
    )
    
    args = parser.parse_args()

    # Run the main asynchronous loop
    try:
        asyncio.run(run_mission(args))
    except KeyboardInterrupt:
        logger.info("Mission interrupted by operator. Terminating safely...")
    except Exception as e:
        logger.critical(f"Unhandled mission failure: {e}", exc_info=True)


if __name__ == "__main__":
    main()
