import re
from typing import List, Dict, Any

# Patterns
AADHAAR = re.compile(r"\b(\d{4}\s?\d{4}\s?\d{4})\b")
PAN = re.compile(r"\b([A-Z]{5}\d{4}[A-Z])\b")
PHONE = re.compile(r"(?:\+?91[\s-]?)?[6-9]\d{9}\b")
EMAIL = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}\b")
DOB = re.compile(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b")
IFSC = re.compile(r"\b([A-Z]{4}0[A-Z0-9]{6})\b")

def _verhoeff_check(num: str) -> bool:
    # Aadhaar Verhoeff checksum
    d = [
        [0,1,2,3,4,5,6,7,8,9],
        [1,2,3,4,0,6,7,8,9,5],
        [2,3,4,0,1,7,8,9,5,6],
        [3,4,0,1,2,8,9,5,6,7],
        [4,0,1,2,3,9,5,6,7,8],
        [5,9,8,7,6,0,4,3,2,1],
        [6,5,9,8,7,1,0,4,3,2],
        [7,6,5,9,8,2,1,0,4,3],
        [8,7,6,5,9,3,2,1,0,4],
        [9,8,7,6,5,4,3,2,1,0]
    ]
    p = [
        [0,1,2,3,4,5,6,7,8,9],
        [1,5,7,6,2,8,3,0,9,4],
        [5,8,0,3,7,9,6,1,4,2],
        [8,9,1,6,0,4,3,5,2,7],
        [9,4,5,3,1,2,6,8,7,0],
        [4,2,8,6,5,7,3,9,0,1],
        [2,7,9,3,8,0,6,4,1,5],
        [7,0,4,6,9,1,3,2,5,8]
    ]
    inv = [0,4,3,2,1,5,6,7,8,9]
    s = ''.join(num.split())
    c = 0
    for i, ch in enumerate(reversed(s)):
        c = d[c][p[i % 8][int(ch)]]
    return c == 0

def detect_pii(ocr_pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Returns detections:
    [{"page_index": int, "bbox": [x,y,w,h], "cls": str, "text": str}]
    """
    detections: List[Dict[str, Any]] = []
    for page in ocr_pages:
        pidx = page["page_index"]
        for w in page["words"]:
            txt = w["text"]
            x, y, bw, bh = w["bbox"]
            # Aadhaar with Verhoeff validation
            m = AADHAAR.search(txt)
            if m and _verhoeff_check(m.group(1)):
                detections.append({"page_index": pidx, "bbox": [x, y, bw, bh], "cls": "aadhaar", "text": txt})
                continue
            if PAN.fullmatch(txt):
                detections.append({"page_index": pidx, "bbox": [x, y, bw, bh], "cls": "pan", "text": txt})
                continue
            if PHONE.fullmatch(txt):
                detections.append({"page_index": pidx, "bbox": [x, y, bw, bh], "cls": "phone", "text": txt})
                continue
            if EMAIL.fullmatch(txt):
                detections.append({"page_index": pidx, "bbox": [x, y, bw, bh], "cls": "email", "text": txt})
                continue
            if DOB.fullmatch(txt):
                detections.append({"page_index": pidx, "bbox": [x, y, bw, bh], "cls": "dob", "text": txt})
                continue
            if IFSC.fullmatch(txt):
                detections.append({"page_index": pidx, "bbox": [x, y, bw, bh], "cls": "ifsc", "text": txt})
                continue
    return detections
