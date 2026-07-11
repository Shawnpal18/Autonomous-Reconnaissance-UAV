import cv2
from pathlib import Path
from ultralytics import YOLO

VIDEO_PATH = str(Path.home() / "autonomous_recon_uav" / "vision" / "test_video.mp4")
OUTPUT_PATH = str(Path.home() / "autonomous_recon_uav" / "vision" / "yolo_output.mp4")

import torch

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print(f"Running YOLO on: {DEVICE}")

model = YOLO("yolov8m.pt")
model.to(DEVICE)

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    raise RuntimeError(f"Could not open video: {VIDEO_PATH}")

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

writer = cv2.VideoWriter(
    OUTPUT_PATH,
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(
        frame,
        device=DEVICE,
        conf=0.50,
        iou=0.45,
        verbose=False
    )
    annotated = results[0].plot(
        labels=True,
        boxes=True,
        conf=True,
        line_width=2,
        font_size=0.8
    )

    cv2.imshow("YOLO Video Detection", annotated)
    writer.write(annotated)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
writer.release()
cv2.destroyAllWindows()

print(f"Saved output video to: {OUTPUT_PATH}")