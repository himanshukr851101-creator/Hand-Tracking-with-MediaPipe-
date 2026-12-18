"""Smart shape fitting and replay export tests."""
import math

from stroke_tools import export_replay, fit_smart_shape


def test_circle_and_rectangle_are_classified():
    circle = [(200 + 90 * math.cos(i * 2 * math.pi / 48),
               180 + 90 * math.sin(i * 2 * math.pi / 48)) for i in range(49)]
    result = fit_smart_shape(circle)
    assert result is not None and result[0] == "Circle"

    rectangle = []
    rectangle += [(20 + x, 20) for x in range(0, 101, 10)]
    rectangle += [(120, 20 + y) for y in range(10, 101, 10)]
    rectangle += [(120 - x, 120) for x in range(10, 101, 10)]
    rectangle += [(20, 120 - y) for y in range(10, 101, 10)]
    rectangle += [(20 + x, 20) for x in range(0, 11, 5)]
    result = fit_smart_shape(rectangle)
    assert result is not None and result[0] == "Rectangle"


def test_replay_export_writes_mp4(tmp_path):
    actions = [{"type": "stroke", "points": [(10, 10), (80, 80)],
                "color": (0, 0, 255), "size": 6}, {"type": "clear"}]
    output = export_replay(actions, tmp_path / "replay.mp4", width=100, height=100)
    assert output.exists() and output.stat().st_size > 0
