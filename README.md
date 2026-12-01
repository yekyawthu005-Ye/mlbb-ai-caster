# MLBB AI Auto Caster

A modular Python application scaffold for an AI-powered Mobile Legends: Bang Bang (MLBB) auto caster. The project is organized to support future video capture, visual analysis, OCR, event processing, match state, commentary, and voice modules.

## Requirements

- Python 3.12 or newer
- Dependencies listed in `requirements.txt`

## Setup

From this directory, create and activate a virtual environment, then install the project dependencies:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Project layout

- `src/` — application source packages and entry point
- `assets/` — source videos, images, and model files
- `config/` — future application configuration
- `outputs/` — generated logs, frames, crops, and JSON data
- `tests/` — automated tests
- `docs/` — project documentation

No AI behavior is implemented in this foundation module.
