
import time

import cv2

from src.camera.camera_manager import CameraManager
from src.vision.hand_detector import HandDetector
from src.vision.vision_manager import VisionManager
from src.gestures.gesture_engine import GestureEngine
from src.gestures.gesture_rules import get_finger_states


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

        print("[INFO] MemeMotion gesture recognition started.")
        print("[INFO] Show your hand to the camera.")
        print("[INFO] Supported gestures:")
        print("       - Open Palm")
        print("       - Fist")
        print("       - Thumbs Up")
        print("       - Victory")
        print("       - Pointing")
        print("[INFO] Press Q to exit.")

        start_time = time.monotonic()

        while True:
            success, frame = camera.get_frame()

            if not success:
                print("[ERROR] Failed to capture frame.")
                break

            # Mirror the webcam frame.
            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            # Detect hand landmarks.
            detection_result = hand_detector.detect(
                frame,
                timestamp_ms,
            )

            # Draw detected landmarks.
            frame = vision_manager.draw_hand_landmarks(
                frame,
                detection_result,
            )

            hand_count = len(detection_result.hand_landmarks)

            # Default diagnostic message.
            finger_debug = "No hand detected"

            if hand_count > 0:
                # Use the first detected hand.
                landmarks = detection_result.hand_landmarks[0]

                # Get individual finger extension states.
                finger_states = get_finger_states(landmarks)

                # Process gesture recognition.
                gesture_state = gesture_engine.process(landmarks)

                finger_debug = " ".join(
                    f"{finger[0].upper()}:{int(state)}"
                    for finger, state in finger_states.items()
                )

            else:
                # Pass None when no hand is detected.
                gesture_state = gesture_engine.process(None)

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
                0.9,
                (0, 255, 255),
                2,
            )

            # Display individual finger states.
            cv2.putText(
                frame,
                f"Fingers: {finger_debug}",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2,
            )

            cv2.imshow(
                "MemeMotion | Gesture Recognition",
                frame,
            )

            # Exit when Q is pressed.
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
