
import math


# MediaPipe hand landmark indices
WRIST = 0

THUMB_MCP = 2
THUMB_IP = 3
THUMB_TIP = 4

INDEX_MCP = 5
INDEX_PIP = 6
INDEX_TIP = 8

MIDDLE_MCP = 9
MIDDLE_PIP = 10
MIDDLE_TIP = 12

RING_MCP = 13
RING_PIP = 14
RING_TIP = 16

PINKY_MCP = 17
PINKY_PIP = 18
PINKY_TIP = 20


def distance(point_a, point_b) -> float:
    """Calculate Euclidean distance between two landmarks."""
    return math.hypot(
        point_a.x - point_b.x,
        point_a.y - point_b.y,
    )


def is_finger_extended(landmarks, tip_index, pip_index) -> bool:
    """
    Determine whether a finger is extended.

    Compares wrist-to-tip distance against wrist-to-PIP distance.
    """
    wrist = landmarks[WRIST]

    tip_distance = distance(wrist, landmarks[tip_index])
    pip_distance = distance(wrist, landmarks[pip_index])

    return tip_distance > pip_distance * 1.15


def is_thumb_extended(landmarks) -> bool:
    """Determine whether the thumb is extended away from the palm."""

    thumb_tip = landmarks[THUMB_TIP]
    thumb_mcp = landmarks[THUMB_MCP]
    index_mcp = landmarks[INDEX_MCP]

    tip_distance = distance(thumb_tip, index_mcp)
    base_distance = distance(thumb_mcp, index_mcp)

    return tip_distance > base_distance * 1.35


def get_finger_states(landmarks) -> dict:
    """
    Return the extension state of all five fingers.

    True = Extended
    False = Folded
    """

    return {
        "thumb": is_thumb_extended(landmarks),
        "index": is_finger_extended(
            landmarks, INDEX_TIP, INDEX_PIP
        ),
        "middle": is_finger_extended(
            landmarks, MIDDLE_TIP, MIDDLE_PIP
        ),
        "ring": is_finger_extended(
            landmarks, RING_TIP, RING_PIP
        ),
        "pinky": is_finger_extended(
            landmarks, PINKY_TIP, PINKY_PIP
        ),
    }
