"""Medicine Label Reader - web application.

Flow: upload label image -> Tesseract OCR extracts text -> components are matched
with the local SQLite database -> a PDF report is created with each component's
name, ideal dose and overdose effect.

Run:  python app.py      then open http://127.0.0.1:5000
"""
import uuid
from pathlib import Path

from flask import (Flask, abort, flash, redirect, render_template, request,
                   send_from_directory, url_for)
from PIL import Image, UnidentifiedImageError

import config
import database
import matcher
import ocr
import pdf_report

app = Flask(__name__)
app.config["SECRET_KEY"] = "medicine-label-reader-local-dev"
app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_MB * 1024 * 1024

database.init_db()


def _allowed(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in config.ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html", tesseract_ok=config.find_tesseract() is not None,
                           medicine_count=len(database.get_all_medicines()))


@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("image")
    if not file or not file.filename:
        flash("Please choose an image of the medicine label to upload.", "error")
        return redirect(url_for("index"))
    if not _allowed(file.filename):
        flash("Only PNG and JPEG images are supported.", "error")
        return redirect(url_for("index"))

    # 1. Save the upload under a unique name (the original image is never modified)
    scan_id = uuid.uuid4().hex[:12]
    extension = file.filename.rsplit(".", 1)[1].lower()
    stored_name = f"{scan_id}.{extension}"
    image_path = config.UPLOAD_DIR / stored_name
    file.save(image_path)
    original_name = Path(file.filename).name

    try:
        with Image.open(image_path) as img:
            img.verify()
    except (UnidentifiedImageError, OSError):
        image_path.unlink(missing_ok=True)
        flash("That file is not a valid image. Please upload a PNG or JPEG photo.", "error")
        return redirect(url_for("index"))

    # 2. OCR with Tesseract
    try:
        ocr_texts = ocr.extract_text(image_path)
    except ocr.TesseractMissingError as exc:
        flash(str(exc), "error")
        return redirect(url_for("index"))

    # 3. Match the text against the local medicine database
    medicines = database.get_all_medicines()
    ocr_text, components = matcher.best_match(ocr_texts, medicines)

    # 4. Create the PDF report
    pdf_name = f"medicine_report_{scan_id}.pdf"
    pdf_report.build_report(config.REPORT_DIR / pdf_name, image_path, original_name,
                            components, ocr_text)

    return render_template("result.html", components=components, ocr_text=ocr_text,
                           image_name=stored_name, original_name=original_name,
                           pdf_name=pdf_name)


@app.route("/uploads/<path:filename>")
def uploaded_image(filename):
    return send_from_directory(config.UPLOAD_DIR, filename)


@app.route("/report/<path:filename>")
def download_report(filename):
    if not (config.REPORT_DIR / filename).is_file():
        abort(404)
    return send_from_directory(config.REPORT_DIR, filename, as_attachment=True,
                               download_name=filename)


@app.route("/medicines", methods=["GET", "POST"])
def medicines():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        ideal_dose = request.form.get("ideal_dose", "").strip()
        overdose_effect = request.form.get("overdose_effect", "").strip()
        if not (name and ideal_dose and overdose_effect):
            flash("Name, ideal dose and overdose effect are required.", "error")
        else:
            database.upsert_medicine(name, request.form.get("aliases", ""), ideal_dose,
                                     overdose_effect, request.form.get("source", ""))
            flash(f"Saved {name} to the medicine database.", "success")
        return redirect(url_for("medicines"))
    return render_template("medicines.html", medicines=database.get_all_medicines())


@app.route("/medicines/<int:medicine_id>/delete", methods=["POST"])
def delete_medicine(medicine_id):
    database.delete_medicine(medicine_id)
    flash("Medicine removed from the database.", "success")
    return redirect(url_for("medicines"))


@app.errorhandler(413)
def too_large(_error):
    flash(f"The image is too large. Please upload a file smaller than {config.MAX_UPLOAD_MB} MB.",
          "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    print("\n  Medicine Label Reader is running.")
    print("  Open http://127.0.0.1:5000 in your browser. Press CTRL+C to stop.\n")
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
