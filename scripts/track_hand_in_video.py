from argparse import ArgumentParser
import csv
from pathlib import Path
import sys

import cv2

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src"),
)

from thumbtrace.video.reader import VideoReader
from thumbtrace.tracking.hand_tracker import HandTracker


HAND_CONNECTIONS = [
    (0, 1), (0, 5), (5, 9), (9, 13), (13, 17), (0, 17),
    (1, 2), (2, 3), (3, 4),
    (5, 6), (6, 7), (7, 8),
    (9, 10), (10, 11), (11, 12),
    (13, 14), (14, 15), (15, 16),
    (17, 18), (18, 19), (19, 20),
]


def draw_hand(frame, landmarks):
    """Draw hand landmarks and connections on a BGR frame."""

    height, width = frame.shape[:2]

    points = [
        (
            round(landmark.x * (width - 1)),
            round(landmark.y * (height - 1)),
        )
        for landmark in landmarks
    ]

    for start, end in HAND_CONNECTIONS:
        cv2.line(
            frame,
            points[start],
            points[end],
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

    for index, (x, y) in enumerate(points):
        cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

        cv2.putText(
            frame,
            str(index),
            (x + 5, y - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )


def main():
    parser = ArgumentParser(
        description="Track hand landmarks throughout a video."
    )

    parser.add_argument("video", type=Path)
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/hand_landmarker.task"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("/tmp/thumbtrace_output"),
    )

    args = parser.parse_args()

    video_path = args.video.expanduser().resolve()
    model_path = args.model.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()

    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    if not model_path.is_file():
        raise FileNotFoundError(f"Model not found: {model_path}")

    output_dir.mkdir(parents=True, exist_ok=True)

    video_output = output_dir / "thumbtrace_annotated.mp4"
    frames_csv = output_dir / "frames.csv"
    landmarks_csv = output_dir / "landmarks.csv"

    writer = None

    total_frames = 0
    frames_with_hands = 0
    total_hand_detections = 0
    total_landmark_records = 0

    try:
        with VideoReader(video_path) as reader:
            metadata = reader.metadata

            width = metadata.width
            height = metadata.height

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")

            writer = cv2.VideoWriter(
                str(video_output),
                fourcc,
                metadata.fps,
                (width, height),
            )

            if not writer.isOpened():
                raise RuntimeError(
                    "Could not initialize the output video writer."
                )

            with (
                open(frames_csv, "w", newline="", encoding="utf-8") as frame_file,
                open(landmarks_csv, "w", newline="", encoding="utf-8") as landmark_file,
                HandTracker(model_path=model_path) as tracker,
            ):
                frame_writer = csv.DictWriter(
                    frame_file,
                    fieldnames=[
                        "frame_index",
                        "timestamp_ms",
                        "detected_hands",
                    ],
                )

                landmark_writer = csv.DictWriter(
                    landmark_file,
                    fieldnames=[
                        "frame_index",
                        "timestamp_ms",
                        "hand_index",
                        "landmark_index",
                        "x_norm",
                        "y_norm",
                        "z_norm",
                        "x_pixel",
                        "y_pixel",
                    ],
                )

                frame_writer.writeheader()
                landmark_writer.writeheader()

                for frame in reader:
                    result = tracker.process_frame(
                        frame.image_bgr,
                        frame.timestamp_ms,
                    )

                    annotated_frame = frame.image_bgr.copy()

                    detected_hands = len(result.hand_landmarks)

                    total_frames += 1
                    total_hand_detections += detected_hands

                    if detected_hands > 0:
                        frames_with_hands += 1

                    frame_writer.writerow({
                        "frame_index": frame.index,
                        "timestamp_ms": frame.timestamp_ms,
                        "detected_hands": detected_hands,
                    })

                    for hand_index, hand_landmarks in enumerate(
                        result.hand_landmarks
                    ):
                        draw_hand(annotated_frame, hand_landmarks)

                        for landmark_index, landmark in enumerate(
                            hand_landmarks
                        ):
                            x_pixel = round(
                                landmark.x * (width - 1)
                            )
                            y_pixel = round(
                                landmark.y * (height - 1)
                            )

                            landmark_writer.writerow({
                                "frame_index": frame.index,
                                "timestamp_ms": frame.timestamp_ms,
                                "hand_index": hand_index,
                                "landmark_index": landmark_index,
                                "x_norm": landmark.x,
                                "y_norm": landmark.y,
                                "z_norm": landmark.z,
                                "x_pixel": x_pixel,
                                "y_pixel": y_pixel,
                            })

                            total_landmark_records += 1

                    writer.write(annotated_frame)

                    if total_frames % 30 == 0:
                        print(
                            f"Processed: {total_frames} / "
                            f"{metadata.frame_count} frames"
                        )

    finally:
        if writer is not None:
            writer.release()

    coverage = (
        frames_with_hands / total_frames * 100
        if total_frames else 0
    )

    print("\n--- Video Tracking Report ---")
    print("Processed frames:", total_frames)
    print("Frames containing hands:", frames_with_hands)
    print("Total hand detections:", total_hand_detections)
    print("Landmark records:", total_landmark_records)
    print(f"Tracking coverage: {coverage:.2f}%")

    print("\n--- Generated Files ---")
    print("Annotated video:", video_output)
    print("Frame metadata:", frames_csv)
    print("Landmark data:", landmarks_csv)


if __name__ == "__main__":
    main()
