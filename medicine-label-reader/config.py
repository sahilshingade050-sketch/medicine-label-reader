"""Project settings and Tesseract OCR location."""
import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads"
REPORT_DIR = BASE_DIR / "reports"

DATABASE_PATH = DATA_DIR / "medicines.db"
SEED_CSV_PATH = DATA_DIR / "medicines_seed.csv"

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAX_UPLOAD_MB = 10

# Words that look similar after OCR must score at least this much (0 to 1)
# to count as a match. Lower it to be more forgiving, raise it to be stricter.
FUZZY_MATCH_THRESHOLD = 0.85

# Usual install locations of Tesseract on Windows.
_WINDOWS_TESSERACT_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
    os.path.expandvars(r"%LOCALAPPDATA%\Tesseract-OCR\tesseract.exe"),
]


def find_tesseract():
    """Return the path to the tesseract program, or None if it cannot be found.

    Order: TESSERACT_CMD environment variable, then the system PATH,
    then the usual Windows install folders.
    """
    env_path = os.environ.get("TESSERACT_CMD")
    if env_path and Path(env_path).is_file():
        return env_path

    on_path = shutil.which("tesseract")
    if on_path:
        return on_path

    for candidate in _WINDOWS_TESSERACT_PATHS:
        if candidate and Path(candidate).is_file():
            return candidate
    return None


for folder in (DATA_DIR, UPLOAD_DIR, REPORT_DIR):
    folder.mkdir(parents=True, exist_ok=True)
