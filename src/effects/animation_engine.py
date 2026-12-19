
import time


class AnimationEngine:
    """Manages active effect timing and expiration."""

    def __init__(self):
        self.active_effect = None
        self.expiration_time = 0.0

    def trigger(self, effect_config):
        """Activate an effect for its configured duration."""

        if effect_config is None:
            return

        self.active_effect = effect_config

        self.expiration_time = (
            time.monotonic()
            + effect_config["duration"]
        )

    def get_active_effect(self):
        """Return the active effect if it has not expired."""

        if self.active_effect is None:
            return None

        if time.monotonic() >= self.expiration_time:
            self.clear()
            return None

        return self.active_effect

    def clear(self):
        """Remove the currently active effect."""

        self.active_effect = None
        self.expiration_time = 0.0
