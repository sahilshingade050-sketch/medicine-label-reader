"""Check that everything needed to run the project is installed.

Run:  python check_setup.py
"""
import importlib
import sys
from importlib import metadata

OK, FAIL = "[ OK ]", "[FAIL]"
problems = 0


def report(ok, message, fix=""):
    global problems
    print(f"{OK if ok else FAIL} {message}")
    if not ok:
        problems += 1
        if fix:
            print(f"       Fix: {fix}")


print("\nChecking Medicine Label Reader setup...\n")

version = sys.version_info
report(version >= (3, 9), f"Python {version.major}.{version.minor}.{version.micro}",
       "Install Python 3.10 to 3.13 (3.12 recommended) from https://www.python.org/downloads/")

for package, pip_name in [("flask", "Flask"), ("pytesseract", "pytesseract"),
                          ("PIL", "Pillow"), ("reportlab", "reportlab")]:
    try:
        importlib.import_module(package)
        try:
            installed = metadata.version(pip_name)
        except metadata.PackageNotFoundError:
            installed = ""
        report(True, f"{pip_name} {installed}".strip())
    except ImportError:
        report(False, f"{pip_name} is not installed",
               "Activate the virtual environment, then run: pip install -r requirements.txt")

try:
    import config
    path = config.find_tesseract()
    report(path is not None, f"Tesseract OCR found at: {path}" if path else "Tesseract OCR not found",
           "Install Tesseract (README.md step 2) or set TESSERACT_CMD to the full path of tesseract.exe")
    if path:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = path
        report(True, f"Tesseract version {pytesseract.get_tesseract_version()}")
        langs = pytesseract.get_languages(config="")
        report("eng" in langs, "English language data (eng) installed",
               "Re-run the Tesseract installer and keep the English language selected")
except Exception as exc:  # noqa: BLE001 - show any setup error to the user
    report(False, f"Could not run Tesseract: {exc}")

try:
    import database
    database.init_db()
    count = len(database.get_all_medicines())
    report(count > 0, f"Medicine database ready with {count} medicines")
except Exception as exc:  # noqa: BLE001
    report(False, f"Database error: {exc}")

print()
if problems:
    print(f"{problems} problem(s) found. Fix them and run this check again.\n")
    sys.exit(1)
print("All good! Start the app with:  python app.py\n")
