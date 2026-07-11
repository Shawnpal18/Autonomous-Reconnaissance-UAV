from .ros2_module import ROS2Module
from .camera_module import CameraModule
from .waypoint_module import WaypointModule
from .yolo_module import YOLOModule
from .flight_logs_module import FlightLogsModule

def get_modules(config):
    """
    Returns a list of all instantiated modules available to the launcher.
    """
    return [
        ROS2Module(config),
        CameraModule(config),
        WaypointModule(config),
        YOLOModule(config),
        FlightLogsModule(config)
    ]
