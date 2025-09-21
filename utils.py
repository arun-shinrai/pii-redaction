from typing import List
from PIL import Image
import fitz
import io
import tempfile

def pdf_to_images(pdf_path: str, dpi: int = 300) -> List[Image.Image]:
    """
    Renders each PDF page to a PIL Image at the given DPI.
    """
    doc = fitz.open(pdf_path)
    pages: List[Image.Image] = []
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    for i in range(len(doc)):
        page = doc[i]
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        pages.append(img)
    doc.close()
    return pages

def images_to_pdf(images: List[Image.Image]) -> str:
    """
    Packages PIL images into a rasterized PDF using PyMuPDF for robust sizing.
    Returns path to a temp PDF.
    """
    out_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
    doc = fitz.open()
    for img in images:
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        rect = fitz.Rect(0, 0, img.width, img.height)
        page = doc.new_page(width=img.width, height=img.height)
        page.insert_image(rect, stream=buf.getvalue())
    doc.save(out_path, deflate=True, garbage=4)
    doc.close()
    return out_path
