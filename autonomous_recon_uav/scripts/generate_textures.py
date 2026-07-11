import os
from PIL import Image, ImageDraw

def create_person_texture(path):
    # 256x512 canvas, yellow background
    img = Image.new('RGB', (256, 512), color=(255, 220, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw standing person silhouette in black
    # Head
    draw.ellipse([98, 50, 158, 110], fill=(0, 0, 0))
    # Neck
    draw.rectangle([118, 110, 138, 130], fill=(0, 0, 0))
    # Torso
    draw.rectangle([80, 130, 176, 320], fill=(0, 0, 0))
    # Left Arm
    draw.rectangle([50, 130, 75, 280], fill=(0, 0, 0))
    # Right Arm
    draw.rectangle([181, 130, 206, 280], fill=(0, 0, 0))
    # Left Leg
    draw.rectangle([88, 320, 120, 480], fill=(0, 0, 0))
    # Right Leg
    draw.rectangle([136, 320, 168, 480], fill=(0, 0, 0))
    
    img.save(path)
    print(f"Saved person texture to {path}")

def create_car_texture(path):
    # 512x256 canvas, yellow background
    img = Image.new('RGB', (512, 256), color=(255, 220, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw side-view sedan car silhouette in black
    # Main Body
    draw.rectangle([60, 120, 452, 190], fill=(0, 0, 0))
    # Cabin / Roof
    cabin_points = [(150, 70), (320, 70), (390, 120), (100, 120)]
    draw.polygon(cabin_points, fill=(0, 0, 0))
    # Front Wheel
    draw.ellipse([110, 160, 170, 220], fill=(0, 0, 0))
    # Back Wheel
    draw.ellipse([340, 160, 400, 220], fill=(0, 0, 0))
    # Inner Wheel Hubs (for detail)
    draw.ellipse([130, 180, 150, 200], fill=(255, 220, 0))
    draw.ellipse([360, 180, 380, 200], fill=(255, 220, 0))
    
    img.save(path)
    print(f"Saved car texture to {path}")

def create_suv_texture(path):
    # 512x256 canvas, yellow background
    img = Image.new('RGB', (512, 256), color=(255, 220, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw side-view SUV/Truck silhouette in black
    # Main Body (boxier than sedan)
    draw.rectangle([60, 110, 452, 190], fill=(0, 0, 0))
    # Cabin (squared back SUV shape)
    cabin_points = [(120, 60), (380, 60), (410, 110), (90, 110)]
    draw.polygon(cabin_points, fill=(0, 0, 0))
    # Front Wheel
    draw.ellipse([110, 160, 170, 220], fill=(0, 0, 0))
    # Back Wheel
    draw.ellipse([340, 160, 400, 220], fill=(0, 0, 0))
    # Inner Wheel Hubs
    draw.ellipse([130, 180, 150, 200], fill=(255, 220, 0))
    draw.ellipse([360, 180, 380, 200], fill=(255, 220, 0))
    
    img.save(path)
    print(f"Saved SUV texture to {path}")

if __name__ == '__main__':
    output_dir = '/home/darkwayne5566/autonomous_recon_uav/assets/texture'
    os.makedirs(output_dir, exist_ok=True)
    
    create_person_texture(os.path.join(output_dir, 'person_texture.png'))
    create_car_texture(os.path.join(output_dir, 'car_texture.png'))
    create_suv_texture(os.path.join(output_dir, 'suv_texture.png'))
