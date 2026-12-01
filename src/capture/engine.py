"""Sequential OpenCV video capture for match recordings."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import cv2
import numpy as np

logger = logging.getLogger(__name__)


class VideoCaptureEngine:
    """Open an MP4 file and expose its frames and playback metadata.

    Frames are numbered from 1 in the order they are returned. The timestamp
    describes the current frame and is reported in seconds.
    """

    def __init__(self, video_path: Path) -> None:
        """Open and validate ``video_path`` for sequential reading."""
        self._video_path = Path(video_path).expanduser()
        self._capture: cv2.VideoCapture | None = None
        self._frame_number = 0
        self._current_timestamp_seconds = 0.0
        self._finished_logged = False

        self._validate_path()
        try:
            capture = cv2.VideoCapture(str(self._video_path))
        except cv2.error as exc:
            logger.exception("OpenCV failed to open video: %s", self._video_path)
            raise RuntimeError(f"Could not open video '{self._video_path}': {exc}") from exc

        if not capture.isOpened():
            capture.release()
            logger.error("OpenCV could not open video: %s", self._video_path)
            raise RuntimeError(f"Could not open video '{self._video_path}'. The file may be corrupt or unsupported.")

        self._capture = capture
        logger.info("Video playback started: %s", self._video_path)

    @classmethod
    def from_config(cls, config_path: Path) -> VideoCaptureEngine:
        """Create an engine from a JSON config containing ``video_path``.

        Relative video paths are resolved against the directory containing the
        configuration file.
        """
        config_file = Path(config_path).expanduser()
        if not config_file.is_file():
            raise FileNotFoundError(f"Video capture configuration does not exist: '{config_file}'")

        try:
            with config_file.open("r", encoding="utf-8") as stream:
                config: Any = json.load(stream)
        except (OSError, json.JSONDecodeError) as exc:
            logger.exception("Could not read video capture configuration: %s", config_file)
            raise ValueError(f"Could not read valid JSON configuration from '{config_file}': {exc}") from exc

        if not isinstance(config, dict):
            raise ValueError(f"Configuration in '{config_file}' must be a JSON object.")

        configured_path = config.get("video_path")
        if not isinstance(configured_path, str) or not configured_path.strip():
            raise ValueError(f"Configuration '{config_file}' must set a non-empty string 'video_path'.")

        video_path = Path(configured_path).expanduser()
        if not video_path.is_absolute():
            video_path = config_file.parent / video_path
        return cls(video_path)

    @property
    def fps(self) -> float:
        """Return the source video's frames per second."""
        return self._get_metadata(cv2.CAP_PROP_FPS, "FPS")

    @property
    def total_frame_count(self) -> int:
        """Return the source video's reported total frame count."""
        return int(self._get_metadata(cv2.CAP_PROP_FRAME_COUNT, "frame count"))

    @property
    def current_timestamp_seconds(self) -> float:
        """Return the timestamp of the most recently read frame, in seconds."""
        return self._current_timestamp_seconds

    @property
    def current_frame_number(self) -> int:
        """Return the most recently read frame number, or zero before reading."""
        return self._frame_number

    def read_frame(self) -> tuple[int, np.ndarray] | None:
        """Read the next frame, returning ``(frame_number, frame)`` or ``None`` at EOF."""
        capture = self._require_open()
        try:
            success, frame = capture.read()
        except cv2.error as exc:
            logger.exception("OpenCV failed while reading frame %d", self._frame_number + 1)
            raise RuntimeError(f"Failed to read frame {self._frame_number + 1}: {exc}") from exc

        if not success or frame is None:
            if not self._finished_logged:
                logger.info("Video playback finished: %s (%d frames read)", self._video_path, self._frame_number)
                self._finished_logged = True
            return None

        self._frame_number += 1
        self._current_timestamp_seconds = capture.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
        return self._frame_number, frame

    def close(self) -> None:
        """Release the underlying OpenCV capture resource; safe to call repeatedly."""
        if self._capture is not None:
            self._capture.release()
            self._capture = None

    def __enter__(self) -> VideoCaptureEngine:
        """Return this engine for use as a context manager."""
        self._require_open()
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        """Release capture resources when leaving a context manager."""
        self.close()

    def _validate_path(self) -> None:
        """Ensure the configured path points to an existing MP4 file."""
        if not self._video_path.exists() or not self._video_path.is_file():
            logger.error("Invalid video path; file does not exist: %s", self._video_path)
            raise FileNotFoundError(f"Video file does not exist: '{self._video_path}'")
        if self._video_path.suffix.lower() != ".mp4":
            logger.error("Invalid video format; expected MP4: %s", self._video_path)
            raise ValueError(f"Video must be an MP4 file: '{self._video_path}'")

    def _get_metadata(self, property_id: int, label: str) -> float:
        """Read a numeric property from the open capture, with validation."""
        value = self._require_open().get(property_id)
        if not np.isfinite(value) or value < 0:
            raise RuntimeError(f"Could not read valid video {label} from '{self._video_path}'.")
        return float(value)

    def _require_open(self) -> cv2.VideoCapture:
        """Return the capture, or raise if it has already been closed."""
        if self._capture is None:
            raise RuntimeError("Video capture is closed.")
        return self._capture
