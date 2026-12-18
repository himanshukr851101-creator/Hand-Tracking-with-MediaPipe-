"""Raster drawing surface with bounded undo/redo history."""
from __future__ import annotations

import cv2
import numpy as np


class DrawingCanvas:
    def __init__(self, width: int = 960, height: int = 600, history_limit: int = 25) -> None:
        self.width, self.height = width, height
        # A white sheet makes every palette color, including black, visible.
        self.image = np.full((height, width, 3), 255, dtype=np.uint8)
        self.history_limit = history_limit
        self._undo: list[np.ndarray] = []
        self._redo: list[np.ndarray] = []
        self._last_point: tuple[int, int] | None = None

    def _snapshot(self) -> None:
        self._undo.append(self.image.copy())
        if len(self._undo) > self.history_limit:
            self._undo.pop(0)
        self._redo.clear()

    def draw(self, point: tuple[int, int], color: tuple[int, int, int], size: int,
             eraser: bool = False) -> None:
        x = max(0, min(self.width - 1, int(point[0])))
        y = max(0, min(self.height - 1, int(point[1])))
        point = (x, y)
        if self._last_point is None:
            self._snapshot()
            cv2.circle(self.image, point, max(1, size // 2), (255, 255, 255) if eraser else color, -1, cv2.LINE_AA)
        else:
            cv2.line(self.image, self._last_point, point, (255, 255, 255) if eraser else color,
                     max(1, size), cv2.LINE_AA)
        self._last_point = point

    def stop_stroke(self) -> None:
        self._last_point = None

    def clear(self) -> None:
        if np.any(self.image != 255):
            self._snapshot()
            self.image.fill(255)
        self.stop_stroke()

    def undo(self) -> bool:
        if not self._undo:
            return False
        self._redo.append(self.image.copy())
        self.image = self._undo.pop()
        self.stop_stroke()
        return True

    def redo(self) -> bool:
        if not self._redo:
            return False
        self._undo.append(self.image.copy())
        self.image = self._redo.pop()
        self.stop_stroke()
        return True

    def resized(self, width: int, height: int) -> np.ndarray:
        return cv2.resize(self.image, (max(1, width), max(1, height)), interpolation=cv2.INTER_NEAREST)
