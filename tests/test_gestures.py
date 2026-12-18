"""Synthetic landmark tests for finger and gesture classification."""
import pytest
from types import SimpleNamespace

from finger_counter import count_hands
from gesture_recognition import classify_gesture, finger_states, is_drawing_pose, raised_finger_count


def hand(extended=(), thumb=False):
    points = [[0.5, 0.5, 0.0] for _ in range(21)]
    # Default finger tip lies below its PIP joint (folded); extended tip lies above.
    for tip, pip in ((8, 6), (12, 10), (16, 14), (20, 18)):
        points[pip] = [0.5, 0.45, 0.0]
        points[tip] = [0.5, 0.50, 0.0]
    for i in extended:
        tip, pip = ((8, 6), (12, 10), (16, 14), (20, 18))[i]
        points[tip] = [0.5, 0.25, 0.0]
    # Folded thumb has tip near wrist; extended thumb is lateral from thumb MCP.
    points[3] = [0.48, 0.56, 0.0]
    points[4] = [0.46, 0.55, 0.0] if not thumb else [0.28, 0.53, 0.0]
    points[5] = [0.45, 0.54, 0.0]
    points[8] = [0.51, 0.25 if 0 in extended else 0.50, 0.0]
    return points


def test_pointing_and_finger_count():
    landmarks = hand(extended=(0,))
    assert finger_states(landmarks)[1:] == (True, False, False, False)
    assert raised_finger_count(landmarks) == 1
    assert classify_gesture(landmarks) == "Pointing Finger"


def test_victory_and_three_fingers():
    assert classify_gesture(hand(extended=(0, 1))) == "Victory Sign"
    assert classify_gesture(hand(extended=(0, 1, 2))) == "Three Fingers"


def test_open_palm_and_fist():
    assert classify_gesture(hand(extended=(0, 1, 2, 3), thumb=True)) == "Open Palm"
    assert classify_gesture(hand()) == "Closed Fist"


def test_thumbs_up():
    landmarks = hand()
    landmarks[4] = [0.48, 0.25, 0.0]
    assert classify_gesture(landmarks) == "Thumbs Up"


def test_pinch_uses_thumb_index_distance():
    landmarks = hand(extended=(0,))
    landmarks[4] = list(landmarks[8])
    assert classify_gesture(landmarks) == "Pinch Gesture"


def test_invalid_landmark_count():
    with pytest.raises(ValueError):
        finger_states([[0, 0, 0]])
    assert classify_gesture([]) == "No hand"


def test_two_hand_finger_total():
    hands = [SimpleNamespace(landmarks=hand(extended=(0,)), handedness="Right"),
             SimpleNamespace(landmarks=hand(extended=(0, 1)), handedness="Left")]
    assert count_hands(hands) == ([1, 2], 3)


def test_drawing_pose_tolerates_small_index_jitter_but_lifts_for_victory():
    pointing = hand(extended=(0,))
    pointing[8][1] = pointing[6][1] + 0.015  # slight landmark wobble
    assert is_drawing_pose(pointing)
    assert not is_drawing_pose(hand(extended=(0, 1)))
