"""
Utility functions for the AI Video Studio Streamlit app.
Handles saving generated AI images and videos from the Gemini API to the local filesystem.
"""
import os
import time
from PIL import Image

def save_image(img: Image.Image, block_id: int) -> str:
    """Saves a generated image to the disk."""
    os.makedirs("images", exist_ok=True)
    filename = f"images/generated_{int(time.time())}_{block_id}.png"
    img.save(filename)
    return filename

def save_video(video_bytes: bytes, is_edit: bool = False) -> str:
    """Saves a generated video to the disk."""
    os.makedirs("videos", exist_ok=True)
    prefix = "video_edit" if is_edit else "video"
    filename = f"videos/{prefix}_{int(time.time())}.mp4"
    with open(filename, "wb") as f:
        f.write(video_bytes)
    return filename
