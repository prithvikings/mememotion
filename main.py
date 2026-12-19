
import time

import cv2

from src.camera.camera_manager import CameraManager
from src.vision.hand_detector import HandDetector
from src.vision.vision_manager import VisionManager

from src.gestures.gesture_engine import GestureEngine
from src.gestures.gesture_rules import get_finger_states

from src.core.action_controller import ActionController


def main():
    camera = CameraManager(camera_index=0)

    if not camera.start():
        return

    hand_detector = None

    try:
        hand_detector = HandDetector(num_hands=2)

        vision_manager = VisionManager()

        gesture_engine = GestureEngine(
            stable_frames=5,
            history_size=7,
        )

        action_controller = ActionController(
            cooldown_seconds=0.8,
        )

        print("[INFO] MemeMotion started.")
        print("[INFO] Automatic gesture mode enabled.")
        print("[INFO] Show your hand to trigger actions.")
        print("[INFO] Press Q to exit.")

        start_time = time.monotonic()

        last_action_text = "None"
        last_action_time = 0.0

        while True:
            success, frame = camera.get_frame()

            if not success:
                print("[ERROR] Failed to capture frame.")
                break

            # Mirror webcam frame.
            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            # Detect hand landmarks.
            detection_result = hand_detector.detect(
                frame,
                timestamp_ms,
            )

            # Draw landmarks.
            frame = vision_manager.draw_hand_landmarks(
                frame,
                detection_result,
            )

            hand_count = len(detection_result.hand_landmarks)

            finger_debug = "No hand detected"

            # Process the first detected hand.
            if hand_count > 0:
                landmarks = detection_result.hand_landmarks[0]

                finger_states = get_finger_states(landmarks)

                gesture_state = gesture_engine.process(
                    landmarks
                )

                finger_debug = " ".join(
                    f"{finger[0].upper()}:{int(state)}"
                    for finger, state in finger_states.items()
                )

            else:
                gesture_state = gesture_engine.process(None)

            # Convert stable gesture transitions into actions.
            action_event = action_controller.process(
                gesture_state
            )

            if action_event is not None:
                last_action_text = action_event["action"]
                last_action_time = time.monotonic()

                print(
                    f"[ACTION] {action_event['gesture']} "
                    f"-> {action_event['action']}"
                )

            gesture_name = (
                gesture_state["gesture"] or "NO GESTURE"
            )

            # Display hand count.
            cv2.putText(
                frame,
                f"Hands detected: {hand_count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # Display recognized gesture.
            cv2.putText(
                frame,
                f"Gesture: {gesture_name}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )

            # Display finger states.
            cv2.putText(
                frame,
                f"Fingers: {finger_debug}",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2,
            )

            # Display the most recently triggered action.
            if time.monotonic() - last_action_time < 2.0:
                action_text = f"Action: {last_action_text}"
            else:
                action_text = "Action: Waiting"

            cv2.putText(
                frame,
                action_text,
                (20, 160),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 165, 255),
                2,
            )

            cv2.imshow(
                "MemeMotion | Automatic Mode",
                frame,
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        print("\n[INFO] Application interrupted.")

    finally:
        if hand_detector is not None:
            hand_detector.close()

        camera.stop()


if __name__ == "__main__":
    main()
