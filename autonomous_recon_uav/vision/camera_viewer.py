import subprocess

topic = "/recon/camera"

cmd = [
    "gz", "topic",
    "-e",
    "-t", topic
]

print(f"Listening to Gazebo camera topic: {topic}")
print("If image data scrolls, camera stream is working.")
subprocess.run(cmd)
