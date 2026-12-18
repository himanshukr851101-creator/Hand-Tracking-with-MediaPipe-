"""MediaPipe Hands adapter. Keeps MediaPipe-specific code out of the UI."""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import mediapipe as mp


@dataclass(frozen=True)
class TrackedHand:
    landmarks: list[tuple[float, float, float]]
    handedness: str


class HandDetector:
    def __init__(self, max_hands: int = 2, detection_confidence: float = 0.65,
                 tracking_confidence: float = 0.60) -> None:
        if not hasattr(mp, "solutions"):
            raise RuntimeError("This app needs the MediaPipe Solutions API. Use Python 3.10 and mediapipe==0.10.21.")
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False, max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self._draw = mp.solutions.drawing_utils
        self._connections = mp.solutions.hands.HAND_CONNECTIONS

    def process(self, bgr_frame) -> tuple[list[TrackedHand], object]:
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        result = self._hands.process(rgb)
        rgb.flags.writeable = True
        hands: list[TrackedHand] = []
        if result.multi_hand_landmarks:
            for i, hand in enumerate(result.multi_hand_landmarks):
                label = "Right"
                if result.multi_handedness and i < len(result.multi_handedness):
                    label = result.multi_handedness[i].classification[0].label
                points = [(p.x, p.y, p.z) for p in hand.landmark]
                hands.append(TrackedHand(points, label))
                self._draw.draw_landmarks(bgr_frame, hand, self._connections)
        return hands, bgr_frame

    def close(self) -> None:
        self._hands.close()
