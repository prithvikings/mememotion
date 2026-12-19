
from collections import deque

from src.gestures.complex_gesture_rules import (
    detect_complex_gestures,
)


COMPLEX_GESTURES = [
    "BOTH_HANDS_RAISED",
    "JOINED_HANDS",
    "COVERING_NOSE",
    "FINGER_NEAR_MOUTH",
    "TONGUE_OUT",
]


class ComplexGestureEngine:
    """Recognizes and stabilizes complex gestures."""

    def __init__(
        self,
        stable_frames=5,
        release_frames=3,
        history_size=7,
    ):
        self.stable_frames = stable_frames
        self.release_frames = release_frames

        self.history = {
            name: deque(maxlen=history_size)
            for name in COMPLEX_GESTURES
        }

        self.active_gestures = set()

    def process(
        self,
        hand_landmarks,
        pose_landmarks,
        face_landmarks,
        face_blendshapes=None,
    ):
        """Process landmarks and return gesture transitions."""

        detected = detect_complex_gestures(
            hand_landmarks,
            pose_landmarks,
            face_landmarks,
            face_blendshapes,
        )

        newly_activated = []
        currently_active = set(self.active_gestures)

        for name, is_detected in detected.items():
            history = self.history[name]
            history.append(is_detected)

            recent = list(history)

            if name not in self.active_gestures:
                activation_window = recent[-self.stable_frames:]

                if (
                    len(activation_window) == self.stable_frames
                    and all(activation_window)
                ):
                    currently_active.add(name)
                    newly_activated.append(name)

            else:
                release_window = recent[-self.release_frames:]

                if (
                    len(release_window) == self.release_frames
                    and not any(release_window)
                ):
                    currently_active.discard(name)

        self.active_gestures = currently_active

        return {
            "active": set(self.active_gestures),
            "triggered": newly_activated,
            "detected": detected,
        }

    def reset(self):
        """Reset gesture history and active states."""

        for history in self.history.values():
            history.clear()

        self.active_gestures.clear()
