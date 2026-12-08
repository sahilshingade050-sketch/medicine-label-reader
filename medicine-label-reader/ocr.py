"""Text extraction from medicine label images using Tesseract OCR."""
from PIL import Image, ImageFilter, ImageOps
import pytesseract

from config import find_tesseract


class TesseractMissingError(RuntimeError):
    """Raised when the Tesseract program is not installed or cannot be found."""


def _configure_tesseract():
    path = find_tesseract()
    if not path:
        raise TesseractMissingError(
            "Tesseract OCR was not found. Install it and restart the app "
            "(see README.md, step 2), or set the TESSERACT_CMD environment variable "
            "to the full path of tesseract.exe."
        )
    pytesseract.pytesseract.tesseract_cmd = path
    return path


def tesseract_version():
    _configure_tesseract()
    return str(pytesseract.get_tesseract_version())


def preprocess(image):
    """Return a cleaned-up copy of the image for OCR. The original is not changed."""
    img = ImageOps.exif_transpose(image)          # respect phone camera rotation
    img = img.convert("L")                        # grayscale
    width, height = img.size
    if width < 1500:                              # small photos: upscale so letters are larger
        scale = 1500 / width
        img = img.resize((int(width * scale), int(height * scale)), Image.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=1)    # stretch contrast
    img = img.filter(ImageFilter.SHARPEN)
    return img


def _binarize(img):
    """Black-and-white version, helps with shiny foil strips and uneven light."""
    return img.point(lambda p: 255 if p > 150 else 0)


def extract_text(image_path):
    """Run OCR on the image and return a list of candidate texts.

    Several passes are made (different page layouts and a black-and-white copy),
    because medicine labels vary a lot. The matcher uses whichever text finds
    the most ingredients.
    """
    _configure_tesseract()
    with Image.open(image_path) as original:
        cleaned = preprocess(original)

    passes = [
        (cleaned, "--oem 3 --psm 3"),     # automatic page layout
        (cleaned, "--oem 3 --psm 6"),     # single block of text
        (_binarize(cleaned), "--oem 3 --psm 6"),
    ]
    texts = []
    for img, cfg in passes:
        text = pytesseract.image_to_string(img, lang="eng", config=cfg)
        if text.strip():
            texts.append(text)
    return texts
