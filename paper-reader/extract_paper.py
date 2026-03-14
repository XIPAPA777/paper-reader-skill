#!/usr/bin/env python3
"""
extract_paper.py — Extract text and images from academic paper PDFs.
Usage: python extract_paper.py <pdf_path> <output_dir>
"""
import sys
import os
import json


def extract_with_pymupdf(pdf_path, output_dir):
    """Primary extractor using PyMuPDF (fitz). Extracts text + images."""
    import fitz

    doc = fitz.open(pdf_path)
    pages = []
    full_text = ""

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")
        pages.append({"page": page_num + 1, "text": text})
        full_text += f"\n--- Page {page_num + 1} ---\n{text}"

    # Extract images
    images_dir = os.path.join(output_dir, "images")
    os.makedirs(images_dir, exist_ok=True)
    image_list = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        for img_idx, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            try:
                pix = fitz.Pixmap(doc, xref)
                # Skip tiny images (icons, decorations)
                if pix.width < 50 or pix.height < 50:
                    pix = None
                    continue
                # Convert CMYK to RGB
                if pix.n - pix.alpha > 3:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                img_filename = f"fig_p{page_num + 1}_{img_idx + 1}.png"
                img_path = os.path.join(images_dir, img_filename)
                pix.save(img_path)
                image_list.append({
                    "path": img_path,
                    "filename": img_filename,
                    "page": page_num + 1,
                    "width": pix.width,
                    "height": pix.height
                })
                pix = None
            except Exception:
                continue

    metadata = doc.metadata or {}
    page_count = len(doc)
    doc.close()

    return {
        "text": full_text,
        "pages": pages,
        "images": image_list,
        "metadata": metadata,
        "page_count": page_count
    }


def extract_with_pdfplumber(pdf_path, output_dir):
    """Fallback extractor using pdfplumber. Text only, no images."""
    import pdfplumber

    pages = []
    full_text = ""

    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            pages.append({"page": i + 1, "text": text})
            full_text += f"\n--- Page {i + 1} ---\n{text}"

    return {
        "text": full_text,
        "pages": pages,
        "images": [],
        "metadata": {},
        "page_count": len(pages)
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_paper.py <pdf_path> [output_dir]")
        sys.exit(1)

    pdf_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./tmp/paper_extract"
    os.makedirs(output_dir, exist_ok=True)

    # Try PyMuPDF first, fall back to pdfplumber
    try:
        result = extract_with_pymupdf(pdf_path, output_dir)
        extractor = "PyMuPDF"
    except ImportError:
        try:
            result = extract_with_pdfplumber(pdf_path, output_dir)
            extractor = "pdfplumber"
        except ImportError:
            print(json.dumps({"error": "No PDF library available. Install PyMuPDF or pdfplumber."}))
            sys.exit(1)

    # Save full text
    text_path = os.path.join(output_dir, "full_text.txt")
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(result["text"])

    # Save metadata
    meta_path = os.path.join(output_dir, "metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({
            "extractor": extractor,
            "pdf_metadata": result["metadata"],
            "images": result["images"],
            "page_count": result["page_count"],
            "text_length": len(result["text"])
        }, f, ensure_ascii=False, indent=2)

    # Output summary to stdout
    print(json.dumps({
        "status": "success",
        "extractor": extractor,
        "text_length": len(result["text"]),
        "page_count": result["page_count"],
        "image_count": len(result["images"]),
        "output_dir": output_dir,
        "text_file": text_path,
        "metadata_file": meta_path
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
