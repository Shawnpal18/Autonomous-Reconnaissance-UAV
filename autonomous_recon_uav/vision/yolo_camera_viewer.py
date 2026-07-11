import csv
import torch
import time
from datetime import datetime
from pathlib import Path

import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from sensor_msgs.msg import NavSatFix
from cv_bridge import CvBridge
from ultralytics import YOLO
DEBUG_SAVE_EVERY_5_SECONDS = False
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Running YOLO on: {DEVICE}")


class YOLOCameraViewer(Node):
    def __init__(self):
        super().__init__("recon_yolo_camera_viewer")

        self.bridge = CvBridge()
        self.model = YOLO("yolov8m.pt")
        self.model.to(DEVICE)

        self.base_dir = Path.home() / "autonomous_recon_uav" / "vision" / "detections"
        self.image_dir = self.base_dir / "images"
        self.log_file = self.base_dir / "detections_log.csv"

        self.image_dir.mkdir(parents=True, exist_ok=True)
        self._init_log_file()

        self.prev_time = time.time()
        self.fps = 0.0
        self.latitude = None
        self.longitude = None
        self.altitude = None
        self.last_save_time = 0.0
        self.save_interval = 2.0

        self.target_classes = {
            "person", "car", "truck", "bus", "motorcycle", "bicycle",
            "traffic light", "stop sign"
        }

        self.subscription = self.create_subscription(
            Image,
            "/recon/camera",
            self.image_callback,
            10
        )
        self.gps_subscription = self.create_subscription(
            NavSatFix,
            "/recon/gps",
            self.gps_callback,
            10
        )

        self.get_logger().info("Recon F450 YOLO reconnaissance viewer started.")

    def _init_log_file(self):
        if not self.log_file.exists():
            with open(self.log_file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "latitude", "longitude", "altitude_m", "class", "confidence", "image_file"])

    def gps_callback(self, msg):
        print(f"[DEBUG] gps_callback called: lat={msg.latitude}, lon={msg.longitude}, alt={msg.altitude}")
        self.latitude = msg.latitude
        self.longitude = msg.longitude
        self.altitude = msg.altitude

    def image_callback(self, msg):
        print("[DEBUG] image_callback called")
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        results = self.model(
            frame,
            device=DEVICE,
            conf=0.50,
            iou=0.45,
            verbose=False
        )
        result = results[0]

        annotated = result.plot()

        detections = []
        print(f"[DEBUG] YOLO boxes: {len(result.boxes)}")
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            name = self.model.names[cls_id]
            print(f"[DEBUG] Detected class: {name}, confidence: {conf:.2f}")

            if name in self.target_classes and conf >= 0.50:
                detections.append((name, conf))

        now = time.time()
        dt = now - self.prev_time
        self.prev_time = now
        if dt > 0:
            self.fps = 1.0 / dt
        print(f"[DEBUG] FPS: {self.fps:.1f}")

        # Check save conditions
        save_triggered = False
        if detections and (now - self.last_save_time) >= self.save_interval:
            save_triggered = True
        elif DEBUG_SAVE_EVERY_5_SECONDS and (now - self.last_save_time) >= 5.0:
            save_triggered = True

        if save_triggered:
            self.last_save_time = now
            save_list = detections if detections else [("debug_no_target", 0.0)]
            print(f"[DEBUG] save_detection called with: {save_list}")
            self.save_detection(annotated, save_list)

        cv2.putText(
            annotated,
            f"Recon F450 | FPS: {self.fps:.1f} | Targets: {len(detections)}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
            cv2.LINE_AA
        )

        cv2.imshow("Recon F450 YOLO Reconnaissance", annotated)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            rclpy.shutdown()

    def save_detection(self, image, detections):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_name = f"detection_{timestamp}.jpg"
        image_path = self.image_dir / image_name

        success = cv2.imwrite(str(image_path), image)
        print(f"[DEBUG] cv2.imwrite returned {success} for path {image_path}")

        try:
            with open(self.log_file, "a", newline="") as f:
                writer = csv.writer(f)
                for name, conf in detections:
                    writer.writerow([
                        datetime.now().isoformat(timespec="seconds"),
                        self.latitude,
                        self.longitude,
                        self.altitude,
                        name,
                        f"{conf:.2f}",
                        image_name
                    ])
            print(f"[DEBUG] Successfully wrote log entry to {self.log_file}")
        except Exception as e:
            print(f"[DEBUG] Failed to write log entry: {e}")

        self.get_logger().info(f"Detection saved: {image_name}")


def main():
    rclpy.init()
    node = YOLOCameraViewer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()