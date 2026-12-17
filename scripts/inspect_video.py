from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src"),
)

from thumbtrace.video.reader import VideoReader


def main():
    parser = ArgumentParser(description="Inspect a video using VideoReader.")
    parser.add_argument("video", type=Path, help="Input video path")
    args = parser.parse_args()

    with VideoReader(args.video) as reader:
        info = reader.metadata

        print("Video:", info.path)
        print("Resolution:", f"{info.width}x{info.height}")
        print("FPS:", info.fps)
        print("Reported frames:", info.frame_count)
        print("Duration:", info.duration_seconds)
        print("Backend:", info.backend)

        decoded_frames = 0
        first_timestamp = None
        last_timestamp = None
        previous_timestamp = -1

        for frame in reader:
            if frame.timestamp_ms <= previous_timestamp:
                raise RuntimeError("Non-monotonic timestamps detected.")

            if first_timestamp is None:
                first_timestamp = frame.timestamp_ms
                print("First frame shape:", frame.image_bgr.shape)

            previous_timestamp = frame.timestamp_ms
            last_timestamp = frame.timestamp_ms
            decoded_frames += 1

        print("\n--- Processing Summary ---")
        print("Decoded frames:", decoded_frames)
        print("First timestamp:", first_timestamp, "ms")
        print("Last timestamp:", last_timestamp, "ms")

        if decoded_frames != info.frame_count:
            print("WARNING: Decoded count differs from reported count.")
        else:
            print("Frame count validation: OK")

        print("Timestamp validation: OK")


if __name__ == "__main__":
    main()
