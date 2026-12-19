
from collections import deque

from src.gestures.complex_gesture_rules import (
    detect_complex_gestures,
)


class ComplexGestureEngine:
    """Recognizes and stabilizes complex body and face gestures."""

    def __init__(
        self,
        stable_frames: int = 5,
        history_size: int = 7,
    ):
        self.stable_frames = stable_frames

        self.history = {
            "BOTH_HANDS_RAISED": deque(maxlen=history_size),
            "JOINED_HANDS": deque(maxlen=history_size),
            "COVERING_NOSE": deque(maxlen=history_size),
        }

        self.active_gestures = set()

    def process(
        self,
        hand_landmarks,
        pose_landmarks,
        face_landmarks,
    ):
        """Process landmarks and return stable gesture transitions."""

        detected = detect_complex_gestures(
            hand_landmarks,
            pose_landmarks,
            face_landmarks,
        )

        newly_activated = []
        currently_active = set()

        for gesture_name, is_detected in detected.items():

            history = self.history[gesture_name]

            history.append(is_detected)

            stable = (
                len(history) >= self.stable_frames
                and all(
                    list(history)[-self.stable_frames:]
                )
            )

            if stable:
                currently_active.add(gesture_name)

                if gesture_name not in self.active_gestures:
                    newly_activated.append(gesture_name)

        self.active_gestures = currently_active

        return {
            "active": currently_active,
            "triggered": newly_activated,
        }

    def reset(self):
        """Clear all gesture history."""

        for history in self.history.values():
            history.clear()

        self.active_gestures.clear()
