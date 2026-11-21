from app.db.database import get_document_chunks

document_id = "c0601e19-3fce-4c1b-84f2-27dbb63c65b0"

chunks = get_document_chunks(document_id)

print("Total chunks:", len(chunks))

for chunk in chunks:
    print("\nChunk index:", chunk["chunk_index"])
    print("Text:", chunk["chunk_text"][:150])
    print("Embedding dimensions:", len(chunk["embedding"]))


from app.db.database import get_all_document_chunks

chunks = get_all_document_chunks()

print("Total chunks across all documents:", len(chunks))

if chunks:
    print("\nFirst chunk:")
    print("Document:", chunks[0]["original_filename"])
    print("Chunk index:", chunks[0]["chunk_index"])
    print("Text:", chunks[0]["chunk_text"][:150])
    print("Embedding dimensions:", len(chunks[0]["embedding"]))

# Verify that the test document is also included
for chunk in chunks:
    if chunk["original_filename"] == "_OceanofPDF.com_The_Mom_Test_-_Rob_Fitzpatrick.pdf":
        print("\nThe Mom Test found!")
        print("Chunk index:", chunk["chunk_index"])
        print("Embedding dimensions:", len(chunk["embedding"]))
        break


# Test semantic search service before connecting to FastAPI
from app.services.retrieval_service import semantic_search

query = "How do I know if customers genuinely want my product?"

results = semantic_search(query)

print("\nSemantic Search Results:")

for result in results:
    print("\nDocument:", result["original_filename"])
    print("Chunk index:", result["chunk_index"])
    print("Similarity:", round(result["similarity"], 4))
    print("Text:", result["chunk_text"][:300])


# investigate duplicate
from collections import Counter

chunk_counts = Counter(
    (chunk["document_id"], chunk["chunk_index"])
    for chunk in get_all_document_chunks()
)

duplicates = {
    key: count
    for key, count in chunk_counts.items()
    if count > 1
}

print("Duplicate chunks:", duplicates)

# check if multiple ID exist for th same PDF
for chunk in get_all_document_chunks():
    if chunk["original_filename"] == "_OceanofPDF.com_The_Mom_Test_-_Rob_Fitzpatrick.pdf":
        print(
            chunk["document_id"],
            chunk["chunk_index"],
            chunk["original_filename"]
        )

# # remove the older upload.
# from app.services.document_service import remove_document

# remove_document("bb5136ff-c9fc-4199-a79c-55d466456f7b")

# print("Older document deleted.")

# Check if older upload still exists
from app.db.database import get_all_document_chunks

for chunk in get_all_document_chunks():
    if chunk["document_id"] == "bb5136ff-c9fc-4199-a79c-55d466456f7b":
        print("Older document still exists:", chunk)

# verify the other copy still exists
for chunk in get_all_document_chunks():
    if chunk["document_id"] == "c0601e19-3fce-4c1b-84f2-27dbb63c65b0":
        print(chunk["chunk_index"], chunk["original_filename"])


# Rerun semantic search to confirm the duplicate results are gone
results = semantic_search(
    "How do I know if customers genuinely want my product?"
)

for result in results:
    print(
        result["original_filename"],
        result["chunk_index"],
        round(result["similarity"], 4)
    )