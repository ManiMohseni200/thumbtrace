from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision


class HandTracker:
    """Track hand landmarks across sequential video frames."""

    def __init__(
        self,
        model_path: str | Path,
        num_hands: int = 1,
        min_hand_detection_confidence: float = 0.5,
        min_hand_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ):
        self.model_path = Path(model_path).expanduser().resolve()

        if not self.model_path.is_file():
            raise FileNotFoundError(
                f"Hand Landmarker model not found: {self.model_path}"
            )

        if num_hands < 1:
            raise ValueError("num_hands must be at least 1.")

        options = vision.HandLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path=str(self.model_path)
            ),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=min_hand_detection_confidence,
            min_hand_presence_confidence=min_hand_presence_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

        self.landmarker = vision.HandLandmarker.create_from_options(
            options
        )

        self.last_timestamp_ms = None
        self.closed = False

    def process_frame(self, frame_bgr, timestamp_ms: int):
        """Process one BGR frame and return MediaPipe results."""

        if self.closed:
            raise RuntimeError("HandTracker is already closed.")

        if timestamp_ms < 0:
            raise ValueError("Timestamp cannot be negative.")

        if (
            self.last_timestamp_ms is not None
            and timestamp_ms <= self.last_timestamp_ms
        ):
            raise ValueError(
                "Timestamps must be strictly increasing."
            )

        if (
            frame_bgr is None
            or frame_bgr.size == 0
            or frame_bgr.ndim != 3
            or frame_bgr.shape[2] != 3
        ):
            raise ValueError("Expected a valid three-channel BGR frame.")

        # OpenCV uses BGR; MediaPipe expects SRGB/RGB.
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=frame_rgb,
        )

        result = self.landmarker.detect_for_video(
            mp_image,
            timestamp_ms,
        )

        self.last_timestamp_ms = timestamp_ms

        return result

    def close(self):
        if not self.closed:
            self.landmarker.close()
            self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
