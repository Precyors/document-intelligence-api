"""
# Test database connection
v1
from app.db.database import get_connection

connection = get_connection()

print("Database connection successful!")

connection.close()
"""

#  v2
# Test database connection and table creation

# from app.db.database import get_connection, create_documents_table

# create_documents_table()
# connection = get_connection()
# cursor = connection.cursor()
# cursor.execute("""
#     SELECT name
#     FROM sqlite_master
#     WHERE type = 'table'
# """)
# tables = cursor.fetchall()

# print("Database tables:", tables)
# connection.close


# V3
# Test inserting a document into the database
# from app.db.database import (
#     get_connection,
#     create_documents_table,
#     insert_document
# )

# create_documents_table()

# insert_document(
#     document_id="test-001",
#     original_filename="invoice.pdf",
#     stored_filename="abc123.pdf",
#     content_type="application/pdf",
#     file_path="storage/documents/abc123.pdf"
# )

# connection = get_connection()
# cursor = connection.cursor()
# cursor.execute("SELECT * FROM documents")
# documents = cursor.fetchall()

# for document in documents:
#     print(document)

# connection.close()

# v4
# Test inserting a document into the database and retrieving all documents
# Test get_all_documents()
# from app.db.database import get_all_documents

# documents = get_all_documents()

# for document in documents:
#     print(document)
#     print(f"Document ID: {document['document_id']}")
#     print(f"Original Filename: {document['original_filename']}")


# V5
# # Test retrieving one document by ID
# from app.db.database import get_document_by_id

# document = get_document_by_id("unknown-id")
# print(document)

# V6
# # Test the database deletion function
# from app.db.database import delete_document

# deleted = delete_document("test-001")
# print(deleted)

from app.db.database import (insert_document, 
                             delete_document,
                             add_extracted_text_column,
                             create_document_chunks_table,
                             insert_document_chunk,
                             get_connection)
add_extracted_text_column()

print("Extracted text column added successfully.")
insert_document(
    document_id="transaction-test-001",
    original_filename="transaction-test.pdf",
    stored_filename="transaction-test-001.pdf",
    content_type="application/pdf",
    file_path="storage/documents/transaction-test-001.pdf"
)

deleted = delete_document("transaction-test-001")
print("First deletion:", deleted)

deleted_again = delete_document("transaction-test-001")
print("Second deletion:", deleted_again)

connection = get_connection()

cursor = connection.cursor()

cursor.execute("PRAGMA table_info(documents)")

columns = [column[1] for column in cursor.fetchall()]

print("Table columns:", columns)

connection.close()


# Create a databse verification test
from app.db.database import get_document_by_id

document_id = "63023b82-2f51-4a1e-bf07-ae8b3bff6cc2"

document = get_document_by_id(document_id)

print("Document found:", document is not None)

if document is not None:
    print("Original filename:", document["original_filename"])
    print("Content type:", document["content_type"])
    print("File path:", document["file_path"])

    print("Extracted text:")
    print(document["extracted_text"])


    
# test creating the document_chunks table
create_document_chunks_table()
print("Document chunks table created successfully")

# Verify the table actually exists
connection = get_connection()

cursor = connection.cursor()

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
""")

tables = cursor.fetchall()

print("\nDatabase tables:")

for table in tables:
    print(table[0])

connection.close()

# Test foreign key enforcement
connection = get_connection()

cursor = connection.cursor()

cursor.execute("PRAGMA foreign_keys")

result = cursor.fetchone()

print("Foreign key enforcement:", result[0])

connection.close()


#  Test foreign key relationships
connection = get_connection()
cursor = connection.cursor()

cursor.execute("PRAGMA foreign_key_list(document_chunks)")

relationships = cursor.fetchall()

for relationship in relationships:
    print(relationship)

connection.close()



# Testing whether the function can actually save a chunk and its embedding
from app.db.database import (get_connection, 
                             get_document_chunks,
                            delete_document_chunks, 
                            insert_document_chunks)

test_embedding = [0.12, 0.45, 0.78]

insert_document_chunk(
    document_id="718439a2-11cc-4ee2-a430-01a8e5990033",
    chunk_index=0,
    chunk_text="This is a test document chunk.",
    embedding=test_embedding
)

print("Document chunk inserted successfully")

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT document_id, chunk_index, chunk_text, embedding
    FROM document_chunks
""")

rows = cursor.fetchall()

for row in rows:
    print(row)

connection.close()

# testing  retrieval and  confirm that the embedding comes back as a Python list.
chunks = get_document_chunks(
    "718439a2-11cc-4ee2-a430-01a8e5990033"
)

for chunk in chunks:
    print("\nRetrieved chunk:")
    print("Text:", chunk["chunk_text"])
    print("Embedding:", chunk["embedding"])
    print("Embedding type:", type(chunk["embedding"]))
    print("Embedding dimensions:", len(chunk["embedding"]))



# Test the delete document chunk function
deleted_count = delete_document_chunks(
    "718439a2-11cc-4ee2-a430-01a8e5990033"
)

print("\nChunks deleted:", deleted_count)

remaining_chunks = get_document_chunks(
    "718439a2-11cc-4ee2-a430-01a8e5990033"
)

print("Remaining chunks:", len(remaining_chunks))


# Test bulk insertion with two chunks.
test_document_id = "718439a2-11cc-4ee2-a430-01a8e5990033"

# Clear previous test chunks
delete_document_chunks(test_document_id)

test_chunks = [
    "Python is a programming language.",
    "FastAPI is a framework for building APIs."
]

test_embeddings = [
    [0.12, 0.45, 0.78],
    [0.21, 0.56, 0.89]
]

inserted_count = insert_document_chunks(
    test_document_id,
    test_chunks,
    test_embeddings
)

print("\nChunks inserted:", inserted_count)

retrieved_chunks = get_document_chunks(test_document_id)

print("Chunks retrieved:", len(retrieved_chunks))

for chunk in retrieved_chunks:
    print(chunk["chunk_index"], chunk["chunk_text"])
