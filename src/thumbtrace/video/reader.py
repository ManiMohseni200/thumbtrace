from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import cv2


@dataclass(frozen=True)
class VideoMetadata:
    path: Path
    width: int
    height: int
    fps: float
    frame_count: int
    duration_seconds: float | None
    backend: str


@dataclass(frozen=True)
class VideoFrame:
    index: int
    timestamp_ms: int
    image_bgr: object


class VideoReader:
    """Read video frames sequentially with reconstructed timestamps."""

    def __init__(self, video_path: str | Path):
        self.path = Path(video_path).expanduser().resolve()

        if not self.path.is_file():
            raise FileNotFoundError(f"Video not found: {self.path}")

        self.capture = cv2.VideoCapture(str(self.path))

        if not self.capture.isOpened():
            self.capture.release()
            raise RuntimeError(f"Could not open video: {self.path}")

        width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = float(self.capture.get(cv2.CAP_PROP_FPS))
        frame_count = int(self.capture.get(cv2.CAP_PROP_FRAME_COUNT))

        if width <= 0 or height <= 0:
            self.capture.release()
            raise ValueError("Invalid video dimensions.")

        if fps <= 0:
            self.capture.release()
            raise ValueError("Invalid or unavailable video FPS.")

        duration = frame_count / fps if frame_count > 0 else None

        self.metadata = VideoMetadata(
            path=self.path,
            width=width,
            height=height,
            fps=fps,
            frame_count=frame_count,
            duration_seconds=duration,
            backend=self.capture.getBackendName(),
        )

        self._closed = False

    def __iter__(self) -> Iterator[VideoFrame]:
        if self._closed:
            raise RuntimeError("VideoReader is already closed.")

        frame_index = 0

        while True:
            success, frame = self.capture.read()

            if not success:
                break

            # Initial implementation assumes constant frame rate.
            timestamp_ms = round(frame_index * 1000 / self.metadata.fps)

            yield VideoFrame(
                index=frame_index,
                timestamp_ms=timestamp_ms,
                image_bgr=frame,
            )

            frame_index += 1

    def close(self) -> None:
        if not self._closed:
            self.capture.release()
            self._closed = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
