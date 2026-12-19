
from src.effects.effect_registry import get_effect
from src.effects.meme_renderer import MemeRenderer
from src.effects.animation_engine import AnimationEngine


class EffectManager:
    """Coordinates effect triggering, timing and rendering."""

    def __init__(self):
        self.renderer = MemeRenderer()
        self.animation_engine = AnimationEngine()

    def trigger(self, action_event):
        """Trigger an effect from an action event."""

        if action_event is None:
            return

        action = action_event.get("action")

        effect_config = get_effect(action)

        if effect_config is None:
            print(f"[WARNING] No effect registered for: {action}")
            return

        self.animation_engine.trigger(effect_config)

        print(
            f"[EFFECT] Activated: {effect_config['name']}"
        )

    def render(self, frame):
        """Render the currently active effect."""

        effect_config = (
            self.animation_engine.get_active_effect()
        )

        if effect_config is None:
            return frame

        return self.renderer.render(
            frame,
            effect_config,
        )

    def clear(self):
        """Clear the currently active effect."""

        self.animation_engine.clear()
