
import time

import cv2

from src.camera.camera_manager import CameraManager
from src.vision.hand_detector import HandDetector
from src.vision.vision_manager import VisionManager

from src.gestures.gesture_engine import GestureEngine
from src.gestures.gesture_rules import get_finger_states

from src.core.action_controller import ActionController
from src.core.effect_manager import EffectManager


WINDOW_NAME = "MemeMotion | Automatic Mode"


def main():
    camera = CameraManager(camera_index=0)

    if not camera.start():
        return

    hand_detector = None

    try:
        # Initialize application components.
        hand_detector = HandDetector(num_hands=2)

        vision_manager = VisionManager()

        gesture_engine = GestureEngine(
            stable_frames=5,
            history_size=7,
        )

        action_controller = ActionController(
            cooldown_seconds=0.8,
        )

        effect_manager = EffectManager()

        # Initialize fullscreen OpenCV window.
        cv2.namedWindow(
            WINDOW_NAME,
            cv2.WINDOW_NORMAL,
        )

        cv2.setWindowProperty(
            WINDOW_NAME,
            cv2.WND_PROP_FULLSCREEN,
            cv2.WINDOW_FULLSCREEN,
        )

        print("=" * 45)
        print("          MEMEMOTION STARTED")
        print("=" * 45)

        print("[INFO] Automatic gesture mode enabled.")
        print("[INFO] Fullscreen mode enabled.")
        print("[INFO] Hand tracking initialized.")
        print("[INFO] Gesture recognition initialized.")
        print("[INFO] Action controller initialized.")
        print("[INFO] Effects engine initialized.")

        print("\n[INFO] Supported gestures:")
        print("       1. Open Palm")
        print("       2. Fist")
        print("       3. Thumbs Up")
        print("       4. Victory")
        print("       5. Pointing")

        print("\n[INFO] Press Q to exit.")
        print("=" * 45)

        start_time = time.monotonic()

        last_action_text = "Waiting"
        last_action_time = 0.0

        while True:

            # ----------------------------------
            # 1. Capture webcam frame
            # ----------------------------------

            success, frame = camera.get_frame()

            if not success:
                print("[ERROR] Failed to capture webcam frame.")
                break

            # Mirror webcam frame.
            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            # ----------------------------------
            # 2. Detect hand landmarks
            # ----------------------------------

            detection_result = hand_detector.detect(
                frame,
                timestamp_ms,
            )

            frame = vision_manager.draw_hand_landmarks(
                frame,
                detection_result,
            )

            hand_count = len(
                detection_result.hand_landmarks
            )

            finger_debug = "No hand detected"

            # ----------------------------------
            # 3. Recognize gestures
            # ----------------------------------

            if hand_count > 0:

                # Use the first detected hand.
                landmarks = detection_result.hand_landmarks[0]

                finger_states = get_finger_states(
                    landmarks
                )

                gesture_state = gesture_engine.process(
                    landmarks
                )

                finger_debug = " ".join(
                    f"{finger[0].upper()}:{int(state)}"
                    for finger, state in finger_states.items()
                )

            else:
                gesture_state = gesture_engine.process(None)

            gesture_name = (
                gesture_state["gesture"] or "NO GESTURE"
            )

            # ----------------------------------
            # 4. Convert gestures into actions
            # ----------------------------------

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

                # ----------------------------------
                # 5. Trigger visual effect
                # ----------------------------------

                effect_manager.trigger(action_event)

            # ----------------------------------
            # 6. Display application information
            # ----------------------------------

            cv2.putText(
                frame,
                f"Hands detected: {hand_count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                frame,
                f"Gesture: {gesture_name}",
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )

            cv2.putText(
                frame,
                f"Fingers: {finger_debug}",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2,
            )

            # Display most recent action.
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

            # ----------------------------------
            # 7. Render active meme effects
            # ----------------------------------

            frame = effect_manager.render(frame)

            # ----------------------------------
            # 8. Display final webcam frame
            # ----------------------------------

            cv2.imshow(WINDOW_NAME, frame)

            # Exit on Q.
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        print("\n[INFO] Application interrupted.")

    except Exception as error:
        print(f"\n[ERROR] Application failed: {error}")
        raise

    finally:
        if hand_detector is not None:
            hand_detector.close()

        camera.stop()

        print("[INFO] MemeMotion shut down successfully.")


if __name__ == "__main__":
    main()
