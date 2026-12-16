from argparse import ArgumentParser
from pathlib import Path

import cv2
import mediapipe as mp


HAND_CONNECTIONS = [
    (0, 1), (0, 5), (5, 9), (9, 13), (13, 17), (0, 17),
    (1, 2), (2, 3), (3, 4),
    (5, 6), (6, 7), (7, 8),
    (9, 10), (10, 11), (11, 12),
    (13, 14), (14, 15), (15, 16),
    (17, 18), (18, 19), (19, 20),
]


def draw_landmarks(image, landmarks):
    height, width = image.shape[:2]

    points = []
    for landmark in landmarks:
        x = round(landmark.x * (width - 1))
        y = round(landmark.y * (height - 1))
        points.append((x, y))

    # Draw connections between landmarks.
    for start, end in HAND_CONNECTIONS:
        cv2.line(
            image,
            points[start],
            points[end],
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

    # Draw each landmark and its index.
    for index, (x, y) in enumerate(points):
        cv2.circle(image, (x, y), 5, (0, 0, 255), -1)
        cv2.putText(
            image,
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
        description="Test MediaPipe Hand Landmarker on an image."
    )
    parser.add_argument("image", type=Path, help="Input image path")
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/hand_landmarker.task"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/tmp/thumbtrace_hand_landmarked.jpg"),
    )
    args = parser.parse_args()

    if not args.model.is_file():
        raise FileNotFoundError(f"Model not found: {args.model}")

    if not args.image.is_file():
        raise FileNotFoundError(f"Input image not found: {args.image}")

    image_bgr = cv2.imread(str(args.image))

    if image_bgr is None:
        raise ValueError(f"Could not read image: {args.image}")

    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image_rgb,
    )

    landmarker = mp.tasks.vision.HandLandmarker.create_from_model_path(
        str(args.model)
    )

    try:
        result = landmarker.detect(mp_image)

        print(f"Detected hands: {len(result.hand_landmarks)}")

        for hand_index, landmarks in enumerate(
            result.hand_landmarks, start=1
        ):
            print(f"\nHand {hand_index}: {len(landmarks)} landmarks")

            for index, landmark in enumerate(landmarks):
                print(
                    f"  {index:02d}: "
                    f"x={landmark.x:.4f}, "
                    f"y={landmark.y:.4f}, "
                    f"z={landmark.z:.4f}"
                )

            draw_landmarks(image_bgr, landmarks)

        if not result.hand_landmarks:
            cv2.putText(
                image_bgr,
                "No hands detected",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2,
            )

        args.output.parent.mkdir(parents=True, exist_ok=True)

        if not cv2.imwrite(str(args.output), image_bgr):
            raise RuntimeError(f"Could not save output: {args.output}")

        print(f"\nOutput saved to: {args.output}")

    finally:
        landmarker.close()


if __name__ == "__main__":
    main()
