
import cv2

from src.camera.camera_manager import CameraManager


def main():
    camera = CameraManager(camera_index=0)

    if not camera.start():
        return

    print("[INFO] Starting MemeMotion...")
    print("[INFO] Press Q to exit.")

    try:
        while True:
            success, frame = camera.get_frame()

            if not success:
                print("[ERROR] Failed to capture frame.")
                break

            # Mirror the webcam feed for a natural preview.
            frame = cv2.flip(frame, 1)

            cv2.imshow("MemeMotion | Live Camera", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        print("\n[INFO] Application interrupted.")

    finally:
        camera.stop()


if __name__ == "__main__":
    main()
