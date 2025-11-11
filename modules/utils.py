import json
import os
import re  
from datetime import datetime
from dotenv import load_dotenv


load_dotenv()

from modules.vector_utils import index  

METADATA_FILE = os.path.join("data", "metadata.json")


def load_metadata():
    """Load existing metadata.json if available."""
    if not os.path.exists(METADATA_FILE):
        return {}
    with open(METADATA_FILE, "r") as f:
        return json.load(f)


def save_metadata(metadata):
    """Save metadata to metadata.json file."""
    os.makedirs(os.path.dirname(METADATA_FILE), exist_ok=True)
    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f, indent=4)


def mark_as_embedded(filename):
    """Mark a specific file as embedded (after upload)."""
    metadata = load_metadata()
    metadata[filename] = {
        "embedded": True,
        "timestamp": datetime.now().isoformat()
    }
    save_metadata(metadata)


def parse_filename_and_page_from_id(vector_id: str):
    """
    Infer filename and page from vector ID (e.g., 'test.docx_page_5_chunk_2').
    Returns (filename, page_num) — page_num as float or None.
    """
   
    patterns = [
        r"(.+?)_page_?(\d+(?:\.\d+)?)", 
        r"(.+?)#(\d+(?:\.\d+)?)",      
        r"(.+?)-page-?(\d+(?:\.\d+)?)", 
    ]
    for pattern in patterns:
        match = re.match(pattern, vector_id)
        if match:
            filename = match.group(1)
            page_str = match.group(2)
            try:
                page_num = float(page_str)  
            except ValueError:
                page_num = None
            return filename, page_num
   
    return vector_id, None


