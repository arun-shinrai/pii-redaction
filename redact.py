from typing import List, Dict, Any
from PIL import Image, ImageDraw

def apply_redactions_to_images(
    images: List[Image.Image],
    detections: List[Dict[str, Any]],
    padding_ratio: float = 0.05
) -> List[Image.Image]:
    """
    Draws black rectangles over detected PII on each page image.
    padding_ratio expands each box slightly (e.g., 0.05 = 5%).
    """
    by_page: Dict[int, List[Dict[str, Any]]] = {}
    for d in detections:
        by_page.setdefault(d["page_index"], []).append(d)

    out_pages: List[Image.Image] = []
    for idx, img in enumerate(images):
        img = img.copy()
        draw = ImageDraw.Draw(img)
        page_dets = by_page.get(idx, [])
        for det in page_dets:
            x, y, w, h = det["bbox"]
            pad = int(min(w, h) * padding_ratio)
            box = [x - pad, y - pad, x + w + pad, y + h + pad]
            draw.rectangle(box, fill="black")
        out_pages.append(img)
    return out_pages
