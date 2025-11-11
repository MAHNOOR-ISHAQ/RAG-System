import os, io, PyPDF2
from docx import Document
from pptx import Presentation
from openpyxl import load_workbook
from pdf2image import convert_from_path
from PIL import Image
import aspose.words as aw
from modules.ocr_utils import extract_text_from_image


def load_pdf(path):
    pages = []
    pdf_reader = PyPDF2.PdfReader(open(path, "rb"))
    images = convert_from_path(path, dpi=200)

    for i, page in enumerate(pdf_reader.pages, start=1):
        text = page.extract_text() or ""
        if i - 1 < len(images):
            ocr_text = extract_text_from_image(images[i - 1])
            if ocr_text.strip():
                text += f"\n\n[OCR TEXT]\n{ocr_text}"
        pages.append({"page": i, "text": text, "type": "Page"})
    return pages


def load_docx(path):
    aw_doc = aw.Document(path)
    aw_doc.update_page_layout()
    layout_collector = aw.layout.LayoutCollector(aw_doc)
    doc = Document(path)

    pages = {}
    img_counter = 0

    def get_page_number(text_snippet):
        for para in aw_doc.get_child_nodes(aw.NodeType.PARAGRAPH, True):
            text = para.to_string(aw.SaveFormat.TEXT).strip()
            if text and text_snippet.startswith(text[:30]):  
                return layout_collector.get_start_page_index(para)
        return 1

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        page_num = get_page_number(text)
        pages.setdefault(page_num, []).append(text)

    for shape in aw_doc.get_child_nodes(aw.NodeType.SHAPE, True):
        shape = shape.as_shape()
        if not shape.has_image:
            continue

        img_counter += 1
        page_num = layout_collector.get_start_page_index(shape)  

        img_bytes = shape.image_data.image_bytes
        img = Image.open(io.BytesIO(img_bytes))
        debug_path = f"debug_docx_image_page{page_num}_{img_counter}.png"
        img.save(debug_path)

        ocr_text = extract_text_from_image(img, debug_save_path=debug_path)
        pages.setdefault(page_num, []).append(f"[OCR TEXT FROM IMAGE — Page {page_num}]\n{ocr_text.strip()}")

    return [
        {"page": p, "text": "\n".join(pages[p]), "type": "TextSection"}
        for p in sorted(pages.keys())
    ]


def load_pptx(path):
    prs = Presentation(path)
    slides = []
    for i, slide in enumerate(prs.slides, start=1):
        text = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                text.append(shape.text.strip())
            if hasattr(shape, "image"):
                image_stream = io.BytesIO(shape.image.blob)
                image = Image.open(image_stream)
                ocr_text = extract_text_from_image(image)
                if ocr_text.strip():
                    text.append(f"[OCR TEXT]\n{ocr_text}")
        slides.append({"page": i, "text": "\n".join(text), "type": "Slide"})
    return slides


def load_xlsx(path):
    wb = load_workbook(path, data_only=True)
    sheets_text = []
    img_counter = 0

    for i, sheet in enumerate(wb.sheetnames, start=1):
        ws = wb[sheet]
        content = []

        for row in ws.iter_rows(values_only=True):
            content.append(" | ".join([str(cell) if cell else "" for cell in row]))
        sheet_text = "\n".join(content).strip()

        ocr_results = []
        if hasattr(ws, "_images") and ws._images:
            for img_obj in ws._images:
                img_counter += 1
                try:
                    img_bytes = img_obj._data()
                    img = Image.open(io.BytesIO(img_bytes))
                    debug_path = f"debug_xlsx_image_{sheet}_{img_counter}.png"
                    img.save(debug_path)
                    ocr_text = extract_text_from_image(img, debug_save_path=debug_path)
                    if ocr_text.strip():
                        ocr_results.append(f"[OCR TEXT FROM IMAGE — {sheet}]\n{ocr_text.strip()}")
                except Exception as e:
                    print(f"Failed OCR for image {img_counter} in {sheet}: {e}")

        combined_text = sheet_text + ("\n\n" + "\n\n".join(ocr_results) if ocr_results else "")
        sheets_text.append({"page": i, "text": combined_text, "sheet_name": sheet, "type": "Sheet"})

    return sheets_text


def load_image(path):
    img = Image.open(path)
    text = extract_text_from_image(img)
    return [{"page": 1, "text": f"[OCR TEXT]\n{text}", "type": "ImageFile"}]
