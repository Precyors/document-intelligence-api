# Document Intelligence API

A document processing and question-answering API that allows users to upload PDF and TXT documents, extract and process their contents, perform semantic search, and ask questions using Retrieval-Augmented Generation (RAG).

The system combines document processing, vector search, and large language models to make information stored in documents easier to retrieve and understand.

## Live Demo

- **API base URL:** https://document-intelligence-api-arf3.onrender.com
- **Interactive API documentation:** https://document-intelligence-api-arf3.onrender.com/docs
- **OpenAPI schema:** https://document-intelligence-api-arf3.onrender.com/openapi.json

The API is deployed on Render's free instance for demonstration. The service may take some time to respond after a period of inactivity because the free instance can spin down.

> **Demo storage limitation:** The deployment uses Render's ephemeral filesystem. Uploaded documents, SQLite records, and FAISS index files are stored on the service's local filesystem and may be lost when the instance restarts, spins down, or is redeployed. Do not use this demo deployment for important or persistent data.

## Features

- **Document Upload:** Upload PDF and TXT files.
- **Text Extraction:** Extract text from uploaded documents.
- **Text Chunking:** Divide extracted text into smaller, overlapping chunks.
- **Semantic Embeddings:** Generate vector representations using FastEmbed.
- **Local Persistence:** Store document metadata, extracted text, and chunks in SQLite, and persist the FAISS index and metadata to disk.
- **Vector Search:** Use FAISS for similarity-based retrieval.
- **RAG Question Answering:** Retrieve relevant document chunks and use an LLM to generate answers.
- **Document Management:** List, retrieve, search, and delete uploaded documents.
- **Input Validation:** Validate file extensions, MIME types, file size, and file content.

## Architecture

The application follows a service-oriented structure, separating API routes, document processing, database operations, retrieval, and LLM interaction.

### Document ingestion

1. A user uploads a PDF or TXT file.
2. The application validates and saves the file.
3. Text is extracted from the document.
4. Extracted text is divided into overlapping chunks.
5. FastEmbed generates embeddings for the chunks.
6. Document metadata and chunks are stored in SQLite.
7. Embeddings and associated metadata are added to FAISS.
8. The FAISS index and metadata are persisted to disk.

### Question answering

1. A user submits a question.
2. FastEmbed generates an embedding for the question.
3. FAISS retrieves semantically similar document chunks.
4. Relevant chunks are assembled into a context.
5. The context and question are sent to the Groq-hosted language model.
6. The generated answer is returned through the API.

If no sufficiently relevant information is retrieved, the application returns a fallback response instead of calling the LLM.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | API development |
| SQLite | Relational data storage |
| FAISS | Vector similarity search |
| FastEmbed | Text embedding generation |
| Sentence Transformers | Embedding model |
| PyMuPDF | PDF text extraction |
| Groq | LLM inference |
| OpenAI Python SDK | Groq API communication |
| Pydantic Settings | Application configuration |
| Pytest | Automated testing |

**Embedding model:** `sentence-transformers/all-MiniLM-L6-v2`

**Vector dimensions:** 384

**FAISS index:** `IndexFlatIP` with normalized embeddings for cosine similarity search.

**LLM:** `openai/gpt-oss-20b` through Groq.

## Project Structure

```text
document-intelligence-api/
├── app/
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   └── database.py
│   ├── services/
│   │   ├── document_service.py
│   │   ├── extraction_service.py
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── retrieval_service.py
│   │   ├── vector_store.py
│   │   └── llm_service.py
│   └── main.py
├── database/          # Generated locally
├── storage/
│   └── documents/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── readme.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Precyors/document-intelligence-api.git
cd document-intelligence-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
source .venv/bin/activate
```

### 3. Install application dependencies

```bash
pip install -r requirements.txt
```

Install development dependencies (for running tests):

```bash
pip install -r requirements-dev.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
APP_ENV=development
DEBUG=False
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your actual Groq API key.

Never commit your `.env` file or expose API keys publicly.

## Running the Application

Start the development server:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Deployment

The application is deployed as a Render Web Service.

The deployment uses the following commands:

**Build command**

```bash
pip install -r requirements.txt
```

**Start command**

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Set `GROQ_API_KEY` as an environment variable in the Render service settings. Do not put secret values in the repository.

The current free deployment is intended for demonstration. For durable hosting, the application needs persistent storage or external managed services for its uploaded files, relational data, and vector index.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health check |
| POST | `/documents` | Upload and process a document |
| GET | `/documents` | List uploaded documents |
| GET | `/documents/search` | Search documents |
| GET | `/documents/semantic-search` | Perform semantic search |
| POST | `/documents/ask` | Ask questions about uploaded documents |
| GET | `/documents/{document_id}` | Retrieve document metadata |
| GET | `/documents/{document_id}/text` | Retrieve extracted document text |
| DELETE | `/documents/{document_id}` | Delete a document |

## Example Usage

### Upload a document

Send a `POST` request to:

```text
/documents
```

Use `multipart/form-data` with a file field containing a PDF or TXT document.

### Ask a question

Send a `POST` request to:

```text
/documents/ask
```

Request body:

```json
{
  "question": "What does the document say about customer feedback?",
  "top_k": 5
}
```

Example response:

```json
{
  "question": "What does the document say about customer feedback?",
  "answer": "The document explains..."
}
```

The answer depends on the contents of the uploaded documents.

## Testing

Run the automated tests:

```bash
python -m pytest -v
```

The current automated test suite includes database and vector-store tests.

## Current Limitations

- Supports PDF and TXT documents only.
- The deployed Render free instance uses ephemeral local storage. Data is not guaranteed to survive restarts, spin-downs, or redeployments.
- The vector store uses FAISS `IndexFlatIP`, which performs exact similarity search.
- Authentication and user-level access control are not currently implemented.
- Answers depend on the quality of document extraction and retrieval.

## Future Improvements

Potential areas for further development include:

- Authentication and authorization.
- Support for additional document formats.
- More advanced retrieval and reranking.
- Improved source attribution in generated answers.
- Persistent storage and production monitoring.

## License

This project is currently available for educational and portfolio purposes. A formal license can be added separately.
