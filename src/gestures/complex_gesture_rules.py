
import math


# MediaPipe Pose landmark indices
LEFT_SHOULDER = 11
RIGHT_SHOULDER = 12
LEFT_WRIST = 15
RIGHT_WRIST = 16

# MediaPipe Face Mesh landmark indices
NOSE_TIP = 1


def distance(point_a, point_b):
    """Calculate 2D Euclidean distance between landmarks."""

    return math.hypot(
        point_a.x - point_b.x,
        point_a.y - point_b.y,
    )


def get_hand_center(hand_landmarks):
    """Calculate approximate center of the palm."""

    palm_indices = [0, 5, 9, 13, 17]

    x = sum(
        hand_landmarks[index].x
        for index in palm_indices
    ) / len(palm_indices)

    y = sum(
        hand_landmarks[index].y
        for index in palm_indices
    ) / len(palm_indices)

    return x, y


def detect_both_hands_raised(pose_landmarks):
    """
    Detect whether both wrists are above their respective shoulders.
    """

    if not pose_landmarks:
        return False

    landmarks = pose_landmarks[0]

    left_shoulder = landmarks[LEFT_SHOULDER]
    right_shoulder = landmarks[RIGHT_SHOULDER]

    left_wrist = landmarks[LEFT_WRIST]
    right_wrist = landmarks[RIGHT_WRIST]

    required_landmarks = [
        left_shoulder,
        right_shoulder,
        left_wrist,
        right_wrist,
    ]

    if any(
        landmark.visibility < 0.5
        for landmark in required_landmarks
    ):
        return False

    left_raised = (
        left_wrist.y < left_shoulder.y - 0.05
    )

    right_raised = (
        right_wrist.y < right_shoulder.y - 0.05
    )

    return left_raised and right_raised


def detect_joined_hands(hand_landmarks):
    """
    Detect whether two palms are close together.
    """

    if len(hand_landmarks) < 2:
        return False

    first_center = get_hand_center(
        hand_landmarks[0]
    )

    second_center = get_hand_center(
        hand_landmarks[1]
    )

    palm_distance = math.hypot(
        first_center[0] - second_center[0],
        first_center[1] - second_center[1],
    )

    return palm_distance < 0.12


def detect_covering_nose(
    hand_landmarks,
    face_landmarks,
):
    """
    Detect whether a hand is positioned over the nose region.
    """

    if not hand_landmarks or not face_landmarks:
        return False

    face = face_landmarks[0]

    nose = face[NOSE_TIP]

    # Estimate face width using left and right cheek landmarks.
    face_width = distance(face[234], face[454])

    if face_width <= 0:
        return False

    threshold = face_width * 0.18

    for hand in hand_landmarks:

        # Check palm and finger landmarks.
        relevant_indices = [
            0,  # Wrist
            4,  # Thumb tip
            8,  # Index tip
            12, # Middle tip
            16, # Ring tip
            20, # Pinky tip
        ]

        for index in relevant_indices:

            landmark = hand[index]

            if distance(landmark, nose) < threshold:
                return True

    return False


def detect_complex_gestures(
    hand_landmarks,
    pose_landmarks,
    face_landmarks,
):
    """
    Evaluate all currently implemented complex gestures.

    Returns a dictionary containing boolean detection states.
    """

    return {
        "BOTH_HANDS_RAISED": detect_both_hands_raised(
            pose_landmarks
        ),

        "JOINED_HANDS": detect_joined_hands(
            hand_landmarks
        ),

        "COVERING_NOSE": detect_covering_nose(
            hand_landmarks,
            face_landmarks,
        ),
    }
