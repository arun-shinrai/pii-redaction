from typing import List, Dict, Any
import pytesseract
from PIL import Image

def ocr_pdf(images: List[Image.Image], langs: str = "eng+hin+tam") -> List[Dict[str, Any]]:
    """
    Runs OCR on each page image and returns a list of page dicts:
    [
      {
        "page_index": int,
        "size": (w, h),
        "words": [{"text": str, "bbox": [x,y,w,h], "conf": float}]
      }, ...
    ]
    """
    pages = []
    for idx, img in enumerate(images):
        data = pytesseract.image_to_data(img, lang=langs, output_type=pytesseract.Output.DICT)
        words = []
        n = len(data["text"])
        for i in range(n):
            txt = (data["text"][i] or "").strip()
            if not txt:
                continue
            # Confidence in Tesseract is 0-100; normalize to 0-1
            conf_raw = data["conf"][i]
            try:
                conf = float(conf_raw) / 100.0 if conf_raw != "-1" else 0.0
            except Exception:
                conf = 0.0
            x, y, w, h = data["left"][i], data["top"][i], data["width"][i], data["height"][i]
            words.append({"text": txt, "bbox": [x, y, w, h], "conf": conf})
        pages.append({"page_index": idx, "size": img.size, "words": words})
    return pages
