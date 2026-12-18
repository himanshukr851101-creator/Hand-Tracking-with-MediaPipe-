"""Modern desktop interface for gesture-controlled virtual painting."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import time

import cv2
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFontDatabase, QImage, QPixmap
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QMainWindow, QMessageBox, QPushButton, QSlider, QVBoxLayout, QWidget,
)

from camera_manager import CameraWorker
from drawing_canvas import DrawingCanvas
from finger_counter import count_hands
from gesture_recognition import classify_gesture, is_drawing_pose
from stroke_tools import export_replay, fit_smart_shape
from virtual_paint import PALETTE, save_canvas


STYLES = """
QWidget { background:#0b1020; color:#edf1f8; font-family:'Arial'; font-size:10pt; }
QFrame#panel { background:#141c2d; border:1px solid #263652; border-radius:14px; }
QLabel#title { font-size:22pt; font-weight:800; color:#f4f7ff; letter-spacing:2px; }
QLabel#subtitle { color:#98a4b8; }
QLabel#section { font-size:11pt; font-weight:650; color:#cdd7ea; }
QLabel#metric { font-size:14pt; font-weight:750; color:#82e6d0; }
QLabel#view { background:#080d18; border:1px solid #263652; border-radius:11px; color:#738096; }
QPushButton { background:#202c43; border:1px solid #354b6d; border-radius:8px; padding:9px 13px; }
QPushButton:hover { background:#2c3d5d; border-color:#6483bd; }
QPushButton:checked, QPushButton#primary { background:#586fff; border-color:#8194ff; color:white; }
QPushButton#danger { background:#733d54; border-color:#a44d70; }
QSlider::groove:horizontal { height:6px; background:#293852; border-radius:3px; }
QSlider::handle:horizontal { background:#83e8d2; width:16px; margin:-5px 0; border-radius:8px; }
"""


def _pixmap(rgb: np.ndarray, size) -> QPixmap:
    h, w = rgb.shape[:2]
    image = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888).copy()
    return QPixmap.fromImage(image).scaled(size, Qt.AspectRatioMode.KeepAspectRatio,
                                           Qt.TransformationMode.SmoothTransformation)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Gesture Studio | MediaPipe Virtual Paint")
        # Some bundled/off-screen Qt builds start without a registered system font.
        # Register Windows Arial when needed so labels remain readable in those builds.
        if not QFontDatabase.families() and Path("C:/Windows/Fonts/arial.ttf").exists():
            QFontDatabase.addApplicationFont("C:/Windows/Fonts/arial.ttf")
        self.resize(1420, 900)
        self.setMinimumSize(1050, 700)
        self.setStyleSheet(STYLES)
        self.canvas = DrawingCanvas()
        self.worker: CameraWorker | None = None
        self.current_color = "Blue"
        self.current_rgb = PALETTE[self.current_color]
        self.eraser = False
        self.previous_gesture = ""
        self.gesture_color_select = False
        self._pinch_frames = 0
        self._pinch_latched = False
        self._draw_active = False
        self._draw_start_frames = 0
        self._last_draw_at: float | None = None
        self._smoothed_point: tuple[float, float] | None = None
        self._active_stroke_points: list[tuple[float, float]] | None = None
        self._active_stroke_color = self.current_rgb
        self._active_stroke_size = 8
        self._active_stroke_eraser = False
        self.stroke_actions: list[dict] = []
        self.redo_actions: list[dict] = []
        self.smart_shape_enabled = False
        self.two_hand_enabled = False
        self._two_hand_frames = 0
        self._two_hand_latched = False
        self._build_ui()
        self._show_canvas()

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(22, 18, 22, 18)
        outer.setSpacing(14)

        header = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel("GESTURE STUDIO")
        title.setObjectName("title")
        subtitle = QLabel("AI VISION STUDIO   /   REAL-TIME HAND TRACKING   /   AIR CANVAS")
        subtitle.setObjectName("subtitle")
        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch(1)
        self.status_camera = QLabel("● Camera off")
        self.status_camera.setObjectName("metric")
        header.addWidget(self.status_camera)
        outer.addLayout(header)

        body = QHBoxLayout()
        body.setSpacing(14)
        outer.addLayout(body, 1)

        left = QVBoxLayout()
        left.setSpacing(12)
        body.addLayout(left, 3)
        self.camera_view = self._view("Camera preview — start camera to begin")
        left.addWidget(self._section_panel("01  /  LIVE VISION FEED", self.camera_view), 1)
        stats = QHBoxLayout()
        self.gesture_label = self._metric_card("GESTURE", "Waiting")
        self.fingers_label = self._metric_card("RAISED FINGERS", "0")
        self.fps_label = self._metric_card("FRAME RATE", "— FPS")
        stats.addWidget(self.gesture_label)
        stats.addWidget(self.fingers_label)
        stats.addWidget(self.fps_label)
        left.addLayout(stats)

        right = QVBoxLayout()
        right.setSpacing(12)
        body.addLayout(right, 4)
        self.canvas_view = self._view("Your drawing appears here")
        right.addWidget(self._section_panel("02  /  INFINITE INK SURFACE", self.canvas_view), 1)

        tools_panel = QFrame()
        tools_panel.setObjectName("panel")
        tools = QVBoxLayout(tools_panel)
        tools.setContentsMargins(16, 13, 16, 13)
        tools.setSpacing(10)
        tools.addWidget(self._label("BRUSH DECK  /  COLOR & STROKE CONTROL", "section"))
        swatches = QGridLayout()
        swatches.setHorizontalSpacing(7)
        swatches.setVerticalSpacing(7)
        self.color_buttons = {}
        self.color_button_styles = {}
        for index, (name, bgr) in enumerate(PALETTE.items()):
            button = QPushButton(name)
            button.setToolTip(f"Select {name.lower()} ink")
            color = QColor(bgr[2], bgr[1], bgr[0]).name()
            style = f"QPushButton {{ background:{color}; color:{'#111' if name in ('Yellow','White','Orange') else 'white'}; padding:7px; border:1px solid #35435c; }}"
            button.setStyleSheet(style)
            self.color_button_styles[name] = style
            button.clicked.connect(lambda checked=False, n=name: self._set_color(n))
            self.color_buttons[name] = button
            swatches.addWidget(button, index // 4, index % 4)
        tools.addLayout(swatches)
        size_row = QHBoxLayout()
        size_row.addWidget(self._label("Brush size"))
        self.size_value = QLabel("8 px")
        self.size_slider = QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setRange(2, 48)
        self.size_slider.setValue(8)
        self.size_slider.valueChanged.connect(lambda n: self.size_value.setText(f"{n} px"))
        size_row.addWidget(self.size_slider, 1)
        size_row.addWidget(self.size_value)
        tools.addLayout(size_row)
        smooth_row = QHBoxLayout()
        smooth_row.addWidget(self._label("Stroke stabilizer"))
        self.smooth_value = QLabel("25%")
        self.smooth_slider = QSlider(Qt.Orientation.Horizontal)
        self.smooth_slider.setRange(0, 80)
        self.smooth_slider.setValue(25)
        self.smooth_slider.setToolTip("Higher values smooth hand jitter, but add a little pen lag")
        self.smooth_slider.valueChanged.connect(lambda n: self.smooth_value.setText(f"{n}%"))
        smooth_row.addWidget(self.smooth_slider, 1)
        smooth_row.addWidget(self.smooth_value)
        tools.addLayout(smooth_row)
        row = QHBoxLayout()
        self.eraser_button = QPushButton("Eraser")
        self.eraser_button.setCheckable(True)
        self.eraser_button.toggled.connect(self._toggle_eraser)
        row.addWidget(self.eraser_button)
        undo = QPushButton("Undo")
        undo.clicked.connect(self._undo)
        redo = QPushButton("Redo")
        redo.clicked.connect(self._redo)
        clear = QPushButton("Clear")
        clear.setObjectName("danger")
        clear.clicked.connect(self._clear)
        row.addWidget(undo)
        row.addWidget(redo)
        row.addWidget(clear)
        tools.addLayout(row)
        advanced_row = QHBoxLayout()
        self.shape_button = QPushButton("Smart shapes: OFF")
        self.shape_button.setCheckable(True)
        self.shape_button.setToolTip("Straighten confident lines and snap closed circles or rectangles")
        self.shape_button.toggled.connect(self._toggle_shape_assist)
        advanced_row.addWidget(self.shape_button)
        self.two_hand_button = QPushButton("Two-hand palette: OFF")
        self.two_hand_button.setCheckable(True)
        self.two_hand_button.setToolTip("Hold a Victory Sign with the other hand to choose a color by horizontal zone")
        self.two_hand_button.toggled.connect(self._toggle_two_hand)
        advanced_row.addWidget(self.two_hand_button)
        advanced_row.addWidget(self._label("Draw hand"))
        self.drawing_hand = QComboBox()
        self.drawing_hand.addItems(["Right", "Left"])
        self.drawing_hand.setToolTip("Choose which detected hand controls the pen")
        advanced_row.addWidget(self.drawing_hand)
        tools.addLayout(advanced_row)
        self.gesture_color_button = QPushButton("Pinch color select: OFF")
        self.gesture_color_button.setCheckable(True)
        self.gesture_color_button.setToolTip("When enabled, hold a pinch to choose a color by its horizontal camera zone")
        self.gesture_color_button.toggled.connect(self._toggle_gesture_color)
        tools.addWidget(self.gesture_color_button)
        right.addWidget(tools_panel)

        footer = QHBoxLayout()
        self.camera_button = QPushButton("Start camera")
        self.camera_button.setObjectName("primary")
        self.camera_button.clicked.connect(self._toggle_camera)
        save = QPushButton("Save PNG / JPG")
        save.clicked.connect(self._save)
        replay = QPushButton("Export replay MP4")
        replay.clicked.connect(self._export_replay)
        self.hint = QLabel("Pen ready  •  Index finger draws  •  Victory or open palm lifts the pen")
        self.hint.setObjectName("subtitle")
        footer.addWidget(self.camera_button)
        footer.addWidget(save)
        footer.addWidget(replay)
        footer.addSpacing(12)
        footer.addWidget(self.hint, 1)
        outer.addLayout(footer)
        self._set_color(self.current_color)

    @staticmethod
    def _label(text: str, name: str = "") -> QLabel:
        label = QLabel(text)
        if name:
            label.setObjectName(name)
        return label

    def _view(self, placeholder: str) -> QLabel:
        label = QLabel(placeholder)
        label.setObjectName("view")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setMinimumSize(300, 200)
        return label

    def _section_panel(self, title: str, view: QLabel) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(13, 11, 13, 13)
        layout.addWidget(self._label(title, "section"))
        layout.addWidget(view, 1)
        return panel

    def _metric_card(self, title: str, value: str) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.addWidget(self._label(title, "subtitle"))
        label = self._label(value, "metric")
        layout.addWidget(label)
        panel.value_label = label
        return panel

    def _set_color(self, name: str) -> None:
        self._finish_stroke()
        self._smoothed_point = None
        self.current_color = name
        self.current_rgb = PALETTE[name]
        self.eraser_button.setChecked(False)
        for key, button in self.color_buttons.items():
            style = self.color_button_styles[key]
            if key == name:
                style = style.replace("border:1px solid #35435c;", "border:3px solid #8fe0ca;")
            button.setStyleSheet(style)
        self.hint.setText(f"Ink set to {name}  •  Click a swatch to change color")

    def _toggle_gesture_color(self, enabled: bool) -> None:
        self.gesture_color_select = enabled
        self.gesture_color_button.setText(f"Pinch color select: {'ON' if enabled else 'OFF'}")
        self._pinch_frames = 0
        self._pinch_latched = False
        self._finish_stroke()
        if enabled:
            self.hint.setText("Gesture color select enabled  •  Hold a pinch in a color zone")
        else:
            self.hint.setText("Gesture color select off  •  Colors change only when clicked")

    def _toggle_eraser(self, enabled: bool) -> None:
        self.eraser = enabled
        self._finish_stroke()
        self._smoothed_point = None
        if enabled:
            self.hint.setText("Precision eraser active  •  Brush size controls eraser width")
        else:
            self.hint.setText("Pen ready  •  Index finger draws  •  Victory or open palm lifts the pen")

    def _toggle_shape_assist(self, enabled: bool) -> None:
        self.smart_shape_enabled = enabled
        self.shape_button.setText(f"Smart shapes: {'ON' if enabled else 'OFF'}")
        self.hint.setText("Smart shape assist enabled" if enabled else "Smart shape assist disabled")

    def _toggle_two_hand(self, enabled: bool) -> None:
        self.two_hand_enabled = enabled
        self.two_hand_button.setText(f"Two-hand palette: {'ON' if enabled else 'OFF'}")
        self._two_hand_frames = 0
        self._two_hand_latched = False
        self.hint.setText("Other hand: hold Victory Sign over a palette zone" if enabled else "Two-hand palette control disabled")

    def _toggle_camera(self) -> None:
        if self.worker is not None:
            self.worker.stop()
            self.worker = None
            self.camera_button.setText("Start camera")
            self.status_camera.setText("● Camera off")
            self.camera_view.setPixmap(QPixmap())
            self.camera_view.setText("Camera preview — start camera to begin")
            self._stop_pen()
            return
        self.worker = CameraWorker()
        self.worker.frame_ready.connect(self._on_frame)
        self.worker.camera_error.connect(self._camera_error)
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()
        self.camera_button.setText("Stop camera")
        self.status_camera.setText("● Connecting…")

    def _worker_finished(self) -> None:
        if self.worker is not None and not self.worker.isRunning():
            self.worker = None

    def _camera_error(self, message: str) -> None:
        self.status_camera.setText("● Camera error")
        self.hint.setText(message)
        QMessageBox.warning(self, "Camera error", message)
        if self.worker is not None:
            self.worker.stop()
            self.worker = None
            self.camera_button.setText("Start camera")

    def _stop_pen(self) -> None:
        self._finish_stroke()
        self._draw_active = False
        self._draw_start_frames = 0
        self._last_draw_at = None
        self._smoothed_point = None

    def _on_frame(self, rgb: np.ndarray, hands, fps: float, status: str) -> None:
        self.camera_view.setPixmap(_pixmap(rgb, self.camera_view.size()))
        self.status_camera.setText(f"● {status}")
        self.fps_label.value_label.setText(f"{fps:.0f} FPS")
        counts, total = count_hands(hands)
        self.fingers_label.value_label.setText(f"{total}  ({len(hands)} hand{'s' if len(hands) != 1 else ''})")
        if not hands:
            self.gesture_label.value_label.setText("Tracking hold" if self._draw_active else "No hand detected")
            if self._last_draw_at is not None and time.monotonic() - self._last_draw_at > 0.35:
                self._stop_pen()
            self.previous_gesture = ""
            self._pinch_frames = 0
            self._pinch_latched = False
            self._two_hand_frames = 0
            self._two_hand_latched = False
            return

        preferred = self.drawing_hand.currentText()
        primary = next((hand for hand in hands if hand.handedness == preferred), hands[0])
        controller = next((hand for hand in hands if hand is not primary), None)
        if self.two_hand_enabled and controller is not None:
            controller_gesture = classify_gesture(controller.landmarks, controller.handedness)
            if controller_gesture == "Victory Sign":
                self._two_hand_frames += 1
                if self._two_hand_frames >= 4 and not self._two_hand_latched:
                    zone = min(len(PALETTE) - 1, int(controller.landmarks[8][0] * len(PALETTE)))
                    self._set_color(list(PALETTE)[zone])
                    self.hint.setText(f"Other hand selected {self.current_color}")
                    self._two_hand_latched = True
            else:
                self._two_hand_frames = 0
                self._two_hand_latched = False
        else:
            self._two_hand_frames = 0
            self._two_hand_latched = False
        gesture = classify_gesture(primary.landmarks, primary.handedness)
        pinch = gesture == "Pinch Gesture"
        self._pinch_frames = self._pinch_frames + 1 if pinch else 0
        if pinch and self.gesture_color_select and self._pinch_frames >= 3 and not self._pinch_latched:
            zone = min(len(PALETTE) - 1, int(primary.landmarks[8][0] * len(PALETTE)))
            self._set_color(list(PALETTE)[zone])
            self.hint.setText(f"Pinch selected {self.current_color}")
            self._pinch_latched = True
        elif not pinch:
            self._pinch_latched = False

        # Deliberate pause/selection poses lift the pen. Brief landmark jitter does not.
        hard_lift = gesture in ("Open Palm", "Closed Fist", "Victory Sign", "Pinch Gesture")
        if hard_lift:
            self._stop_pen()
        elif is_drawing_pose(primary.landmarks):
            self._draw_start_frames += 1
            if self._draw_active or self._draw_start_frames >= 2:
                self._draw_active = True
                raw_x, raw_y = primary.landmarks[8][0] * self.canvas.width, primary.landmarks[8][1] * self.canvas.height
                if self._smoothed_point is None:
                    self._smoothed_point = (raw_x, raw_y)
                else:
                    alpha = 1.0 - self.smooth_slider.value() / 100.0
                    old_x, old_y = self._smoothed_point
                    self._smoothed_point = (old_x + alpha * (raw_x - old_x), old_y + alpha * (raw_y - old_y))
                self.canvas.draw(self._smoothed_point, self.current_rgb,
                                 self.size_slider.value() * (3 if self.eraser else 1), self.eraser)
                if self._active_stroke_points is None:
                    self._active_stroke_points = []
                    self._active_stroke_color = self.current_rgb
                    self._active_stroke_size = self.size_slider.value() * (3 if self.eraser else 1)
                    self._active_stroke_eraser = self.eraser
                self._active_stroke_points.append(self._smoothed_point)
                self._last_draw_at = time.monotonic()
                self.gesture_label.value_label.setText(f"Drawing  ·  {gesture}")
            else:
                self.gesture_label.value_label.setText(f"Pen ready  ·  {gesture}")
        else:
            self._draw_start_frames = 0
            # Keep the last canvas point for up to 240 ms. If the landmark comes
            # back during this window, OpenCV bridges the gap instead of breaking a letter.
            if self._last_draw_at is None or time.monotonic() - self._last_draw_at > 0.24:
                self._stop_pen()
            self.gesture_label.value_label.setText(gesture)
        self.previous_gesture = gesture
        self._show_canvas()

    def _finish_stroke(self) -> None:
        """Commit the current stroke and optionally replace it with a clean primitive."""
        points = self._active_stroke_points
        if points:
            label = None
            if self.smart_shape_enabled and not self._active_stroke_eraser:
                fitted = fit_smart_shape(points)
                if fitted is not None:
                    label, cleaned_points = fitted
                    # Replace the hand-drawn path with its fitted primitive as one undoable stroke.
                    self.canvas.undo()
                    self.canvas.stop_stroke()
                    for point in cleaned_points:
                        self.canvas.draw(point, self._active_stroke_color, self._active_stroke_size)
                    points = cleaned_points
                    self.hint.setText(f"Smart shape: {label}")
            self.stroke_actions.append({
                "type": "stroke", "points": list(points), "color": self._active_stroke_color,
                "size": self._active_stroke_size, "eraser": self._active_stroke_eraser,
            })
            self.redo_actions.clear()
        self._active_stroke_points = None
        self.canvas.stop_stroke()

    def _show_canvas(self) -> None:
        rgb = cv2.cvtColor(self.canvas.resized(self.canvas_view.width(), self.canvas_view.height()), cv2.COLOR_BGR2RGB)
        self.canvas_view.setPixmap(_pixmap(rgb, self.canvas_view.size()))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._show_canvas()

    def _undo(self) -> None:
        self._stop_pen()
        if self.canvas.undo() and self.stroke_actions:
            self.redo_actions.append(self.stroke_actions.pop())
        self._show_canvas()

    def _redo(self) -> None:
        if self.canvas.redo() and self.redo_actions:
            self.stroke_actions.append(self.redo_actions.pop())
        self._show_canvas()

    def _clear(self) -> None:
        self._stop_pen()
        had_content = bool(np.any(self.canvas.image != 255))
        self.canvas.clear()
        if had_content:
            self.stroke_actions.append({"type": "clear"})
            self.redo_actions.clear()
        self._show_canvas()

    def _save(self) -> None:
        self._stop_pen()
        default = Path("saved_drawings") / f"drawing_{datetime.now():%Y%m%d_%H%M%S}.png"
        filename, _ = QFileDialog.getSaveFileName(self, "Save drawing", str(default), "Images (*.png *.jpg *.jpeg)")
        if not filename:
            return
        try:
            saved = save_canvas(self.canvas.image, filename)
            self.hint.setText(f"Saved: {saved}")
        except OSError as exc:
            QMessageBox.critical(self, "Save failed", str(exc))

    def _export_replay(self) -> None:
        self._stop_pen()
        if not self.stroke_actions:
            self.hint.setText("Draw something first to export a replay")
            return
        default = Path("saved_drawings") / f"replay_{datetime.now():%Y%m%d_%H%M%S}.mp4"
        filename, _ = QFileDialog.getSaveFileName(self, "Export drawing replay", str(default), "MP4 video (*.mp4)")
        if not filename:
            return
        try:
            saved = export_replay(self.stroke_actions, filename, self.canvas.width, self.canvas.height)
            self.hint.setText(f"Replay exported: {saved}")
        except OSError as exc:
            QMessageBox.critical(self, "Replay export failed", str(exc))

    def closeEvent(self, event) -> None:
        if self.worker is not None:
            self.worker.stop()
        super().closeEvent(event)
