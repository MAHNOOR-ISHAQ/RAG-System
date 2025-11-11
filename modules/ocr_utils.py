import os
import numpy as np
from PIL import Image
import io
from paddleocr import PaddleOCR

ocr = PaddleOCR(use_textline_orientation=True, lang='en', text_rec_score_thresh=0.5)

def extract_text_from_image(img, debug_save_path=None):
    print(" Starting OCR extraction...")

    try:
        if isinstance(img, str):
            if not os.path.exists(img):
                print(f" Image not found: {img}")
                return ""
            img = Image.open(img)

        if not isinstance(img, Image.Image):
            raise ValueError(f"Invalid image type: {type(img)}")

        img = img.convert("RGB")
        if debug_save_path:
            img.save(debug_save_path)

        img_np = np.array(img)
        results = ocr.predict(img_np)

        texts = []
        if results and isinstance(results, list) and results[0]:
            result_block = results[0]
            if isinstance(result_block, dict) and "rec_texts" in result_block:
                texts = result_block.get("rec_texts", [])
            elif isinstance(result_block, list):
                for line in result_block:
                    if len(line) >= 2 and isinstance(line[1], tuple):
                        texts.append(line[1][0])
        return "\n".join(texts) if texts else "No text detected."

    except Exception as e:
        print(f" OCR failed: {e}")
        return ""
