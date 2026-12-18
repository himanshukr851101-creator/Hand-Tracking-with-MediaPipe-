"""Palette and eraser controls can be changed without starting a camera."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import math
from types import SimpleNamespace

import numpy as np

from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow
import ui.main_window as main_window

APP = QApplication.instance() or QApplication([])


def test_color_and_eraser_controls():
    window = MainWindow()
    assert not window.gesture_color_select
    window._set_color("Purple")
    assert window.current_color == "Purple"
    assert window.current_rgb == (200, 80, 190)
    window.eraser_button.setChecked(True)
    assert window.eraser
    window._set_color("Orange")
    assert window.current_color == "Orange"
    assert not window.eraser
    window.gesture_color_button.setChecked(True)
    assert window.gesture_color_select
    assert APP is not None
    window.close()


def test_pinch_does_not_change_color_by_default(monkeypatch):
    window = MainWindow()
    landmarks = [[0.5, 0.5, 0.0] for _ in range(21)]
    landmarks[4] = [0.49, 0.49, 0.0]
    landmarks[8] = [0.50, 0.50, 0.0]
    hand = SimpleNamespace(landmarks=landmarks, handedness="Right")
    monkeypatch.setattr(main_window, "classify_gesture", lambda *args: "Pinch Gesture")
    image = np.zeros((32, 32, 3), dtype=np.uint8)
    window._on_frame(image, [hand], 30.0, "Connected")
    assert window.current_color == "Blue"
    assert not window.gesture_color_select
    window.close()


def test_smart_shape_replaces_canvas_stroke_and_remains_undoable():
    window = MainWindow()
    window.smart_shape_enabled = True
    circle = [(200 + 80 * math.cos(i * 2 * math.pi / 48),
               200 + 80 * math.sin(i * 2 * math.pi / 48)) for i in range(49)]
    for point in circle:
        window.canvas.draw(point, window.current_rgb, 8)
    window._active_stroke_points = list(circle)
    window._active_stroke_color = window.current_rgb
    window._active_stroke_size = 8
    window._active_stroke_eraser = False
    window._finish_stroke()
    assert len(window.stroke_actions) == 1
    assert len(window.stroke_actions[0]["points"]) == 65
    assert np.any(window.canvas.image != 255)
    assert window.canvas.undo()
    assert np.all(window.canvas.image == 255)
    window.close()


def test_two_hand_palette_selects_only_when_enabled(monkeypatch):
    window = MainWindow()
    right_points = [[0.5, 0.5, 0.0] for _ in range(21)]
    left_points = [[0.5, 0.5, 0.0] for _ in range(21)]
    left_points[8] = [0.99, 0.3, 0.0]  # far-right palette zone -> Orange
    right = SimpleNamespace(landmarks=right_points, handedness="Right")
    left = SimpleNamespace(landmarks=left_points, handedness="Left")
    monkeypatch.setattr(main_window, "classify_gesture",
                        lambda points, label: "Victory Sign" if label == "Left" else "Pointing Finger")
    monkeypatch.setattr(main_window, "is_drawing_pose", lambda points: False)
    frame = np.zeros((32, 32, 3), dtype=np.uint8)
    for _ in range(5):
        window._on_frame(frame, [left, right], 30.0, "Connected")
    assert window.current_color == "Blue"  # gesture palette is opt-in

    window.two_hand_button.setChecked(True)
    for _ in range(4):
        window._on_frame(frame, [left, right], 30.0, "Connected")
    assert window.current_color == "Orange"
    window.close()


def test_export_button_writes_replay_file(monkeypatch, tmp_path):
    window = MainWindow()
    output = tmp_path / "ui_replay.mp4"
    monkeypatch.setattr(main_window.QFileDialog, "getSaveFileName",
                        lambda *args, **kwargs: (str(output), "MP4 video (*.mp4)"))
    window.stroke_actions.append({"type": "stroke", "points": [(12, 12), (90, 90)],
                                  "color": (0, 0, 255), "size": 6, "eraser": False})
    window._export_replay()
    assert output.exists() and output.stat().st_size > 0
    assert "Replay exported" in window.hint.text()
    window.close()
