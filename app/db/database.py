"""
import sqlite3


def get_connection():
    connection = sqlite3.connect("database/documents.db")

    return connection
"""


from pathlib import Path
import sqlite3
import json
DB_PATH = "database/documents.db"
# def get_connection():
#     connection = sqlite3.connect("database/documents.db")
#     return connection

#v2. for foreign key support
# def get_connection():

#     connection = sqlite3.connect(DB_PATH)

#     connection.execute("PRAGMA foreign_keys = ON")

#     return connection

def get_connection():

    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.execute("PRAGMA foreign_keys = ON")

    return connection

def create_documents_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            document_id TEXT PRIMARY KEY,
            original_filename TEXT NOT NULL,
            stored_filename TEXT NOT NULL,
            content_type TEXT,
            file_path TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    connection.close()



def create_document_chunks_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            chunk_text TEXT NOT NULL,
            embedding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (document_id)
            REFERENCES documents(document_id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()

    connection.close()

def insert_document_chunk(
    document_id: str,
    chunk_index: int,
    chunk_text: str,
    embedding: list
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        embedding_json = json.dumps(embedding)

        cursor.execute("""
            INSERT INTO document_chunks (
                document_id,
                chunk_index,
                chunk_text,
                embedding
            )
            VALUES (?, ?, ?, ?)
        """, (
            document_id,
            chunk_index,
            chunk_text,
            embedding_json
        ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

# 
def get_document_chunks(document_id: str):

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                document_id,
                chunk_index,
                chunk_text,
                embedding,
                created_at
            FROM document_chunks
            WHERE document_id = ?
            ORDER BY chunk_index ASC
        """, (document_id,))

        rows = cursor.fetchall()

        chunks = []

        for row in rows:

            chunk = dict(row)

            chunk["embedding"] = json.loads(chunk["embedding"])

            chunks.append(chunk)

        return chunks

    finally:
        connection.close()

# Get all documents chunk
def get_all_document_chunks():
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                document_chunks.document_id,
                documents.original_filename,
                document_chunks.chunk_index,
                document_chunks.chunk_text,
                document_chunks.embedding
            FROM document_chunks
            JOIN documents
                ON document_chunks.document_id = documents.document_id
            ORDER BY document_chunks.document_id, document_chunks.chunk_index
        """)

        rows = cursor.fetchall()

        chunks = []

        for row in rows:
            chunk = dict(row)
            chunk["embedding"] = json.loads(chunk["embedding"])
            chunks.append(chunk)

        return chunks

    finally:
        connection.close()

# Prevent duplicate chunks
def delete_document_chunks(document_id: str):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM document_chunks
            WHERE document_id = ?
        """, (document_id,))

        deleted_count = cursor.rowcount

        connection.commit()

        return deleted_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Bulk insertion: modified insert_document_chunks function to handle multiple chunks and embeddings at once
def insert_document_chunks(document_id: str, chunks: list[str], embeddings: list[list]):

    if len(chunks) != len(embeddings):
        raise ValueError("Number of chunks must match number of embeddings")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        records = []

        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):

            embedding_json = json.dumps(embedding)

            records.append((
                document_id,
                index,
                chunk,
                embedding_json
            ))

        cursor.executemany("""
            INSERT INTO document_chunks (
                document_id,
                chunk_index,
                chunk_text,
                embedding
            )
            VALUES (?, ?, ?, ?)
        """, records)

        connection.commit()

        return len(records)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def replace_document_chunks(
    document_id: str,
    chunks: list[str],
    embeddings: list[list[float]]
):
    if len(chunks) != len(embeddings):
        raise ValueError("Number of chunks must match number of embeddings")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM document_chunks
            WHERE document_id = ?
        """, (document_id,))

        records = [
            (
                document_id,
                index,
                chunk,
                json.dumps(embedding)
            )
            for index, (chunk, embedding) in enumerate(
                zip(chunks, embeddings)
            )
        ]

        cursor.executemany("""
            INSERT INTO document_chunks (
                document_id,
                chunk_index,
                chunk_text,
                embedding
            )
            VALUES (?, ?, ?, ?)
        """, records)

        connection.commit()

        return len(records)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()        

# insert document function for inserting document metadata into the database
def insert_document(
    document_id,
    original_filename,
    stored_filename,
    content_type,
    file_path
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO documents (
            document_id,
            original_filename,
            stored_filename,
            content_type,
            file_path
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        document_id,
        original_filename,
        stored_filename,
        content_type,
        file_path
    ))

    connection.commit()

    connection.close()


#def get_all_documents():
def get_all_documents(skip: int = 0, limit: int = 10):

    connection = get_connection()
    connection.row_factory = sqlite3.Row  # Enable row factory to return rows as dictionaries
    
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            document_id,
            original_filename,
            stored_filename,
            content_type,
            file_path,
            created_at
        FROM documents
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?     
    """, (limit, skip))

    #documents = cursor.fetchall()- v1- list of tuples
    #documents = [dict(document) for document in documents]

    rows = cursor.fetchall()

    documents = [dict(row) for row in rows]

    connection.close()

    return documents

def search_documents(search_term: str):

    connection = get_connection()

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            document_id,
            original_filename,
            content_type,
            created_at
        FROM documents
        WHERE extracted_text LIKE ?
        ORDER BY created_at DESC
    """, (f"%{search_term}%",))

    rows = cursor.fetchall()

    documents = [dict(row) for row in rows]

    connection.close()

    return documents


# Get a document by its ID
def get_document_by_id(document_id):

    connection = get_connection()

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            document_id,
            original_filename,
            stored_filename,
            content_type,
            file_path,
            created_at,
            extracted_text
        FROM documents
        WHERE document_id = ?
    """, (document_id,))

    document = cursor.fetchone()

    if document is not None:
        document = dict(document)

    connection.close()

    return document

# delete a document by its ID
#  V1
# def delete_document(document_id):

#     connection = get_connection()

#     cursor = connection.cursor()

#     cursor.execute("""
#         DELETE FROM documents
#         WHERE document_id = ?
#     """, (document_id,))

#     connection.commit()

#     deleted = cursor.rowcount > 0

#     connection.close()

#     return deleted

# A more robust version of the delete_document function with error handling
def delete_document(document_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            DELETE FROM documents
            WHERE document_id = ?
        """, (document_id,))

        deleted = cursor.rowcount > 0
        connection.commit()
        return deleted

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def add_extracted_text_column():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(documents)")

    columns = [column[1] for column in cursor.fetchall()]

    if "extracted_text" not in columns:

        cursor.execute("""
            ALTER TABLE documents
            ADD COLUMN extracted_text TEXT
        """)

    connection.commit()
    connection.close()


def update_extracted_text(document_id, extracted_text):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE documents
            SET extracted_text = ?
            WHERE document_id = ?
        """, (extracted_text, document_id))

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def update_document_chunk_embedding(
    document_id: str,
    chunk_index: int,
    embedding: list[float]
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE document_chunks
            SET embedding = ?
            WHERE document_id = ?
            AND chunk_index = ?
        """, (
            json.dumps(embedding),
            document_id,
            chunk_index
        ))

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

