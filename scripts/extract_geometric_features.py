from argparse import ArgumentParser
from collections import defaultdict
import csv
from pathlib import Path
import sys

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src"),
)

from thumbtrace.features.geometry import (
    compute_geometric_features,
)


FEATURE_COLUMNS = [
    "palm_width_px",
    "palm_center_x_px",
    "palm_center_y_px",
]

FINGERS = ("thumb", "index", "middle", "ring", "pinky")

for finger in FINGERS:
    FEATURE_COLUMNS.extend([
        f"{finger}_tip_to_wrist_px",
        f"{finger}_tip_to_wrist_palm_ratio",
        f"{finger}_tip_to_palm_center_px",
        f"{finger}_tip_to_palm_center_ratio",
    ])

for i, finger_a in enumerate(FINGERS):
    for finger_b in FINGERS[i + 1:]:
        FEATURE_COLUMNS.extend([
            f"tip_distance_{finger_a}_{finger_b}_px",
            f"tip_distance_{finger_a}_{finger_b}_palm_ratio",
        ])

ANGLE_NAMES = (
    "thumb_mcp_angle",
    "thumb_ip_angle",
    "index_pip_angle",
    "index_dip_angle",
    "middle_pip_angle",
    "middle_dip_angle",
    "ring_pip_angle",
    "ring_dip_angle",
    "pinky_pip_angle",
    "pinky_dip_angle",
)

FEATURE_COLUMNS.extend(
    f"{name}_deg" for name in ANGLE_NAMES
)

OUTPUT_COLUMNS = [
    "frame_index",
    "timestamp_ms",
    "hand_index",
    "feature_status",
    *FEATURE_COLUMNS,
]


def read_frames(path):
    frames = {}

    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        required = {
            "frame_index",
            "timestamp_ms",
            "detected_hands",
        }

        if not required.issubset(reader.fieldnames or []):
            raise ValueError("frames.csv is missing required columns.")

        for row in reader:
            frame_index = int(row["frame_index"])

            if frame_index in frames:
                raise ValueError(f"Duplicate frame index: {frame_index}")

            frames[frame_index] = {
                "timestamp_ms": int(row["timestamp_ms"]),
                "detected_hands": int(row["detected_hands"]),
            }

    return frames


def read_landmarks(path):
    groups = defaultdict(dict)
    timestamps = {}

    required = {
        "frame_index",
        "timestamp_ms",
        "hand_index",
        "landmark_index",
        "x_pixel",
        "y_pixel",
    }

    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        if not required.issubset(reader.fieldnames or []):
            raise ValueError("landmarks.csv is missing required columns.")

        for row in reader:
            frame_index = int(row["frame_index"])
            timestamp_ms = int(row["timestamp_ms"])
            hand_index = int(row["hand_index"])
            landmark_index = int(row["landmark_index"])

            key = (frame_index, hand_index)

            if landmark_index in groups[key]:
                raise ValueError(
                    f"Duplicate landmark {landmark_index} in {key}"
                )

            if key in timestamps and timestamps[key] != timestamp_ms:
                raise ValueError(f"Inconsistent timestamps in group {key}")

            timestamps[key] = timestamp_ms

            groups[key][landmark_index] = (
                float(row["x_pixel"]),
                float(row["y_pixel"]),
            )

    return groups, timestamps


def main():
    parser = ArgumentParser(
        description="Extract geometric features from hand landmarks."
    )

    parser.add_argument("landmarks_csv", type=Path)

    parser.add_argument(
        "--frames-csv",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/tmp/thumbtrace_output/features_per_frame.csv"),
    )

    args = parser.parse_args()

    landmarks_path = args.landmarks_csv.expanduser().resolve()
    frames_path = (
        args.frames_csv.expanduser().resolve()
        if args.frames_csv
        else landmarks_path.with_name("frames.csv")
    )
    output_path = args.output.expanduser().resolve()

    if not landmarks_path.is_file():
        raise FileNotFoundError(landmarks_path)

    if not frames_path.is_file():
        raise FileNotFoundError(frames_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    frames = read_frames(frames_path)
    groups, timestamps = read_landmarks(landmarks_path)

    feature_count = 0
    no_hand_count = 0
    invalid_count = 0
    malformed_count = 0

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=OUTPUT_COLUMNS,
        )

        writer.writeheader()

        for frame_index in sorted(frames):
            frame_info = frames[frame_index]
            frame_timestamp = frame_info["timestamp_ms"]

            hand_keys = sorted(
                key for key in groups if key[0] == frame_index
            )

            if frame_info["detected_hands"] == 0:
                writer.writerow({
                    "frame_index": frame_index,
                    "timestamp_ms": frame_timestamp,
                    "hand_index": "",
                    "feature_status": "no_hand_detected",
                })

                no_hand_count += 1
                continue

            if not hand_keys:
                writer.writerow({
                    "frame_index": frame_index,
                    "timestamp_ms": frame_timestamp,
                    "hand_index": "",
                    "feature_status": "missing_landmark_records",
                })

                malformed_count += 1
                continue

            for key in hand_keys:
                _, hand_index = key
                landmarks = groups[key]

                row = {
                    "frame_index": frame_index,
                    "timestamp_ms": frame_timestamp,
                    "hand_index": hand_index,
                }

                if timestamps[key] != frame_timestamp:
                    row["feature_status"] = "timestamp_mismatch"
                    writer.writerow(row)
                    malformed_count += 1
                    continue

                try:
                    features = compute_geometric_features(landmarks)

                except ValueError:
                    row["feature_status"] = "invalid_landmarks"
                    writer.writerow(row)
                    invalid_count += 1
                    continue

                row.update(features)

                if features["palm_width_px"] <= 1e-6:
                    row["feature_status"] = "invalid_palm_scale"
                    invalid_count += 1
                else:
                    row["feature_status"] = "ok"
                    feature_count += 1

                writer.writerow(row)

    print("\n--- Geometric Feature Extraction ---")
    print("Input frames:", len(frames))
    print("Input hand groups:", len(groups))
    print("Frames with valid features:", feature_count)
    print("Frames without hands:", no_hand_count)
    print("Invalid or incomplete groups:", invalid_count)
    print("Other data-quality issues:", malformed_count)
    print("Feature columns:", len(FEATURE_COLUMNS))
    print("Output:", output_path)


if __name__ == "__main__":
    main()
