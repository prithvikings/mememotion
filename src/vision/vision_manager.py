
import cv2
import mediapipe as mp


class VisionManager:
    """Draws detected hand landmarks on webcam frames."""

    HAND_CONNECTIONS = (
        mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS
    )

    @staticmethod
    def draw_hand_landmarks(frame, detection_result):
        height, width, _ = frame.shape

        for hand_landmarks in detection_result.hand_landmarks:
            # Draw landmark points.
            for landmark in hand_landmarks:
                x = int(landmark.x * width)
                y = int(landmark.y * height)

                cv2.circle(
                    frame,
                    (x, y),
                    5,
                    (0, 255, 0),
                    -1,
                )

            # Draw connections between landmarks.
            for connection in VisionManager.HAND_CONNECTIONS:
                start = hand_landmarks[connection.start]
                end = hand_landmarks[connection.end]

                start_point = (
                    int(start.x * width),
                    int(start.y * height),
                )
                end_point = (
                    int(end.x * width),
                    int(end.y * height),
                )

                cv2.line(
                    frame,
                    start_point,
                    end_point,
                    (255, 0, 255),
                    2,
                )

        return frame
