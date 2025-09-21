from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os

from app.ocr import ocr_pdf
from app.pii import detect_pii
from app.redact import apply_redactions_to_images
from app.utils import pdf_to_images, images_to_pdf

app = FastAPI(title="PII Redactor Prototype", version="0.1.0")

# Allow local frontends to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for prototype; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/redact")
async def redact_endpoint(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # Save uploaded file to a temp location
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        data = await file.read()
        tmp.write(data)
        pdf_path = tmp.name

    try:
        # Render PDF pages to PIL images
        images = pdf_to_images(pdf_path, dpi=300)

        # OCR per page (English, Hindi, Tamil)
        ocr_pages = ocr_pdf(images, langs="eng+hin+tam")

        # Detect PII from OCR tokens
        detections = detect_pii(ocr_pages)

        # Draw black boxes on detected regions
        redacted_images = apply_redactions_to_images(images, detections, padding_ratio=0.06)

        # Package back to PDF (rasterized for safety)
        out_pdf = images_to_pdf(redacted_images)

        return FileResponse(out_pdf, media_type="application/pdf", filename="redacted.pdf")
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
    finally:
        try:
            os.remove(pdf_path)
        except Exception:
            pass
