"""Open and preview the configured match video with playback metadata."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import cv2

from capture.engine import VideoCaptureEngine

logger = logging.getLogger(__name__)


def main() -> int:
    """Run an OpenCV preview until the video ends or Q is pressed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/video_capture.json"),
        help="Path to the JSON video capture configuration.",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    try:
        with VideoCaptureEngine.from_config(args.config) as engine:
            fps = engine.fps
            logger.info("Source FPS: %.3f; total frames: %d", fps, engine.total_frame_count)
            while True:
                result = engine.read_frame()
                if result is None:
                    break

                frame_number, frame = result
                timestamp = engine.current_timestamp_seconds
                overlay = frame.copy()
                cv2.putText(overlay, f"Frame: {frame_number}", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(overlay, f"Time: {timestamp:.2f}s", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(overlay, f"FPS: {fps:.2f}", (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.imshow("MLBB AI Auto Caster - Video Preview", overlay)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        logger.error("Video preview could not start: %s", exc)
        return 1
    finally:
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
