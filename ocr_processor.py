
import io
import os

import pymupdf
import pytesseract

from PIL import (
    Image,
    ImageEnhance,
    ImageFilter,
    ImageOps
)

# Configure Tesseract for Windows
TESSERACT_PATH = os.getenv(
    "TESSERACT_CMD",
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

if os.path.isfile(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def preprocess_image(image):
    """
    Improve scanned invoice image quality before OCR.
    """

    # Convert to grayscale
    image = ImageOps.grayscale(image)

    # Improve contrast
    image = ImageEnhance.Contrast(image).enhance(1.8)

    # Reduce small image noise
    image = image.filter(ImageFilter.MedianFilter(size=3))

    # Sharpen text
    image = image.filter(ImageFilter.SHARPEN)

    # Improve brightness slightly
    image = ImageEnhance.Brightness(image).enhance(1.1)

    return image


def perform_ocr(image):
    """
    Run Tesseract OCR and return extracted text and confidence.
    """

    processed_image = preprocess_image(image)

    config = "--oem 3 --psm 6"

    ocr_data = pytesseract.image_to_data(
        processed_image,
        lang="eng",
        config=config,
        output_type=pytesseract.Output.DICT
    )

    words = []
    confidences = []

    for index, word in enumerate(ocr_data["text"]):

        word = word.strip()

        if word:
            words.append(word)

            try:
                confidence = float(ocr_data["conf"][index])

                if confidence >= 0:
                    confidences.append(confidence)

            except (ValueError, TypeError):
                pass

    extracted_text = pytesseract.image_to_string(
        processed_image,
        lang="eng",
        config=config
    ).strip()

    average_confidence = (
        round(sum(confidences) / len(confidences), 2)
        if confidences else None
    )

    return extracted_text, average_confidence


def extract_text_from_pdf(pdf_bytes: bytes) -> dict:
    """
    Extract text from digital and scanned invoice PDFs.
    """

    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    if not os.path.isfile(TESSERACT_PATH):
        raise RuntimeError("Tesseract OCR executable not found.")

    pages = []
    methods = []

    try:
        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            if document.page_count == 0:
                raise ValueError("PDF contains no pages.")

            if document.page_count > 30:
                raise ValueError("PDF exceeds the 30-page limit.")

            for page_number, page in enumerate(document, start=1):

                # First attempt normal PDF text extraction
                text = page.get_text("text").strip()

                if len(text) >= 40:

                    method = "PDF text extraction"
                    confidence = None

                else:
                    # Render scanned page at higher resolution
                    pixmap = page.get_pixmap(
                        dpi=300,
                        alpha=False
                    )

                    image = Image.open(
                        io.BytesIO(pixmap.tobytes("png"))
                    ).convert("RGB")

                    text, confidence = perform_ocr(image)

                    method = "OCR with image preprocessing"

                pages.append({
                    "page_number": page_number,
                    "text": text,
                    "method": method,
                    "ocr_confidence": confidence
                })

                methods.append(method)

        return {
            "text": "\n\n".join(
                page["text"] for page in pages
            ),
            "pages": pages,
            "page_count": len(pages),
            "methods": methods
        }

    except Exception as error:
        raise RuntimeError(
            f"Invoice PDF processing failed: {error}"
        ) from error
