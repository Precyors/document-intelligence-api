from importlib.metadata import metadata
import uuid
import shutil
from pathlib import Path
from fastapi import UploadFile, HTTPException
import app
from app.db.database import (
    insert_document,
    get_all_documents,
    get_document_by_id,
    delete_document,
    update_extracted_text,
    search_documents,
    insert_document_chunks,
    get_all_document_chunks
)
from app.services.extraction_service import extract_text
from app.services.chunking_service import chunk_text
from app.services.embedding_service import generate_chunk_embeddings
from app.services.vector_store import add_embeddings, save_index, rebuild_index
import logging
logger = logging.getLogger(__name__)
# #v1
# def save_document(file: UploadFile):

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

# Add validation function
ALLOWED_EXTENSIONS = {".pdf", ".txt"}

MAX_FILE_SIZE = 10 * 1024 * 1024

# V1
# def validate_document(file: UploadFile):

#     file_extension = Path(file.filename).suffix.lower()

#     if file_extension not in ALLOWED_EXTENSIONS:
#         raise HTTPException(
#             status_code=400,
#             detail="Unsupported file extension"
#         )

#     if file.content_type not in ["application/pdf", "text/plain"]:
#         raise HTTPException(
#             status_code=400,
#             detail="Unsupported file content type"
#         )
#     # Add PDF signature validation
#     # This is called a file signature or magic number. It helps us identify the actual file format rather than trusting its extension.
#     if file_extension == ".pdf":

#         file_header = file.file.read(5)

#         file.file.seek(0)

#         if file_header != b"%PDF-":
#             raise HTTPException(
#                 status_code=400,
#                 detail="Invalid PDF file content"
#             )
#     # Add Txt content validation
#     if file_extension == ".txt":

#         try:
#             file.file.read().decode("utf-8")

#         except UnicodeDecodeError:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Invalid text file encoding. UTF-8 is required."
#             )

#         finally:
#             file.file.seek(0)

#     # FILE SIZE VALIDATION

#     file.file.seek(0, 2)

#     file_size = file.file.tell()

#     file.file.seek(0)

#     if file_size > MAX_FILE_SIZE:
#         raise HTTPException(
#             status_code=413,
#             detail="File size exceeds the 10 MB limit"
#         )
    

# V2
# What improved?
# Two changes:
# - Size validation comes first: oversized files are rejected before content is read and decoded.
# - MIME types use a dictionary: instead of maintaining a separate list, each allowed extension maps to its expected MIME type.

def validate_document(file: UploadFile):

    # 1. FILE SIZE VALIDATION
    file.file.seek(0, 2)

    file_size = file.file.tell()

    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit"
        )

    # 2. FILE EXTENSION VALIDATION
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file extension"
        )

    # 3. MIME TYPE VALIDATION
    allowed_content_types = {
        ".pdf": "application/pdf",
        ".txt": "text/plain"
    }

    if file.content_type != allowed_content_types[file_extension]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file content type"
        )

    # 4. PDF SIGNATURE VALIDATION
    if file_extension == ".pdf":

        file_header = file.file.read(5)

        file.file.seek(0)

        if file_header != b"%PDF-":
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file content"
            )

    # 5. TXT ENCODING VALIDATION
    if file_extension == ".txt":

        try:
            file.file.read().decode("utf-8")

        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid text file encoding. UTF-8 is required."
            )

        finally:
            file.file.seek(0)

def save_document(file: UploadFile):
    
    validate_document(file)

    storage_dir = Path("storage/documents")

    storage_dir.mkdir(parents=True, exist_ok=True)

    document_id = str(uuid.uuid4())

    file_extension = Path(file.filename).suffix

    stored_filename = f"{document_id}{file_extension}"

    file_path = storage_dir / stored_filename

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

         # 2. Extract text
        extracted_text = extract_text(str(file_path))

            # 3. Insert document metadata
        insert_document(
            document_id=document_id,
            original_filename=file.filename,
            stored_filename=stored_filename,
            content_type=file.content_type,
            file_path=str(file_path)
        )

        # 4.Update the database with extracted text
        update_extracted_text(document_id, extracted_text)
        # update_extracted_text() uses an SQL UPDATE statement. That means the document must already exist in the database before we call it.
        # 5. Split extracted text into chunks
        chunks = chunk_text(extracted_text)
        # 6. Generate embeddings for each chunk
        embeddings = generate_chunk_embeddings(chunks)
        # 7. Store chunks and embeddings in the database
        insert_document_chunks(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings       
        )
        metadata = [
        {
        "document_id": document_id,
        "chunk_index": index,
        "original_filename": file.filename
        }
        for index in range(len(chunks))
        ]

        add_embeddings(
            embeddings=embeddings,
            metadata=metadata
        )

        save_index()
    #v1
    # except Exception:
    #    # Remove the database record if it was created
    #     delete_document(document_id)

    #    # Remove the physical file if processing fails
    #     if file_path.exists():
    #         file_path.unlink()

    #     # re-raise the original exception
    #     raise

    # #v2: fine-grained error handling with staged deletion and index rebuilding
    # except Exception:
    #    # Remove the database record
    #     delete_document(document_id)

    #    # Remove the physical file
    #     if file_path.exists():
    #         file_path.unlink()

    #     # Rebuild FAISS using the remaining database records
    #     chunks = get_all_document_chunks()
    #     rebuild_index(chunks)

    #     #Save the corrected index
    #     save_index()

    #      # Re-raise the original exception
    #     raise


    # V3: Enhanced error handling with nested try-except for cleanup and logging
    except Exception:
        try:
        # Remove the database record
            delete_document(document_id)

        # Remove the physical file
            if file_path.exists():
                file_path.unlink()

        # Rebuild FAISS from the remaining database records
            remaining_chunks = get_all_document_chunks()
            rebuild_index(remaining_chunks)

        # Save the corrected index
            save_index()

        except Exception:
            logger.exception("Cleanup failed after document upload error.")

        #Preserve the original upload error
        raise

    return {
        "document_id": document_id,
        "original_filename": file.filename,
        "stored_filename": stored_filename,
        "content_type": file.content_type,
        "message": "Document uploaded and saved successfully"
    }
    
# Get all documents
def get_documents(skip:int=0, limit:int=10):
    documents = get_all_documents(
        skip=skip,
        limit=limit

    )
    return documents

# Search documents by query
def search_documents_service(search_term: str):
    documents = search_documents(search_term)
    return documents

# Get document by ID
def get_document(document_id):
    document = get_document_by_id(document_id)
    return document

# Get extracted text by document ID
def get_document_text(document_id):

    document = get_document_by_id(document_id)

    if document is None:
        return None

    return document["extracted_text"]

# Remove document by ID
# V1
# def remove_document(document_id):

#     document = get_document_by_id(document_id)

#     if document is None:
#         return False

#     file_path = Path(document["file_path"])

#     if file_path.exists():
#         file_path.unlink()

#     delete_document(document_id)

#     return True

# remove document by ID
# Advanced version with staged deletion and error handling
def remove_document(document_id):

    document = get_document_by_id(document_id)

    if document is None:
        return False

    file_path = Path(document["file_path"])

    staged_path = None

    if file_path.exists():

        staged_path = file_path.with_name(
            f"{file_path.name}.{uuid.uuid4().hex}.deleting"
        )

        file_path.replace(staged_path)

    try:
        deleted = delete_document(document_id)

        if not deleted:
            if staged_path and staged_path.exists():
                staged_path.replace(file_path)

            return False

    except Exception:
        if staged_path and staged_path.exists():
            staged_path.replace(file_path)

        raise

    if staged_path and staged_path.exists():
        try:
            staged_path.unlink()
        except OSError:
            # The database record is deleted, but file cleanup failed.
            # The staged file will need manual or automated cleanup.
            pass

    # remaining_chunks=get_all_document_chunks()
    # rebuild_index(remaining_chunks) 
    # save_index()
    # """This does three things:
    #    1.Retrieves all remaining chunks from SQLite.
    #    2. Rebuilds FAISS without the deleted document's vectors.
    #    3. Saves the updated FAISS index and metadata to disk.
    #    """
    try: 
        remaining_chunks=get_all_document_chunks()
        rebuild_index(remaining_chunks)
        save_index()

    except:
        logger.exception(
            "Document deleted from SQLite, but FAISS synchronization failed"
        )
        raise


    return True
