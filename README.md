#  RAG_SYSTEM

RAG_SYSTEM is a **Retrieval-Augmented Generation (RAG)** pipeline that lets you ask natural-language questions about your own documents.  
It uses:
- **Pinecone** for semantic vector search
- **SentenceTransformer** for text embeddings
- **Ollama (tiny llama)** for local LLM responses
- **PaddleOCR** for reading text from embedded images in files

---

##  Installation & Setup

### 1️ Create and Activate a Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux
2️ Install Dependencies
bash
Copy code
pip install -r requirements.txt
3️ Create a .env File in the Root Directory
Add your environment variables:

ini
Copy code
API_KEY=your_pinecone_api_key
INDEX_NAME=rag-demo
DATA_FOLDER=data
EMBEDDING_DIM=384
 Usage
1️ Prepare and Upload Vectors
Embed your documents into Pinecone:

bash
Copy code
python prepare_vectors.py
2️ Ask Questions
Query your indexed documents using Ollama + Pinecone:

bash
Copy code
python query_rag.py
 Project Structure
bash
Copy code
RAG_SYSTEM/
├── data/                # Input documents
├── modules/             # Core reusable modules
│   ├── file_loaders.py  # Load PDF, DOCX, PPTX, XLSX, Images
│   ├── ocr_utils.py     # OCR text extraction
│   └── vector_utils.py  # Splitting, embedding, and uploading
├── prepare_vectors.py   # Document embedding entry point
├── query_rag.py         # Ask questions to your documents
├── .env                 # Secrets/config variables
├── .gitignore           # Ignored files/folders
└── README.md            # Project info (this file)
 Features
Extracts text and OCR from multiple document formats (.pdf, .docx, .pptx, .xlsx)

Generates embeddings using SentenceTransformer

Stores and searches vectors with Pinecone

Answers queries with LLaMA 3.2 via Ollama

 Requirements
Python 3.10+

Pinecone account and API key

Ollama installed and running locally
(Run with ollama run llama3.2:3b before querying)

 Author
Developed by: Mahnoor Ishaq