
import time

import cv2

from src.camera.camera_manager import CameraManager
from src.vision.hand_detector import HandDetector
from src.vision.pose_detector import PoseDetector
from src.vision.face_detector import FaceDetector

from src.gestures.complex_gesture_engine import (
    ComplexGestureEngine,
)


WINDOW_NAME = "MemeMotion | Complex Gesture Testing"


def main():
    camera = CameraManager(camera_index=0)

    if not camera.start():
        return

    hand_detector = None
    pose_detector = None
    face_detector = None

    try:
        hand_detector = HandDetector(num_hands=2)
        pose_detector = PoseDetector()
        face_detector = FaceDetector()

        gesture_engine = ComplexGestureEngine(
            stable_frames=5,
            history_size=7,
        )

        cv2.namedWindow(
            WINDOW_NAME,
            cv2.WINDOW_NORMAL,
        )

        print("[INFO] Complex gesture testing started.")
        print("[INFO] Test these gestures:")
        print("       1. Both Hands Raised")
        print("       2. Joined Hands")
        print("       3. Covering Nose")
        print("[INFO] Press Q to exit.")

        start_time = time.monotonic()

        while True:
            success, frame = camera.get_frame()

            if not success:
                print("[ERROR] Camera frame unavailable.")
                break

            frame = cv2.flip(frame, 1)

            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            # Run all three detectors.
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

            # Process complex gestures.
            gesture_state = gesture_engine.process(
                hands,
                poses,
                faces,
                face_blendshapes,     
            )

            active = gesture_state["active"]

            # Display detection information.
            cv2.putText(
                frame,
                f"Hands: {len(hands)}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                frame,
                f"Pose: {len(poses) > 0}",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
            )

            cv2.putText(
                frame,
                f"Face: {len(faces) > 0}",
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2,
            )

            # Display individual complex gestures.
            gesture_labels = [
                ("BOTH_HANDS_RAISED", "Both Hands Raised"),
                ("JOINED_HANDS", "Joined Hands"),
                ("COVERING_NOSE", "Covering Nose"),
                ("FINGER_NEAR_MOUTH", "Finger Near Mouth"),
                ("TONGUE_OUT", "Tongue Out"),
            ]

            for index, (key, label) in enumerate(
                gesture_labels
            ):
                detected = key in active

                color = (
                    (0, 255, 0)
                    if detected
                    else (150, 150, 150)
                )

                status = "DETECTED" if detected else "NOT DETECTED"

                cv2.putText(
                    frame,
                    f"{label}: {status}",
                    (20, 165 + index * 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    color,
                    2,
                )

            # Log new gesture activations.
            for gesture in gesture_state["triggered"]:
                print(f"[COMPLEX GESTURE] {gesture}")

            cv2.imshow(WINDOW_NAME, frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        print("\n[INFO] Testing interrupted.")

    finally:
        if hand_detector is not None:
            hand_detector.close()

        if pose_detector is not None:
            pose_detector.close()

        if face_detector is not None:
            face_detector.close()

        camera.stop()

        print("[INFO] Complex gesture testing stopped.")


if __name__ == "__main__":
    main()
