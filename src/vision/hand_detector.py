
import mediapipe as mp

from pathlib import Path


class HandDetector:
    """Detects hand landmarks using MediaPipe Hand Landmarker."""

    def __init__(
        self,
        model_path: str = "models/hand_landmarker.task",
        num_hands: int = 2,
        min_detection_confidence: float = 0.5,
        min_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ):
        self.model_path = Path(model_path)
        self.landmarker = None

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Hand model not found: {self.model_path.resolve()}"
            )

        base_options = mp.tasks.BaseOptions(
            model_asset_path=str(self.model_path.resolve())
        )

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_presence_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

        self.landmarker = (
            mp.tasks.vision.HandLandmarker.create_from_options(options)
        )

    def detect(self, frame, timestamp_ms: int):
        """Detect hands in a BGR OpenCV frame."""
        rgb_frame = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=__import__("cv2").cvtColor(
                frame, __import__("cv2").COLOR_BGR2RGB
            ),
        )

        return self.landmarker.detect_for_video(
            rgb_frame,
            timestamp_ms,
        )

    def close(self):
        """Release MediaPipe resources."""
        if self.landmarker is not None:
            self.landmarker.close()
            self.landmarker = None
