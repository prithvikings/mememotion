
import time

import cv2

from src.camera.camera_manager import CameraManager

from src.vision.hand_detector import HandDetector
from src.vision.pose_detector import PoseDetector
from src.vision.face_detector import FaceDetector
from src.vision.vision_manager import VisionManager

from src.gestures.gesture_engine import GestureEngine
from src.gestures.gesture_rules import get_finger_states
from src.gestures.complex_gesture_engine import ComplexGestureEngine

from src.core.action_controller import ActionController
from src.core.effect_manager import EffectManager


WINDOW_NAME = "MemeMotion | Automatic Mode"


def main():
    camera = CameraManager(camera_index=0)

    if not camera.start():
        return

    hand_detector = None
    pose_detector = None
    face_detector = None

    try:
        # ----------------------------------
        # 1. Initialize detectors
        # ----------------------------------

        hand_detector = HandDetector(num_hands=2)
        pose_detector = PoseDetector()
        face_detector = FaceDetector()

        vision_manager = VisionManager()

        # ----------------------------------
        # 2. Initialize gesture engines
        # ----------------------------------

        gesture_engine = GestureEngine(
            stable_frames=5,
            history_size=7,
        )

        complex_gesture_engine = ComplexGestureEngine(
            stable_frames=5,
            release_frames=3,
            history_size=7,
        )

        # ----------------------------------
        # 3. Initialize action and effects
        # ----------------------------------

        action_controller = ActionController(
            cooldown_seconds=0.8,
        )

        effect_manager = EffectManager()

        # ----------------------------------
        # 4. Initialize fullscreen window
        # ----------------------------------

        cv2.namedWindow(
            WINDOW_NAME,
            cv2.WINDOW_NORMAL,
        )

        cv2.setWindowProperty(
            WINDOW_NAME,
            cv2.WND_PROP_FULLSCREEN,
            cv2.WINDOW_FULLSCREEN,
        )

        # ----------------------------------
        # 5. Application startup information
        # ----------------------------------

        print("=" * 50)
        print("              MEMEMOTION STARTED")
        print("=" * 50)

        print("[INFO] Automatic gesture mode enabled.")
        print("[INFO] Fullscreen mode enabled.")
        print("[INFO] Hand detection initialized.")
        print("[INFO] Pose detection initialized.")
        print("[INFO] Face detection initialized.")
        print("[INFO] Basic gesture engine initialized.")
        print("[INFO] Complex gesture engine initialized.")
        print("[INFO] Action controller initialized.")
        print("[INFO] Effects engine initialized.")

        print("\n[INFO] BASIC GESTURES")
        print("       1. Open Palm")
        print("       2. Fist")
        print("       3. Thumbs Up")
        print("       4. Victory")
        print("       5. Pointing")

        print("\n[INFO] COMPLEX GESTURES")
        print("       6. Both Hands Raised")
        print("       7. Joined Hands")
        print("       8. Covering Nose")
        print("       9. Finger Near Mouth")
        print("      10. Tongue Out (Experimental)")

        print("\n[INFO] Press Q to exit.")
        print("=" * 50)

        start_time = time.monotonic()

        last_action_text = "Waiting"
        last_action_time = 0.0

        # ----------------------------------
        # 6. Main application loop
        # ----------------------------------

        while True:

            # Capture webcam frame.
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
            # 7. Run all vision detectors
            # ----------------------------------

            hand_result = hand_detector.detect(
                frame,
                timestamp_ms,
            )

            pose_result = pose_detector.detect(
                frame,
                timestamp_ms,
            )

            face_result = face_detector.detect(
                frame,
                timestamp_ms,
            )

            # Extract landmarks.
            hands = hand_result.hand_landmarks
            poses = pose_result.pose_landmarks
            faces = face_result.face_landmarks

            face_blendshapes = face_result.face_blendshapes

            hand_count = len(hands)
            pose_detected = len(poses) > 0
            face_detected = len(faces) > 0

            # Draw hand landmarks.
            frame = vision_manager.draw_hand_landmarks(
                frame,
                hand_result,
            )

            # ----------------------------------
            # 8. Process basic gestures
            # ----------------------------------

            finger_debug = "No hand detected"

            if hand_count > 0:

                # Use first detected hand for basic gestures.
                landmarks = hands[0]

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
            # 9. Process complex gestures
            # ----------------------------------

            complex_gesture_state = complex_gesture_engine.process(
                hands,
                poses,
                faces,
                face_blendshapes,
            )

            active_complex_gestures = (
                complex_gesture_state["active"]
            )

            # ----------------------------------
            # 10. Convert gestures into actions
            # ----------------------------------

            basic_action_event = action_controller.process(
                gesture_state
            )

            complex_action_events = (
                action_controller.process_complex(
                    complex_gesture_state
                )
            )

            # Complex gestures take priority when both
            # systems trigger during the same frame.
            if complex_action_events:
                selected_events = complex_action_events

            elif basic_action_event is not None:
                selected_events = [basic_action_event]

            else:
                selected_events = []

            # Trigger selected effects.
            for action_event in selected_events:

                last_action_text = action_event["action"]
                last_action_time = time.monotonic()

                print(
                    f"[ACTION] {action_event['gesture']} "
                    f"-> {action_event['action']}"
                )

                effect_manager.trigger(action_event)

            # ----------------------------------
            # 11. Display vision information
            # ----------------------------------

            cv2.putText(
                frame,
                f"Hands: {hand_count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                frame,
                f"Pose: {'Detected' if pose_detected else 'Not Detected'}",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2,
            )

            cv2.putText(
                frame,
                f"Face: {'Detected' if face_detected else 'Not Detected'}",
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2,
            )

            # ----------------------------------
            # 12. Display basic gesture
            # ----------------------------------

            cv2.putText(
                frame,
                f"Gesture: {gesture_name}",
                (20, 150),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 255),
                2,
            )

            cv2.putText(
                frame,
                f"Fingers: {finger_debug}",
                (20, 185),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 0),
                2,
            )

            # ----------------------------------
            # 13. Display active complex gestures
            # ----------------------------------

            complex_text = (
                ", ".join(sorted(active_complex_gestures))
                if active_complex_gestures
                else "None"
            )

            cv2.putText(
                frame,
                f"Complex: {complex_text}",
                (20, 225),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 200, 0),
                2,
            )

            # ----------------------------------
            # 14. Display most recent action
            # ----------------------------------

            if time.monotonic() - last_action_time < 2.0:
                action_text = f"Action: {last_action_text}"
            else:
                action_text = "Action: Waiting"

            cv2.putText(
                frame,
                action_text,
                (20, 265),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 165, 255),
                2,
            )

            # ----------------------------------
            # 15. Render active meme effect
            # ----------------------------------

            frame = effect_manager.render(frame)

            # ----------------------------------
            # 16. Display final frame
            # ----------------------------------

            cv2.imshow(WINDOW_NAME, frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        print("\n[INFO] Application interrupted.")

    except Exception as error:
        print(f"\n[ERROR] Application failed: {error}")
        raise

    finally:
        # Release all MediaPipe resources.
        if hand_detector is not None:
            hand_detector.close()

        if pose_detector is not None:
            pose_detector.close()

        if face_detector is not None:
            face_detector.close()

        camera.stop()

        cv2.destroyAllWindows()

        print("[INFO] MemeMotion shut down successfully.")


if __name__ == "__main__":
    main()
