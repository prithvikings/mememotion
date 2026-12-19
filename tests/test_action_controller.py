
from src.core.action_controller import ActionController


def test_action_triggers_on_gesture_change():
    controller = ActionController()

    state = {
        "gesture": "OPEN_PALM",
        "changed": True,
    }

    event = controller.process(state)

    assert event is not None
    assert event["action"] == "open_palm"


def test_action_does_not_repeat_while_holding_gesture():
    controller = ActionController()

    state = {
        "gesture": "FIST",
        "changed": True,
    }

    first_event = controller.process(state)

    state["changed"] = False

    second_event = controller.process(state)

    assert first_event is not None
    assert second_event is None


def test_unrecognized_gesture_does_not_trigger():
    controller = ActionController()

    state = {
        "gesture": None,
        "changed": True,
    }

    assert controller.process(state) is None


def test_cooldown_prevents_repeated_trigger():
    controller = ActionController(cooldown_seconds=0.8)

    controller.last_triggered["OPEN_PALM"] = time_now = (
        __import__("time").monotonic()
    )

    state = {
        "gesture": "OPEN_PALM",
        "changed": True,
    }

    event = controller.process(state)

    assert event is None
