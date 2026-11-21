def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50):

    # Add validation
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")
    
    words = text.split()

    chunks = []

    step_size = chunk_size - overlap

    for start in range(0, len(words), step_size):

        chunk = words[start:start + chunk_size]

        chunks.append(" ".join(chunk))

    return chunks