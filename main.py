
import time

import cv2

from src.camera.camera_manager import CameraManager
from src.vision.hand_detector import HandDetector
from src.vision.vision_manager import VisionManager


def main():
    camera = CameraManager(camera_index=0)

    if not camera.start():
        return

    hand_detector = None

    try:
        hand_detector = HandDetector(num_hands=2)
        vision_manager = VisionManager()

        print("[INFO] MemeMotion hand tracking started.")
        print("[INFO] Show your hands to the camera.")
        print("[INFO] Press Q to exit.")

        start_time = time.monotonic()

        while True:
            success, frame = camera.get_frame()

            if not success:
                print("[ERROR] Failed to capture frame.")
                break

            frame = cv2.flip(frame, 1)

            # MediaPipe VIDEO mode requires increasing timestamps.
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

            cv2.putText(
                frame,
                f"Hands detected: {hand_count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            cv2.imshow("MemeMotion | Hand Tracking", frame)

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
