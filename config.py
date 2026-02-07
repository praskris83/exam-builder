"""
Exam Builder - Configuration Settings

Central configuration file for application settings.
"""

import os
from pathlib import Path

# =============================================================================
# Application Settings
# =============================================================================
APP_TITLE = "Exam Builder"
APP_ICON = "📝"
PAGE_LAYOUT = "wide"

# =============================================================================
# Directory Paths
# =============================================================================
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
TEXTBOOKS_DIR = DATA_DIR / "textbooks"
EXAMS_DIR = DATA_DIR / "exams"
ANSWERS_DIR = DATA_DIR / "answers"

# =============================================================================
# Data Storage Settings
# =============================================================================
DATA_FILE_PATH = DATA_DIR / "exam_data.yaml"

# =============================================================================
# API Settings
# =============================================================================
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = "claude-sonnet-4-20250514"

# =============================================================================
# File Upload Settings
# =============================================================================
ALLOWED_TEXTBOOK_EXTENSIONS = [".pdf", ".txt", ".md"]
ALLOWED_ANSWER_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png", ".txt"]
MAX_FILE_SIZE_MB = 50

# =============================================================================
# Exam Settings
# =============================================================================
DEFAULT_NUM_QUESTIONS = 10
MAX_QUESTIONS = 50
QUESTION_TYPES = [
    "Multiple Choice",
    "Short Answer",
    "Essay",
    "True/False",
    "Fill in the Blank"
]

# =============================================================================
# Ensure directories exist
# =============================================================================
def ensure_directories():
    """Create necessary directories if they don't exist."""
    for directory in [DATA_DIR, TEXTBOOKS_DIR, EXAMS_DIR, ANSWERS_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


# Initialize directories on import
ensure_directories()
