from fastapi import FastAPI, Query, UploadFile, File, HTTPException

from app.services.document_service import (
    save_document,
    get_documents,
    get_document,
    remove_document,
    get_document_text,
    search_documents_service
)

from app.db.database import (
    create_documents_table,
    create_document_chunks_table,
    add_extracted_text_column
)
from app.services.retrieval_service import semantic_search
from contextlib import asynccontextmanager
from app.services.vector_store import initialize_vector_store
from pydantic import BaseModel, Field
from app.services.llm_service import answer_question

class QuestionRequest(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    top_k: int = Field(default=5, ge=1, le=20)


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     initialize_vector_store()

#     yield

@asynccontextmanager
async def lifespan(app: FastAPI):

    create_documents_table()
    create_document_chunks_table()
    add_extracted_text_column()

    initialize_vector_store()

    yield

app = FastAPI(
    title="Document Intelligence API",
    description="An API for uploading, processing and querying documents.",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "Welcome to the Document Intelligence API",
        "status": "running"
    }


# #v1
# @app.post("/documents")
# async def upload_document(file: UploadFile = File(...)):
#     return {
#         "filename": file.filename,
#         "content_type": file.content_type,
#         "message": "Document uploaded successfully"
#     }





# #v2
# @app.post("/documents")
# async def upload_document(file: UploadFile = File(...)):
    
#     storage_dir = Path("storage/documents")

#     storage_dir.mkdir(parents=True, exist_ok=True)

#     file_path = storage_dir / file.filename

#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     return {
#         "filename": file.filename,
#         "content_type": file.content_type,
#         "saved_to": str(file_path),
#         "message": "Document uploaded and saved successfully" 
#     }

    
# # v3
# @app.post("/documents")
# async def upload_document(file: UploadFile = File(...)):

#     storage_dir = Path("storage/documents")

#     storage_dir.mkdir(parents=True, exist_ok=True)

#     document_id = str(uuid.uuid4())

#     file_extension = Path(file.filename).suffix

#     stored_filename = f"{document_id}{file_extension}"

#     file_path = storage_dir / stored_filename

#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     return {
#         "document_id": document_id,
#         "original_filename": file.filename,
#         "stored_filename": stored_filename,
#         "content_type": file.content_type,
#         "message": "Document uploaded and saved successfully"
#     } 


# Logic from v3 has been moved to a separate service file for better organization and maintainability.
@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):

    result = save_document(file)

    return result


# # v1
# # add endpoint to list all documents
# @app.get("/documents")
# def list_documents():

#     documents = get_documents()

#     return {
#         "total_documents": len(documents),
#         "documents": documents # # One thing to notice: your response currently exposes file_path, which reveals an internal storage location. We should avoid exposing internal filesystem paths to API client
#     }

# Safer version of the list_documents endpoint that does not expose internal file paths 
@app.get("/documents")
def list_documents(skip:int=Query(default=0,ge=0), limit:int=Query(default=10,ge=1,le=100)):

    documents = get_documents(
        skip=skip,
        limit=limit
    )

    public_documents = []

    for document in documents:

        public_documents.append({
            "document_id": document["document_id"],
            "original_filename": document["original_filename"],
            "content_type": document["content_type"],
            "created_at": document["created_at"]
        })

    return {
        "total_documents": len(public_documents),
        "documents": public_documents
    }

# add the search document before the get document by ID endpoint. so FastAPI doesnt interpret search as a document ID.

# @app.get("/documents/search")
# def search_documents_endpoint(q: str):

# Improved search endpoint with query parameter validation
@app.get("/documents/search")
def search_documents_endpoint(
    q: str = Query(min_length=2, max_length=200)
):

    documents = search_documents_service(q)

    return {
        "search_term": q,
        "total_results": len(documents),
        "documents": documents
    }

@app.get("/documents/semantic-search")
def semantic_search_endpoint(
    q: str = Query(min_length=2, max_length=500),
    top_k: int = Query(default=5, ge=1, le=20)
):

    results = semantic_search(
        query=q,
        top_k=top_k
    )

    return {
        "query": q,
        "total_results": len(results),
        "results": results
    }

@app.post("/documents/ask")
def ask_question_endpoint(request: QuestionRequest):

    answer = answer_question(
        question=request.question,
        top_k=request.top_k
    )

    return {
        "question": request.question,
        "answer": answer
    }

@app.get("/documents/{document_id}")
def retrieve_document(document_id: str):

    document = get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "document_id": document["document_id"],
        "original_filename": document["original_filename"],
        "content_type": document["content_type"],
        "created_at": document["created_at"]
    }



@app.delete("/documents/{document_id}")
def delete_document_endpoint(document_id: str):

    deleted = remove_document(document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }

# Retrieve document text endpoint
@app.get("/documents/{document_id}/text")
def retrieve_document_text(document_id: str):

    extracted_text = get_document_text(document_id)

    if extracted_text is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "document_id": document_id,
        "extracted_text": extracted_text
    }
