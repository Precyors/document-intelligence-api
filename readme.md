# Document Intelligence API

A document intelligence backend built with FastAPI. It allows users to upload PDF and TXT documents, extract their content, generate vector embeddings, and retrieve relevant information through semantic search.

## Features

- **Document Upload:** Upload PDF and TXT files.
- **Text Extraction:** Extract text from uploaded documents using PyMuPDF.
- **Text Chunking:** Split extracted content into smaller chunks for processing and retrieval.
- **Embedding Generation:** Generate vector embeddings using FastEmbed.
- **Vector Search:** Use FAISS for similarity-based document retrieval.
- **Metadata Storage:** Store document information and chunk metadata in SQLite.
- **API Documentation:** Explore and test endpoints through FastAPI's interactive Swagger UI.

## Tech Stack

- Python
- FastAPI
- SQLite
- FAISS
- FastEmbed
- PyMuPDF
- Pydantic
- Uvicorn

## Project Structure

```text
document-intelligence-api/
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── services/
│   └── main.py
├── tests/
├── database/
├── storage/
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd document-intelligence-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root and add the required configuration.

Do not commit your `.env` file or expose API keys.

### 6. Start the API

```bash
uvicorn app.main:app --reload
```

### 7. Explore the API

Open the following address in your browser:

```text
http://127.0.0.1:8000/docs
```

## Testing

Run the test suite with:

```bash
pytest
```

## Current Status

The project currently supports document ingestion, text extraction, chunking, embedding generation, persistent vector storage, and semantic retrieval.

Further development will focus on improving retrieval quality, reliability, and production readiness.