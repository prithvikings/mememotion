
import math


# MediaPipe Pose landmark indices
LEFT_SHOULDER = 11
RIGHT_SHOULDER = 12
LEFT_WRIST = 15
RIGHT_WRIST = 16

# MediaPipe Face Mesh landmark indices
NOSE_TIP = 1
LEFT_CHEEK = 234
RIGHT_CHEEK = 454

# Approximate center of the mouth
UPPER_LIP = 13
LOWER_LIP = 14

# Hand landmark indices
WRIST = 0
THUMB_TIP = 4
INDEX_TIP = 8
MIDDLE_TIP = 12
RING_TIP = 16
PINKY_TIP = 20

HAND_TIPS = [
    THUMB_TIP,
    INDEX_TIP,
    MIDDLE_TIP,
    RING_TIP,
    PINKY_TIP,
]


def distance(point_a, point_b):
    """Calculate normalized 2D Euclidean distance."""

    return math.hypot(
        point_a.x - point_b.x,
        point_a.y - point_b.y,
    )


def get_hand_center(hand_landmarks):
    """Calculate approximate palm center."""

    palm_indices = [0, 5, 9, 13, 17]

    x = sum(hand_landmarks[i].x for i in palm_indices) / 5
    y = sum(hand_landmarks[i].y for i in palm_indices) / 5

    return x, y


def get_face_width(face):
    """Estimate face width using cheek landmarks."""

    return distance(face[LEFT_CHEEK], face[RIGHT_CHEEK])


def get_mouth_center(face):
    """Estimate center of the mouth."""

    upper = face[UPPER_LIP]
    lower = face[LOWER_LIP]

    return (
        (upper.x + lower.x) / 2,
        (upper.y + lower.y) / 2,
    )


def detect_both_hands_raised(pose_landmarks):
    """Detect both wrists above their respective shoulders."""

    if not pose_landmarks:
        return False

    landmarks = pose_landmarks[0]

    required = [
        landmarks[LEFT_SHOULDER],
        landmarks[RIGHT_SHOULDER],
        landmarks[LEFT_WRIST],
        landmarks[RIGHT_WRIST],
    ]

    if any(
        landmark.visibility < 0.5
        for landmark in required
    ):
        return False

    left_raised = (
        landmarks[LEFT_WRIST].y
        < landmarks[LEFT_SHOULDER].y - 0.05
    )

    right_raised = (
        landmarks[RIGHT_WRIST].y
        < landmarks[RIGHT_SHOULDER].y - 0.05
    )

    return left_raised and right_raised


def detect_joined_hands(hand_landmarks):
    """Detect two palms positioned close together."""

    if len(hand_landmarks) < 2:
        return False

    first = get_hand_center(hand_landmarks[0])
    second = get_hand_center(hand_landmarks[1])

    palm_distance = math.hypot(
        first[0] - second[0],
        first[1] - second[1],
    )

    return palm_distance < 0.12


def detect_covering_nose(hand_landmarks, face_landmarks):
    """Detect hand landmarks positioned over the nose."""

    if not hand_landmarks or not face_landmarks:
        return False

    face = face_landmarks[0]
    nose = face[NOSE_TIP]

    face_width = get_face_width(face)

    if face_width <= 0:
        return False

    threshold = face_width * 0.18

    for hand in hand_landmarks:
        relevant_indices = [
            WRIST,
            *HAND_TIPS,
        ]

        for index in relevant_indices:
            if distance(hand[index], nose) < threshold:
                return True

    return False


def detect_finger_near_mouth(hand_landmarks, face_landmarks):
    """
    Detect a fingertip close to the mouth.

    This detects proximity, not an actual biting action.
    """

    if not hand_landmarks or not face_landmarks:
        return False

    face = face_landmarks[0]

    mouth_x, mouth_y = get_mouth_center(face)
    face_width = get_face_width(face)

    if face_width <= 0:
        return False

    threshold = face_width * 0.20

    for hand in hand_landmarks:
        for index in HAND_TIPS:
            fingertip = hand[index]

            mouth_distance = math.hypot(
                fingertip.x - mouth_x,
                fingertip.y - mouth_y,
            )

            if mouth_distance < threshold:
                return True

    return False


def detect_tongue_out(face_blendshapes):
    """
    Experimental tongue-out detector.

    Only works if the model provides a tongueOut blendshape.
    Standard MediaPipe Face Landmarker models generally do
    not expose this category, so this may always return False.
    """

    if not face_blendshapes:
        return False

    for category in face_blendshapes[0]:
        if (
            category.category_name.lower() == "tongueout"
            and category.score >= 0.65
        ):
            return True

    return False


def detect_complex_gestures(
    hand_landmarks,
    pose_landmarks,
    face_landmarks,
    face_blendshapes=None,
):
    """Evaluate all five complex gesture rules."""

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

        "FINGER_NEAR_MOUTH": detect_finger_near_mouth(
            hand_landmarks,
            face_landmarks,
        ),

        "TONGUE_OUT": detect_tongue_out(
            face_blendshapes
        ),
    }
