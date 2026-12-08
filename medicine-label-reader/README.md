# Medicine Label Reader

**Intelligent Medicine Label Recognition and Drug Information Retrieval System**
B.E. Computer Engineering project

Upload a photo of a medicine label. The app reads the text with **Tesseract OCR**, finds each
component (active ingredient) in a **local SQLite database**, and creates a **PDF report** with the
component's **name, ideal dose and overdose effect**.

```
Label image  ->  Tesseract OCR  ->  extracted text  ->  match with local database  ->  PDF report
(PNG / JPEG)     (pytesseract)                          (name, ideal dose,             (download)
                                                         overdose effect)
```

---

## What you need

| Requirement | Version | Why |
|---|---|---|
| [Visual Studio Code](https://code.visualstudio.com/) | latest | Code editor |
| [Python](https://www.python.org/downloads/) | 3.10 to 3.13 (3.12 recommended) | Runs the app |
| [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) | 5.x | Reads text from images |
| Python packages | see `requirements.txt` | Flask, pytesseract, Pillow, reportlab |

Tesseract is a separate program. `pip` installs only the Python connector (`pytesseract`),
so Tesseract must be installed on its own (step 2).

---

## Setup (one time)

### Step 1. Install Python

**Windows**
1. Download Python 3.12 from https://www.python.org/downloads/
2. Run the installer and **tick "Add python.exe to PATH"** on the first screen, then click *Install Now*.
3. Check it in a new terminal: `python --version`

**macOS:** `brew install python@3.12` (or use the python.org installer). Use `python3` instead of `python` below.
**Linux (Ubuntu/Debian):** `sudo apt install python3 python3-venv python3-pip`. Use `python3` instead of `python` below.

### Step 2. Install Tesseract OCR

**Windows**
1. Open https://github.com/UB-Mannheim/tesseract/wiki and download the latest **64-bit installer**
   (`tesseract-ocr-w64-setup-5.x.x.exe`).
2. Run it and keep the default install folder: `C:\Program Files\Tesseract-OCR`.
   Keep **English** selected in the language data.
3. That's it. The app finds Tesseract in this folder automatically.
   (Optional: add `C:\Program Files\Tesseract-OCR` to your PATH so `tesseract --version` works in a terminal.)

**macOS:** `brew install tesseract`
**Linux (Ubuntu/Debian):** `sudo apt install tesseract-ocr`

Installed Tesseract somewhere else? Set the `TESSERACT_CMD` environment variable to the full path,
for example in PowerShell:
```powershell
$env:TESSERACT_CMD = "D:\Tools\Tesseract-OCR\tesseract.exe"
```

### Step 3. Open the project in VS Code

1. Unzip the project folder (for example to `Documents\medicine-label-reader`).
2. Open VS Code, then **File > Open Folder...** and choose the `medicine-label-reader` folder.
3. When VS Code asks *"Do you want to install the recommended extensions?"*, click **Install**.
   (Or install **Python** by Microsoft from the Extensions panel, `Ctrl+Shift+X`.)

### Step 4. Create a virtual environment and install packages

**Option A: VS Code command (easiest)**
1. Press `Ctrl+Shift+P` (macOS: `Cmd+Shift+P`) and run **Python: Create Environment**.
2. Choose **Venv**, then pick your Python 3.12 interpreter.
3. Tick **requirements.txt** when asked which dependencies to install, then click OK.
4. VS Code creates a `.venv` folder and installs everything.

**Option B: Terminal**
Open a terminal in VS Code with **Terminal > New Terminal** (`` Ctrl+` ``), then:

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
When the environment is active, the terminal prompt starts with `(.venv)`.

> PowerShell says *"running scripts is disabled on this system"*? Run this once, then activate again:
> `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

Make sure VS Code uses this environment: press `Ctrl+Shift+P`, run **Python: Select Interpreter**,
and pick the one that shows `.venv`.

### Step 5. Check the setup

```bash
python check_setup.py
```
Every line should show `[ OK ]`:
```
[ OK ] Python 3.12.x
[ OK ] Flask 3.x
[ OK ] pytesseract 0.3.x
[ OK ] Pillow 1x.x
[ OK ] reportlab 4.x
[ OK ] Tesseract OCR found at: C:\Program Files\Tesseract-OCR\tesseract.exe
[ OK ] Tesseract version 5.x
[ OK ] English language data (eng) installed
[ OK ] Medicine database ready with 21 medicines
All good! Start the app with:  python app.py
```
Any `[FAIL]` line tells you what to fix.

---

## Run the project

Pick one of these:

- **Run and Debug (F5):** open the *Run and Debug* panel (`Ctrl+Shift+D`), choose
  **Run Medicine Label Reader**, then press **F5**.
- **Terminal:** with `(.venv)` active, run `python app.py`
- **Task:** `Ctrl+Shift+P` > **Tasks: Run Task** > **3. Run app**

The terminal shows:
```
  Medicine Label Reader is running.
  Open http://127.0.0.1:5000 in your browser. Press CTRL+C to stop.
```
Open **http://127.0.0.1:5000** in your browser (Ctrl+click the link in the terminal).

To stop the app: press `Ctrl+C` in the terminal, or the red stop button in VS Code.

---

## How to use it

1. On **Scan label**, choose or drag in a photo of the label (PNG or JPEG, up to 10 MB).
   Try the images in `sample_images/` first.
2. Click **Read label and create PDF**.
3. The result page shows each component found, the strength printed on the label, its ideal dose
   and overdose effect, and the raw OCR text.
4. Click **Download PDF report**. PDFs are also saved in the `reports/` folder.
5. Open **Medicine database** to see all stored medicines, add new ones, or delete entries.

**Getting good OCR results**
- Crop to the *Composition* part of the label.
- Keep the strip or box flat, in good light, without glare on the foil.
- Use a sharp photo; very small or blurry images lose letters.

---

## The local database

- File: `data/medicines.db` (SQLite, created automatically on first run).
- Seed data: `data/medicines_seed.csv` (21 common components). It can be opened in Excel.
- Columns: `name`, `aliases` (other spellings, separated by `;`), `ideal_dose`, `overdose_effect`, `source`.
- Add or edit medicines from the **Medicine database** page.
- To rebuild from the CSV after editing it: close the app, delete `data/medicines.db`, and start the app again.
- To view the database directly you can use the VS Code extension **SQLite Viewer**.

Aliases matter. Indian labels often say *Amoxycillin*, *Chlorpheniramine Maleate* or *Guaiphenesin*,
so each medicine stores those spellings too.

---

## Project structure

```
medicine-label-reader/
├── app.py                 Flask web app (routes: upload, analyse, PDF download, database page)
├── ocr.py                 Image clean-up + Tesseract OCR (pytesseract)
├── matcher.py             Finds medicine names in OCR text (handles OCR spelling mistakes)
├── database.py            SQLite database: create, read, add, delete medicines
├── pdf_report.py          Builds the PDF report with reportlab
├── config.py              Folders, settings and Tesseract auto-detection
├── check_setup.py         Checks that Python, packages and Tesseract are installed
├── requirements.txt       Python packages
├── data/
│   └── medicines_seed.csv Starting data for the database
├── templates/             HTML pages (base, index, result, medicines)
├── static/style.css       Page styling
├── sample_images/         Test label images
├── uploads/               Uploaded images are saved here (originals are never modified)
├── reports/               Generated PDF reports
└── .vscode/               Run/Debug configuration, tasks and recommended extensions
```

## How it works

| Step | Module | What happens |
|---|---|---|
| 1. Upload | `app.py` | The image is checked (PNG/JPEG, valid image) and saved under a unique name. |
| 2. Pre-processing | `ocr.py` | A copy is rotated upright, converted to grayscale, enlarged, contrast-stretched and sharpened. |
| 3. OCR | `ocr.py` | Tesseract reads the text in three passes (auto layout, single block, black-and-white). |
| 4. Matching | `matcher.py` | Each line is compared with every medicine name and alias. A similarity score (difflib) tolerates OCR mistakes like "Paracetarnol". Look-alike drugs (e.g. Ampicillin vs Amoxicillin) are blocked from matching. The strength (e.g. "500 mg") after the name is captured. |
| 5. Retrieval | `database.py` | Ideal dose and overdose effect are read from SQLite for each matched component. |
| 6. PDF | `pdf_report.py` | A report with component name, strength on label, ideal dose, overdose effect, OCR text, sources and a disclaimer. |

Settings you can change in `config.py`:
- `FUZZY_MATCH_THRESHOLD` (default `0.85`): lower it to accept rougher OCR text, raise it to be stricter.
- `MAX_UPLOAD_MB` (default `10`).

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Reinstall Python with "Add python.exe to PATH" ticked, then open a new terminal. Or use `py` instead of `python` on Windows. |
| `Tesseract OCR was not found` | Install Tesseract (step 2). If it is in a different folder, set `TESSERACT_CMD` to the full path of `tesseract.exe`. Restart the app. |
| `ModuleNotFoundError: No module named 'flask'` | The virtual environment is not active or not selected. Activate it (step 4) and run `pip install -r requirements.txt`. In VS Code, select the `.venv` interpreter. |
| PowerShell: *running scripts is disabled* | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` |
| `Address already in use` / port 5000 busy | Another app is using port 5000. Stop it, or change `port=5000` at the bottom of `app.py` to `port=5001`. |
| "No known components found" | Use a sharper, well-lit, cropped photo. Check the OCR text on the result page. If the ingredient is not in the database, add it on the *Medicine database* page. |
| Wrong strength shown | OCR misread a digit. Check the OCR text section; a clearer photo usually fixes it. |

---

## Data sources

Dose and overdose information in `data/medicines_seed.csv` comes from public patient information
(NHS medicines A-Z, MedlinePlus, FDA, UK product SmPC/label leaflets). Each row's `source` column links
to the page used.

## Disclaimer

This project is for **educational and awareness purposes only** and is **not medical advice**.
OCR can misread labels and the database covers only a limited set of medicines. Always follow the
prescription or the product label, and consult a doctor or pharmacist before taking any medicine.
