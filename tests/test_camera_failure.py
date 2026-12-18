"""Camera startup failure should produce an actionable error and release the handle."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QSignalSpy

import camera_manager
from camera_manager import CameraWorker

APP = QApplication.instance() or QApplication([])


def test_unavailable_camera_reports_error_and_releases(monkeypatch):
    released = []

    class UnavailableCamera:
        def isOpened(self):
            return False

        def release(self):
            released.append(True)

    monkeypatch.setattr(camera_manager.cv2, "VideoCapture", lambda *args: UnavailableCamera())
    worker = CameraWorker(camera_index=88)
    errors = QSignalSpy(worker.camera_error)
    worker.start()
    worker.wait(2000)
    APP.processEvents()
    assert errors.count() == 1
    assert "Camera unavailable" in errors.at(0)[0]
    assert released
    assert APP is not None
