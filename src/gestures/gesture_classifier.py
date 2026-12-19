
from src.gestures.gesture_rules import get_finger_states


class GestureClassifier:
    """Classifies hand poses using finger extension states."""

    GESTURES = {
        "OPEN_PALM": {
            "thumb": True,
            "index": True,
            "middle": True,
            "ring": True,
            "pinky": True,
        },
        "FIST": {
            "thumb": False,
            "index": False,
            "middle": False,
            "ring": False,
            "pinky": False,
        },
        "THUMBS_UP": {
            "thumb": True,
            "index": False,
            "middle": False,
            "ring": False,
            "pinky": False,
        },
        "VICTORY": {
            "index": True,
            "middle": True,
            "ring": False,
            "pinky": False,
        },
        "POINTING": {
            "index": True,
            "middle": False,
            "ring": False,
            "pinky": False,
        },
    }

    def classify(self, landmarks):
        """Return the detected gesture and rule-match score."""

        # No hand detected.
        if landmarks is None:
            return None, 0.0

        finger_states = get_finger_states(landmarks)

        for gesture_name, expected_states in self.GESTURES.items():
            matches = all(
                finger_states[finger] == expected
                for finger, expected in expected_states.items()
            )

            if matches:
                confidence = sum(
                    finger_states[finger] == expected
                    for finger, expected in expected_states.items()
                ) / len(expected_states)

                return gesture_name, confidence

        return None, 0.0
