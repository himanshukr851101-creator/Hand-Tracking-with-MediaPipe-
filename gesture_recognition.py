"""Landmark-based gesture classification, independent of camera and GUI."""
from __future__ import annotations

from math import hypot
from typing import Sequence

Point = Sequence[float]


def distance(a: Point, b: Point) -> float:
    return hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1]))


def finger_states(landmarks: Sequence[Point], handedness: str = "Right") -> tuple[bool, bool, bool, bool, bool]:
    """Return thumb, index, middle, ring, pinky extended states for normalized points."""
    if len(landmarks) < 21:
        raise ValueError("Expected all 21 hand landmarks")
    # In a mirrored preview, thumb tip is lateral to its IP joint when extended.
    thumb_extended = distance(landmarks[4], landmarks[5]) > distance(landmarks[3], landmarks[5]) * 1.2
    fingers = tuple(float(landmarks[tip][1]) < float(landmarks[pip][1]) - 0.015
                    for tip, pip in ((8, 6), (12, 10), (16, 14), (20, 18)))
    return (thumb_extended, *fingers)


def raised_finger_count(landmarks: Sequence[Point], handedness: str = "Right") -> int:
    return sum(finger_states(landmarks, handedness))


def is_drawing_pose(landmarks: Sequence[Point]) -> bool:
    """A tolerant pen pose: index is extended and middle is not clearly extended.

    The extra margin is deliberate: tiny landmark jitter should not lift the pen
    halfway through a letter. Two-finger selection still remains a separate pose.
    """
    if len(landmarks) < 21:
        return False
    index_extended = float(landmarks[8][1]) < float(landmarks[6][1]) + 0.025
    middle_extended = float(landmarks[12][1]) < float(landmarks[10][1]) - 0.035
    return index_extended and not middle_extended


def classify_gesture(landmarks: Sequence[Point], handedness: str = "Right") -> str:
    """Classify common poses; pinch uses thumb-index distance, not finger count."""
    if len(landmarks) < 21:
        return "No hand"
    states = finger_states(landmarks, handedness)
    thumb, index, middle, ring, pinky = states
    if distance(landmarks[4], landmarks[8]) < 0.055:
        return "Pinch Gesture"
    # Thumb points up when its tip is above its MCP and the other fingers are folded.
    if thumb and not any((index, middle, ring, pinky)) and landmarks[4][1] < landmarks[3][1] - 0.04:
        return "Thumbs Up"
    if index and middle and not ring and not pinky:
        return "Victory Sign"
    if index and middle and ring and not pinky:
        return "Three Fingers"
    if index and not middle and not ring and not pinky:
        return "Pointing Finger"
    if all(states):
        return "Open Palm"
    if not any(states):
        return "Closed Fist"
    return "Partial Hand"
