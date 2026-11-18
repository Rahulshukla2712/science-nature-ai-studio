from pathlib import Path
import os

PROJECT_ROOT = Path(__file__).resolve().parents[2]

APP_NAME = "Science & Nature AI Studio"
APP_VERSION = "0.1.0"

SUPPORTED_LANGUAGES = ("hi", "en")
SUPPORTED_PLATFORMS = ("youtube", "facebook", "instagram")

LONG_VIDEO_MINUTES = 8
LONG_VIDEO_MAX_MINUTES = 15

SHORT_VIDEO_MIN_SECONDS = 30
SHORT_VIDEO_MAX_SECONDS = 60

PROMPTS_DIR = PROJECT_ROOT / "prompts"
OUTPUT_DIR = PROJECT_ROOT / "output"
LOGS_DIR = PROJECT_ROOT / "logs"

AI_API_KEY = os.getenv("AI_API_KEY", "")

for directory in (OUTPUT_DIR, LOGS_DIR):
    directory.mkdir(parents=True, exist_ok=True)