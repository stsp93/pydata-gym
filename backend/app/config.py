from __future__ import annotations

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CURRICULUM_DIR = PROJECT_ROOT / "curriculum"
DATASETS_DIR = PROJECT_ROOT / "datasets"
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "lab.db"
TRACKS_MANIFEST_PATH = CURRICULUM_DIR / "tracks.json"
DRILLS_PATH = CURRICULUM_DIR / "numpy-100" / "drills.json"

# Load local .env if present (never overrides explicit environment variables)
load_dotenv(PROJECT_ROOT / ".env", override=False)

EXECUTION_TIMEOUT_SECONDS: float = float(os.getenv("EXECUTION_TIMEOUT_SECONDS", "5.0"))
MAX_OUTPUT_CHARS: int = 65_536
MAX_CAPTURED_FIGURES: int = 6


def get_venv_python() -> Path:
    """Return the project's isolated .venv Python executable if available."""
    for rel in (Path(".venv") / "bin" / "python", Path(".venv") / "Scripts" / "python.exe"):
        candidate = PROJECT_ROOT / rel
        if candidate.exists():
            return candidate
    return Path(sys.executable)
