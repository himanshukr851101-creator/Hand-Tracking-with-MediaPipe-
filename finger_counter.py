"""Small helper for aggregating raised fingers across one or two hands."""
from gesture_recognition import raised_finger_count


def count_hands(hands) -> tuple[list[int], int]:
    counts = [raised_finger_count(hand.landmarks, hand.handedness) for hand in hands]
    return counts, sum(counts)
