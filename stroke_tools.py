"""Smart stroke cleanup and drawing-session replay export helpers."""
from __future__ import annotations

from math import hypot, pi
from pathlib import Path

import cv2
import numpy as np


def _distance(a, b) -> float:
    return hypot(a[0] - b[0], a[1] - b[1])


def _rdp(points: list[tuple[float, float]], epsilon: float) -> list[tuple[float, float]]:
    """Ramer-Douglas-Peucker simplification for noisy gesture paths."""
    if len(points) < 3:
        return points[:]
    start, end = np.asarray(points[0]), np.asarray(points[-1])
    segment = end - start
    length = float(np.linalg.norm(segment))
    if length == 0:
        distances = [float(np.linalg.norm(np.asarray(p) - start)) for p in points[1:-1]]
    else:
        distances = [abs(float(np.cross(segment, np.asarray(p) - start))) / length for p in points[1:-1]]
    if not distances or max(distances) <= epsilon:
        return [points[0], points[-1]]
    index = distances.index(max(distances)) + 1
    return _rdp(points[:index + 1], epsilon)[:-1] + _rdp(points[index:], epsilon)


def fit_smart_shape(points: list[tuple[float, float]]) -> tuple[str, list[tuple[float, float]]] | None:
    """Return a cleaned circle, rectangle, or straight line for a confident fit."""
    if len(points) < 10:
        return None
    pts = [(float(x), float(y)) for x, y in points]
    min_x, max_x = min(p[0] for p in pts), max(p[0] for p in pts)
    min_y, max_y = min(p[1] for p in pts), max(p[1] for p in pts)
    width, height = max_x - min_x, max_y - min_y
    diagonal = hypot(width, height)
    if diagonal < 34:
        return None
    closed = _distance(pts[0], pts[-1]) < diagonal * 0.24

    if closed and width > 0 and height > 0 and 0.68 <= width / height <= 1.47:
        center = ((min_x + max_x) / 2, (min_y + max_y) / 2)
        radii = np.asarray([_distance(p, center) for p in pts])
        mean_radius = float(radii.mean())
        polygon = np.asarray(pts, dtype=np.float64)
        area = abs(float(np.dot(polygon[:, 0], np.roll(polygon[:, 1], 1)) -
                           np.dot(polygon[:, 1], np.roll(polygon[:, 0], 1)))) / 2
        perimeter = sum(_distance(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))
        circularity = 4 * pi * area / max(perimeter * perimeter, 1.0)
        if mean_radius > 0 and float(radii.std() / mean_radius) < 0.20 and circularity > 0.84:
            circle = [(center[0] + mean_radius * np.cos(t), center[1] + mean_radius * np.sin(t))
                      for t in np.linspace(0, 2 * pi, 65)]
            return "Circle", circle

    if closed:
        simple = _rdp(pts, max(5.0, diagonal * 0.055))
        # A rectangle normally reduces to four corners; tolerate an extra noisy corner.
        if 4 <= len(simple) <= 6 and width / max(height, 1) < 3.0 and height / max(width, 1) < 3.0:
            corners = [(min_x, min_y), (max_x, min_y), (max_x, max_y), (min_x, max_y), (min_x, min_y)]
            return "Rectangle", corners

    if not closed:
        start, end = np.asarray(pts[0]), np.asarray(pts[-1])
        segment = end - start
        length = float(np.linalg.norm(segment))
        if length > 40:
            if length == 0:
                deviations = []
            else:
                deviations = [abs(float(np.cross(segment, np.asarray(p) - start))) / length for p in pts[1:-1]]
            if deviations and max(deviations) < max(5.0, length * 0.035):
                return "Line", [(float(start[0]), float(start[1])), (float(end[0]), float(end[1]))]
    return None


def export_replay(actions: list[dict], destination: str | Path, width: int = 960,
                  height: int = 600, fps: int = 24) -> Path:
    """Write the recorded strokes and clear actions to an MP4 replay."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() != ".mp4":
        path = path.with_suffix(".mp4")
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not writer.isOpened():
        raise OSError("MP4 export is unavailable on this computer (video encoder could not start).")
    canvas = np.full((height, width, 3), 255, np.uint8)
    try:
        for action in actions:
            if action.get("type") == "clear":
                canvas.fill(255)
                for _ in range(6):
                    writer.write(canvas)
                continue
            points = action.get("points", [])
            color = tuple(action.get("color", (0, 0, 0)))
            size = max(1, int(action.get("size", 8)))
            ink = (255, 255, 255) if action.get("eraser", False) else color
            previous = None
            for x, y in points:
                current = (max(0, min(width - 1, int(x))), max(0, min(height - 1, int(y))))
                if previous is None:
                    cv2.circle(canvas, current, max(1, size // 2), ink, -1, cv2.LINE_AA)
                else:
                    cv2.line(canvas, previous, current, ink, size, cv2.LINE_AA)
                writer.write(canvas)
                previous = current
        for _ in range(fps):
            writer.write(canvas)
    finally:
        writer.release()
    if not path.exists() or path.stat().st_size == 0:
        raise OSError(f"Could not write replay video to {path}")
    return path
