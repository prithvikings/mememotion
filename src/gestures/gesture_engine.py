
from collections import deque

from src.gestures.gesture_classifier import GestureClassifier


class GestureEngine:
    """Manages gesture recognition, stability and transitions."""

    def __init__(
        self,
        stable_frames: int = 5,
        history_size: int = 7,
    ):
        self.classifier = GestureClassifier()

        self.stable_frames = stable_frames
        self.history = deque(maxlen=history_size)

        self.current_gesture = None
        self.confidence = 0.0

    def process(self, landmarks):
        """Process hand landmarks and return stable gesture state."""

        detected_gesture, confidence = self.classifier.classify(
            landmarks
        )

        self.history.append(detected_gesture)

        previous_gesture = self.current_gesture

        recent = list(self.history)[-self.stable_frames:]

        # Require consecutive identical detections.
        if (
            len(recent) == self.stable_frames
            and all(item == recent[0] for item in recent)
        ):
            self.current_gesture = detected_gesture

            self.confidence = (
                confidence if detected_gesture is not None else 0.0
            )

        changed = previous_gesture != self.current_gesture

        return {
            "gesture": self.current_gesture,
            "confidence": self.confidence,
            "stable": self.current_gesture is not None,
            "changed": changed,
        }

    def reset(self):
        """Reset gesture tracking state."""

        self.history.clear()
        self.current_gesture = None
        self.confidence = 0.0
