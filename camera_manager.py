"""Background camera capture and MediaPipe processing using a Qt worker thread."""
from __future__ import annotations

import time
import os

import cv2
from PySide6.QtCore import QThread, Signal

from hand_detector import HandDetector


class CameraWorker(QThread):
    frame_ready = Signal(object, object, float, str)
    camera_error = Signal(str)

    def __init__(self, camera_index: int = 0, parent=None) -> None:
        super().__init__(parent)
        self.camera_index = camera_index
        self._running = True

    def run(self) -> None:
        backend = cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY
        camera = cv2.VideoCapture(self.camera_index, backend)
        if not camera.isOpened():
            camera.release()
            self.camera_error.emit("Camera unavailable. Check that it is connected and not in use by another app.")
            return
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        detector = None
        try:
            detector = HandDetector()
            last = time.perf_counter()
            while self._running:
                ok, frame = camera.read()
                if not ok:
                    self.camera_error.emit("Camera stopped returning frames.")
                    break
                frame = cv2.flip(frame, 1)
                hands, annotated = detector.process(frame)
                now = time.perf_counter()
                fps = 1.0 / max(now - last, 1e-6)
                last = now
                self.frame_ready.emit(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), hands, fps, "Connected")
        except Exception as exc:
            self.camera_error.emit(f"Could not start hand tracking: {exc}")
        finally:
            if detector is not None:
                detector.close()
            camera.release()

    def stop(self) -> None:
        self._running = False
        self.wait(2500)
