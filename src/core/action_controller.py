
import time


class ActionController:
    """
    Maps stable gestures to application actions.

    Actions are triggered only when the recognized gesture changes.
    A cooldown provides additional protection against accidental
    repeated triggers.
    """

    ACTION_MAP = {
        "OPEN_PALM": "open_palm",
        "FIST": "fist",
        "THUMBS_UP": "thumbs_up",
        "VICTORY": "victory",
        "POINTING": "pointing",
    }

    def __init__(self, cooldown_seconds: float = 0.8):
        self.cooldown_seconds = cooldown_seconds
        self.last_triggered = {}

    def process(self, gesture_state: dict):
        """
        Process gesture state and return an action event.

        Returns:
            dict: Action event if triggered.
            None: If no action should be triggered.
        """

        if not gesture_state:
            return None

        # Only trigger on gesture transitions.
        if not gesture_state.get("changed", False):
            return None

        gesture = gesture_state.get("gesture")

        # Ignore unrecognized or unsupported gestures.
        if gesture not in self.ACTION_MAP:
            return None

        current_time = time.monotonic()

        # Check cooldown for this specific gesture.
        last_time = self.last_triggered.get(gesture)

        if (
            last_time is not None
            and current_time - last_time < self.cooldown_seconds
        ):
            return None

        self.last_triggered[gesture] = current_time

        action = self.ACTION_MAP[gesture]

        return {
            "gesture": gesture,
            "action": action,
            "triggered_at": current_time,
        }

    def reset(self):
        """Reset action cooldown history."""
        self.last_triggered.clear()
