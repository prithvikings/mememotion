
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MEME_DIRECTORY = PROJECT_ROOT / "assets" / "memes"


EFFECT_REGISTRY = {
    "open_palm": {
        "name": "Surprise",
        "image": MEME_DIRECTORY / "open_palm.jpg",
        "duration": 2.0,
        "width_ratio": 0.35,
        "position": "bottom_center",
    },
    "fist": {
        "name": "Angry",
        "image": MEME_DIRECTORY / "fist.jpg",
        "duration": 2.0,
        "width_ratio": 0.35,
        "position": "bottom_center",
    },
    "thumbs_up": {
        "name": "Approval",
        "image": MEME_DIRECTORY / "thumbs_up.jpg",
        "duration": 2.0,
        "width_ratio": 0.35,
        "position": "bottom_center",
    },
    "victory": {
        "name": "Celebration",
        "image": MEME_DIRECTORY / "victory.jpg",
        "duration": 2.5,
        "width_ratio": 0.35,
        "position": "bottom_center",
    },
    "pointing": {
        "name": "Pointing",
        "image": MEME_DIRECTORY / "pointing.jpeg",
        "duration": 2.0,
        "width_ratio": 0.22,
        "position": "bottom_center",
    },
}


def get_effect(action: str):
    """Return the effect configuration for an action."""

    return EFFECT_REGISTRY.get(action)
