
import cv2


class CameraManager:
    """Handles webcam initialization, frame capture, and cleanup."""

    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.camera = None

    def start(self) -> bool:
        """Initialize the webcam."""
        self.camera = cv2.VideoCapture(self.camera_index)

        if not self.camera.isOpened():
            print("[ERROR] Unable to access webcam.")
            self.camera.release()
            self.camera = None
            return False

        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        print("[INFO] Webcam initialized successfully.")
        return True

    def get_frame(self):
        """Capture and return the next webcam frame."""
        if self.camera is None:
            return False, None

        return self.camera.read()

    def stop(self):
        """Release webcam resources."""
        if self.camera is not None:
            self.camera.release()
            self.camera = None

        cv2.destroyAllWindows()
        print("[INFO] Webcam released.")
