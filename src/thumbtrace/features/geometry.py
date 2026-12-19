from collections.abc import Mapping
from itertools import combinations
from math import acos, degrees, hypot, isfinite


# MediaPipe fingertip landmark indices.
FINGERTIPS = {
    "thumb": 4,
    "index": 8,
    "middle": 12,
    "ring": 16,
    "pinky": 20,
}

# Three landmarks defining each projected joint angle.
JOINT_ANGLE_TRIPLETS = {
    "thumb_mcp_angle": (1, 2, 3),
    "thumb_ip_angle": (2, 3, 4),

    "index_pip_angle": (5, 6, 7),
    "index_dip_angle": (6, 7, 8),

    "middle_pip_angle": (9, 10, 11),
    "middle_dip_angle": (10, 11, 12),

    "ring_pip_angle": (13, 14, 15),
    "ring_dip_angle": (14, 15, 16),

    "pinky_pip_angle": (17, 18, 19),
    "pinky_dip_angle": (18, 19, 20),
}

PALM_REFERENCE_INDICES = (0, 5, 9, 13, 17)
WRIST_INDEX = 0


def distance_2d(point_a, point_b):
    """Calculate Euclidean distance between two 2D points."""

    return hypot(
        point_a[0] - point_b[0],
        point_a[1] - point_b[1],
    )


def joint_angle_degrees(point_a, point_b, point_c):
    """
    Calculate the projected internal angle at point B.

    Returns an angle in degrees between 0 and 180.
    Returns None if the angle is undefined.
    """

    vector_ba = (
        point_a[0] - point_b[0],
        point_a[1] - point_b[1],
    )

    vector_bc = (
        point_c[0] - point_b[0],
        point_c[1] - point_b[1],
    )

    magnitude_a = hypot(*vector_ba)
    magnitude_c = hypot(*vector_bc)

    if magnitude_a <= 1e-9 or magnitude_c <= 1e-9:
        return None

    dot_product = (
        vector_ba[0] * vector_bc[0]
        + vector_ba[1] * vector_bc[1]
    )

    cosine = dot_product / (magnitude_a * magnitude_c)

    # Protect acos against floating-point rounding errors.
    cosine = max(-1.0, min(1.0, cosine))

    return degrees(acos(cosine))


def compute_geometric_features(
    landmarks: Mapping[int, tuple[float, float]],
) -> dict[str, float | None]:
    """
    Extract per-frame geometric features from 21 hand landmarks.

    Coordinates must be in image pixels.

    Palm width is defined as the distance between landmarks 5 and 17.
    """

    expected_indices = set(range(21))
    actual_indices = set(landmarks)

    if actual_indices != expected_indices:
        missing = sorted(expected_indices - actual_indices)
        extra = sorted(actual_indices - expected_indices)

        raise ValueError(
            f"Invalid landmark indices. Missing: {missing}, Extra: {extra}"
        )

    for index, point in landmarks.items():
        if len(point) != 2 or not all(isfinite(v) for v in point):
            raise ValueError(f"Invalid coordinate at landmark {index}.")

    features = {}

    # ---------------------------------------------------------
    # 1. Palm geometry
    # ---------------------------------------------------------

    palm_width = distance_2d(
        landmarks[5],
        landmarks[17],
    )

    palm_center_x = sum(
        landmarks[index][0]
        for index in PALM_REFERENCE_INDICES
    ) / len(PALM_REFERENCE_INDICES)

    palm_center_y = sum(
        landmarks[index][1]
        for index in PALM_REFERENCE_INDICES
    ) / len(PALM_REFERENCE_INDICES)

    features["palm_width_px"] = palm_width
    features["palm_center_x_px"] = palm_center_x
    features["palm_center_y_px"] = palm_center_y

    valid_scale = palm_width > 1e-6

    # ---------------------------------------------------------
    # 2. Fingertip distances
    # ---------------------------------------------------------

    for finger, tip_index in FINGERTIPS.items():
        tip = landmarks[tip_index]

        wrist_distance = distance_2d(
            tip,
            landmarks[WRIST_INDEX],
        )

        center_distance = distance_2d(
            tip,
            (palm_center_x, palm_center_y),
        )

        features[f"{finger}_tip_to_wrist_px"] = wrist_distance

        features[f"{finger}_tip_to_wrist_palm_ratio"] = (
            wrist_distance / palm_width if valid_scale else None
        )

        features[f"{finger}_tip_to_palm_center_px"] = center_distance

        features[f"{finger}_tip_to_palm_center_ratio"] = (
            center_distance / palm_width if valid_scale else None
        )

    # ---------------------------------------------------------
    # 3. Pairwise fingertip distances
    # ---------------------------------------------------------

    for (finger_a, index_a), (finger_b, index_b) in combinations(
        FINGERTIPS.items(), 2
    ):
        distance = distance_2d(
            landmarks[index_a],
            landmarks[index_b],
        )

        name = f"tip_distance_{finger_a}_{finger_b}"

        features[f"{name}_px"] = distance

        features[f"{name}_palm_ratio"] = (
            distance / palm_width if valid_scale else None
        )

    # ---------------------------------------------------------
    # 4. Projected joint angles
    # ---------------------------------------------------------

    for angle_name, (index_a, index_b, index_c) in (
        JOINT_ANGLE_TRIPLETS.items()
    ):
        features[f"{angle_name}_deg"] = joint_angle_degrees(
            landmarks[index_a],
            landmarks[index_b],
            landmarks[index_c],
        )

    return features
