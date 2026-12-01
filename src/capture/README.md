# Video Capture

This module provides `VideoCaptureEngine`, a reusable OpenCV reader for MP4 match videos. It validates the configured file, reads frames sequentially with 1-based frame numbers, reports the source FPS and frame count, tracks the current frame timestamp in seconds, logs playback start/end, and releases resources through `close()` or a context manager.

## Configure

Edit `config/video_capture.json` and set `video_path` to an existing MP4. Relative paths are resolved from the configuration file's directory. The starter value points to `assets/videos/match.mp4`; place a video there or change the setting.

## Run the preview

From the project root, install the project and its dependencies once:

```powershell
python -m pip install -e .
```

Then start the preview:

```powershell
python -m capture.demo
```

Pass a different config file with `--config path/to/config.json`. The preview overlays frame number, current timestamp, and original video FPS. Press **Q** to stop. This module does not perform OCR, AI inference, detection, frame saving, or cropping.

## Use in Python

```python
from pathlib import Path
from capture.engine import VideoCaptureEngine

with VideoCaptureEngine.from_config(Path("config/video_capture.json")) as video:
    print(video.fps, video.total_frame_count)
    while (result := video.read_frame()) is not None:
        frame_number, frame = result
        timestamp = video.current_timestamp_seconds
        # Pass frame, frame_number, and timestamp to a future processing module.
```

`read_frame()` returns `(frame_number, frame)` and returns `None` when playback reaches the end.
