
import time

import cv2

from src.camera.camera_manager import CameraManager
from src.vision.hand_detector import HandDetector
from src.vision.vision_manager import VisionManager
from src.gestures.gesture_engine import GestureEngine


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
        print("[INFO] Try showing these gestures:")
        print("       Open Palm, Fist, Thumbs Up, Victory, Pointing")
        print("[INFO] Press Q to exit.")

        start_time = time.monotonic()

        while True:
            success, frame = camera.get_frame()

            if not success:
                print("[ERROR] Failed to capture frame.")
                break

            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            detection_result = hand_detector.detect(
                frame,
                timestamp_ms,
            )

            frame = vision_manager.draw_hand_landmarks(
                frame,
                detection_result,
            )

            hand_count = len(detection_result.hand_landmarks)

            if hand_count > 0:
                gesture_state = gesture_engine.process(
                    detection_result.hand_landmarks[0]
                )
            else:
                gesture_state = gesture_engine.process(None)

            gesture_name = (
                gesture_state["gesture"] or "NO GESTURE"
            )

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
                0.9,
                (0, 255, 255),
                2,
            )

            cv2.imshow("MemeMotion | Gesture Recognition", frame)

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
