from app.services.chunking_service import chunk_text


text = " ".join([f"word{i}" for i in range(1, 21)])

chunks = chunk_text(
    text,
    chunk_size=10,
    overlap=2
)

print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\nChunk {i + 1}:")
    print(chunk)




# Test invalid chunk size
try:
    chunk_text(text, chunk_size=0, overlap=2)
except ValueError as error:
    print("\nInvalid chunk size:", error)


# Test invalid overlap
try:
    chunk_text(text, chunk_size=10, overlap=10)
except ValueError as error:
    print("\nInvalid overlap:", error)