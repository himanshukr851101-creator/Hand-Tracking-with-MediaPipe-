"""Core drawing and file export behavior without starting the GUI."""
import numpy as np

from drawing_canvas import DrawingCanvas
from virtual_paint import save_canvas


def test_draw_undo_redo_and_clear():
    canvas = DrawingCanvas(width=80, height=60)
    assert np.all(canvas.image == 255)
    canvas.draw((20, 20), (0, 0, 255), 8)
    canvas.draw((40, 20), (0, 0, 255), 8)
    canvas.stop_stroke()
    assert np.any(canvas.image != 255)
    assert canvas.undo()
    assert np.all(canvas.image == 255)
    assert canvas.redo()
    assert np.any(canvas.image != 255)
    canvas.clear()
    assert np.all(canvas.image == 255)


def test_eraser_restores_white_canvas():
    canvas = DrawingCanvas(width=40, height=40)
    canvas.draw((20, 20), (0, 0, 255), 12)
    canvas.stop_stroke()
    canvas.draw((20, 20), (0, 0, 0), 16, eraser=True)
    assert np.all(canvas.image[20, 20] == 255)


def test_saving_png_and_jpeg(tmp_path):
    canvas = DrawingCanvas(width=20, height=20)
    canvas.draw((10, 10), (0, 0, 255), 6)
    png = save_canvas(canvas.image, tmp_path / "drawing.png")
    jpg = save_canvas(canvas.image, tmp_path / "drawing.jpg")
    assert png.exists() and jpg.exists()
    assert png.stat().st_size > 0 and jpg.stat().st_size > 0
