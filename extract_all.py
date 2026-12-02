#!/usr/bin/env python3
"""Extract metadata + full text for all uploaded PDFs."""
import os, json, glob, re
from pypdf import PdfReader
import pdfplumber

UPLOAD_DIR = "/workspace/.uploads"
OUT_DIR = "/workspace/.uploads_extracted"
os.makedirs(OUT_DIR, exist_ok=True)

pdfs = sorted(glob.glob(os.path.join(UPLOAD_DIR, "*.pdf")))
print(f"Found {len(pdfs)} PDFs")

for path in pdfs:
    fname = os.path.basename(path)
    print(f"\n{'='*60}")
    print(f"FILE: {fname}")
    print(f"{'='*60}")

    # --- pypdf metadata ---
    try:
        reader = PdfReader(path)
        meta = reader.metadata or {}
        print(f"[pypdf] pages={len(reader.pages)}")
        for k, v in meta.items():
            print(f"  {k}: {v}")
    except Exception as e:
        print(f"[pypdf] ERROR: {e}")

    # --- pdfplumber: extract all pages to text file + print first 2500 chars ---
    base = os.path.splitext(fname)[0]
    out_txt = os.path.join(OUT_DIR, base + ".txt")
    full_text = []
    try:
        with pdfplumber.open(path) as pdf:
            print(f"[pdfplumber] pages={len(pdf.pages)}")
            for i, page in enumerate(pdf.pages):
                t = page.extract_text() or ""
                full_text.append(f"--- PAGE {i+1} ---\n{t}")
        with open(out_txt, "w", encoding="utf-8") as f:
            f.write("\n\n".join(full_text))
        # Print first ~3000 chars for quick review
        preview = "\n".join(full_text[:8])[:4000]
        print(f"\n--- TEXT PREVIEW (first 8 pages / 4000 chars) ---")
        print(preview)
    except Exception as e:
        print(f"[pdfplumber] ERROR: {e}")
