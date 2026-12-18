"""Color definitions and save helper shared by the application."""
from pathlib import Path

import cv2
import numpy as np

PALETTE = {
    "Red": (40, 65, 245), "Blue": (245, 120, 45), "Green": (80, 210, 90),
    "Yellow": (45, 220, 245), "White": (255, 255, 255), "Black": (0, 0, 0),
    "Purple": (200, 80, 190), "Orange": (30, 145, 255),
}


def save_canvas(image: np.ndarray, destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        path = path.with_suffix(".png")
    if not cv2.imwrite(str(path), image):
        raise OSError(f"Could not save drawing to {path}")
    return path
