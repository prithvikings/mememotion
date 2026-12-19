
import time


class ActionController:
    """
    Converts basic and complex gesture transitions into action events.

    Both gesture systems share one cooldown manager.
    """

    BASIC_ACTION_MAP = {
        "OPEN_PALM": "open_palm",
        "FIST": "fist",
        "THUMBS_UP": "thumbs_up",
        "VICTORY": "victory",
        "POINTING": "pointing",
    }

    COMPLEX_ACTION_MAP = {
        "BOTH_HANDS_RAISED": "both_hands_raised",
        "COVERING_NOSE": "covering_nose",
        "JOINED_HANDS": "joined_hands",
        "FINGER_NEAR_MOUTH": "finger_near_mouth",
        "TONGUE_OUT": "tongue_out",
    }

    def __init__(self, cooldown_seconds: float = 0.8):
        self.cooldown_seconds = cooldown_seconds
        self.last_triggered = {}

    def _create_event(self, gesture: str, action: str):
        """Create an action event if its cooldown has expired."""

        current_time = time.monotonic()
        last_time = self.last_triggered.get(gesture)

        if (
            last_time is not None
            and current_time - last_time < self.cooldown_seconds
        ):
            return None

        self.last_triggered[gesture] = current_time

        return {
            "gesture": gesture,
            "action": action,
            "triggered_at": current_time,
        }

    def process(self, gesture_state: dict):
        """
        Process basic gesture state.

        Preserves the original V1 interface.
        """

        if not gesture_state:
            return None

        if not gesture_state.get("changed", False):
            return None

        gesture = gesture_state.get("gesture")

        action = self.BASIC_ACTION_MAP.get(gesture)

        if action is None:
            return None

        return self._create_event(gesture, action)

    def process_complex(self, complex_gesture_state: dict):
        """
        Process complex gesture transitions.

        Returns a list because multiple complex gestures
        may activate during the same frame.
        """

        if not complex_gesture_state:
            return []

        triggered = complex_gesture_state.get("triggered", [])

        events = []

        for gesture in triggered:
            action = self.COMPLEX_ACTION_MAP.get(gesture)

            if action is None:
                continue

            event = self._create_event(gesture, action)

            if event is not None:
                events.append(event)

        return events

    def reset(self):
        """Reset all gesture cooldown history."""

        self.last_triggered.clear()
