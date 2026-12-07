
import pytest
import faiss
import copy
from app.services import vector_store
from app.db.database import get_all_document_chunks

#
@pytest.fixture
def preserve_vector_store(temporary_vector_store_files):
    # Save the original state.
    original_index = faiss.clone_index(vector_store.index)
    original_metadata = copy.deepcopy(vector_store.vector_metadata)

    yield

    # Restore the original state.
    vector_store.index = original_index

    vector_store.vector_metadata.clear()
    vector_store.vector_metadata.extend(original_metadata)

# Fixture: retrieves document chunks from SQLite.
@pytest.fixture
def stored_chunks():
    return get_all_document_chunks()


def test_vector_store_initialization(preserve_vector_store, stored_chunks):
    vector_store.initialize_vector_store()

    assert vector_store.index.ntotal == len(stored_chunks)      
    assert vector_store.index.ntotal == len(
        vector_store.vector_metadata 
    )


def test_vector_store_is_synchronized_with_sqlite(preserve_vector_store, stored_chunks):
    vector_store.initialize_vector_store()
    assert vector_store.validate_index(stored_chunks) is True

# v1
# def test_vector_store_recovers_from_missing_vector(stored_chunks, preserve_vector_store,temporary_vector_store_files):
#     # Simulate an outdated index by removing its last vector.
#     vector_store.rebuild_index(stored_chunks[:-1])

#     # Confirm the index is now inconsistent.
#     assert vector_store.index.ntotal != len(stored_chunks)

#     # Run the recovery mechanism.
#     vector_store.initialize_vector_store()

#     # Confirm the index has been rebuilt.
#     assert vector_store.index.ntotal == len(stored_chunks)
#     assert vector_store.validate_index(stored_chunks) is True

#v2: 
def test_vector_store_recovers_from_outdated_index(
    preserve_vector_store,
    stored_chunks
):
    # Create an outdated index.
    vector_store.rebuild_index(stored_chunks[:-1])

    # Persist the outdated index to temporary files.
    vector_store.save_index()

    # Confirm the saved index is outdated.
    assert vector_store.index.ntotal != len(stored_chunks)

    # Run startup recovery.
    vector_store.initialize_vector_store()

    # Confirm recovery.
    assert vector_store.index.ntotal == len(stored_chunks)
    assert vector_store.validate_index(stored_chunks) is True



@pytest.fixture
def temporary_vector_store_files(tmp_path, monkeypatch):
    # Create temporary paths for FAISS persistence.
    temporary_index_path = tmp_path / "faiss.index"
    temporary_metadata_path = tmp_path / "faiss_metadata.json"

    # Replace the real paths temporarily.
    monkeypatch.setattr(
        vector_store,
        "INDEX_PATH",
        temporary_index_path
    )

    monkeypatch.setattr(
        vector_store,
        "METADATA_PATH",
        temporary_metadata_path
    )

    return temporary_index_path, temporary_metadata_path


# Missing index file recovery test
def test_vector_store_recovers_when_index_file_is_missing(
    preserve_vector_store,
    stored_chunks
):
    # Build and save a valid index.
    vector_store.rebuild_index(stored_chunks)
    vector_store.save_index()

    # Confirm the index file exists.
    assert vector_store.INDEX_PATH.exists()

    # Simulate losing the FAISS index file.
    vector_store.INDEX_PATH.unlink()

    # Confirm the file is missing.
    assert not vector_store.INDEX_PATH.exists()

    # Run startup recovery.
    vector_store.initialize_vector_store()

    # Confirm the index was reconstructed.
    assert vector_store.INDEX_PATH.exists()
    assert vector_store.index.ntotal == len(stored_chunks)
    assert vector_store.validate_index(stored_chunks) is True

# The missing metadata file recovery test
def test_vector_store_recovers_when_metadata_file_is_missing(
    preserve_vector_store,
    stored_chunks
):
    # Build and save a valid index and metadata.
    vector_store.rebuild_index(stored_chunks)
    vector_store.save_index()

    # Confirm both files exist.
    assert vector_store.INDEX_PATH.exists()
    assert vector_store.METADATA_PATH.exists()

    # Simulate losing the metadata file.
    vector_store.METADATA_PATH.unlink()

    # Confirm the metadata file is missing.
    assert not vector_store.METADATA_PATH.exists()

    # Run startup recovery.
    vector_store.initialize_vector_store()

    # Confirm both files have been reconstructed.
    assert vector_store.INDEX_PATH.exists()
    assert vector_store.METADATA_PATH.exists()

    # Confirm the rebuilt index is synchronized with SQLite.
    assert vector_store.index.ntotal == len(stored_chunks)
    assert vector_store.validate_index(stored_chunks) is True


# test for corrupted metadata file recovery
def test_vector_store_recovers_from_corrupted_metadata(
    preserve_vector_store,
    stored_chunks
):
    # Build and save valid vector-store files.
    vector_store.rebuild_index(stored_chunks)
    vector_store.save_index()

    # Corrupt the metadata file.
    vector_store.METADATA_PATH.write_text(
        "{invalid json",
        encoding="utf-8"
    )

    # Run startup recovery.
    vector_store.initialize_vector_store()

    # Confirm the metadata file has been repaired.
    assert vector_store.METADATA_PATH.exists()
    assert vector_store.index.ntotal == len(stored_chunks)
    assert vector_store.validate_index(stored_chunks) is True


# test for corrupted FAISS index file recovery
def test_vector_store_recovers_from_corrupted_index(
    preserve_vector_store,
    stored_chunks
):
    # Build and save valid vector-store files.
    vector_store.rebuild_index(stored_chunks)
    vector_store.save_index()

    # Corrupt the FAISS index file.
    vector_store.INDEX_PATH.write_text(
        "this is not a valid FAISS index",
        encoding="utf-8"
    )

    # Run startup recovery.
    vector_store.initialize_vector_store()

    # Confirm the index has been reconstructed.
    assert vector_store.index.ntotal == len(stored_chunks)
    assert vector_store.validate_index(stored_chunks) is True


# test for retrieving matching embeddings
def test_vector_store_retrieves_matching_embedding(
    preserve_vector_store,
    stored_chunks
):
    # Build the index from SQLite embeddings.
    vector_store.rebuild_index(stored_chunks)

    # Select one stored chunk.
    target_chunk = stored_chunks[0]

    # Search using that chunk's own embedding.
    results = vector_store.search_embeddings(
        target_chunk["embedding"],
        top_k=1
    )

    # Confirm that a result was returned.
    assert len(results) == 1

    # Confirm that the matching chunk was retrieved.
    assert (
        results[0]["metadata"]["document_id"]
        == target_chunk["document_id"]
    )

    assert (
        results[0]["metadata"]["chunk_index"]
        == target_chunk["chunk_index"]
    )

    # The same embedding should have a similarity close to 1.
    assert results[0]["similarity"] > 0.99

# test for retrieving top-k embeddings
def test_vector_store_respects_top_k(
    preserve_vector_store,
    stored_chunks
):
    # Build the index.
    vector_store.rebuild_index(stored_chunks)

    # Search for the first chunk's embedding.
    results = vector_store.search_embeddings(
        stored_chunks[0]["embedding"],
        top_k=3
    )

    # Confirm that three results are returned.
    assert len(results) == 3

# test for empty index search
def test_vector_store_returns_empty_results_when_index_is_empty(
    preserve_vector_store
):
    # Ensure the index contains no vectors.
    vector_store.index.reset()
    vector_store.vector_metadata.clear()

    # Search using a sample 384-dimensional embedding.
    query_embedding = [0.1] * vector_store.EMBEDDING_DIMENSION

    results = vector_store.search_embeddings(
        query_embedding,
        top_k=5
    )

    assert results == []


# test for top-k larger than index size
def test_vector_store_handles_top_k_larger_than_index(
    preserve_vector_store,
    stored_chunks
):
    # Build the index.
    vector_store.rebuild_index(stored_chunks)

    # Request more results than the index contains.
    results = vector_store.search_embeddings(
        stored_chunks[0]["embedding"],
        top_k=len(stored_chunks) + 5
    )

    # Only valid indexed vectors should be returned.
    assert len(results) == len(stored_chunks)

    # No invalid metadata positions should appear.
    assert all(result["metadata"] for result in results)

@pytest.mark.parametrize("top_k", [0, -1])
def test_vector_store_rejects_invalid_top_k(
    preserve_vector_store,
    stored_chunks,
    top_k
):
    vector_store.rebuild_index(stored_chunks)

    with pytest.raises(ValueError):
        vector_store.search_embeddings(
            stored_chunks[0]["embedding"],
            top_k=top_k
        )

def test_vector_store_rejects_wrong_embedding_dimension(
    preserve_vector_store
):
    query_embedding = [0.1] * 100

    with pytest.raises(ValueError, match="dimension"):
        vector_store.search_embeddings(
            query_embedding,
            top_k=5
        )

def test_vector_store_rejects_zero_embedding(
    preserve_vector_store
):
    query_embedding = [0.0] * vector_store.EMBEDDING_DIMENSION

    with pytest.raises(ValueError, match="zero"):
        vector_store.search_embeddings(
            query_embedding,
            top_k=5
        )

@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")]
)
def test_vector_store_rejects_non_finite_embeddings(
    preserve_vector_store,
    invalid_value
):
    query_embedding = [0.1] * vector_store.EMBEDDING_DIMENSION
    query_embedding[0] = invalid_value

    with pytest.raises(ValueError, match="finite"):
        vector_store.search_embeddings(
            query_embedding,
            top_k=5
        )

def test_vector_store_rejects_non_numeric_embeddings(
    preserve_vector_store
):
    query_embedding = [0.1] * vector_store.EMBEDDING_DIMENSION
    query_embedding[0] = "hello"

    with pytest.raises(ValueError, match="numeric"):
        vector_store.search_embeddings(
            query_embedding,
            top_k=5
        )

def test_vector_store_rejects_wrong_embedding_dimension_on_add(
    preserve_vector_store
):
    embeddings = [[0.1] * 100]

    metadata = [{
        "document_id": "test-document",
        "chunk_index": 0,
        "original_filename": "test.pdf"
    }]

    with pytest.raises(ValueError, match="dimension"):
        vector_store.add_embeddings(embeddings, metadata)

def test_vector_store_rolls_back_when_metadata_update_fails(
    preserve_vector_store
):
    original_count = vector_store.index.ntotal
    original_metadata_count = len(vector_store.vector_metadata)

    embeddings = [[0.1] * vector_store.EMBEDDING_DIMENSION]

    metadata = [{
        "document_id": "test-document",
        "chunk_index": 0,
        "original_filename": "test.pdf"
    }]

    class FailingMetadataList(list):
        def extend(self, items):
            raise RuntimeError("Simulated metadata failure")

    original_metadata = vector_store.vector_metadata

    try:
        vector_store.vector_metadata = FailingMetadataList(original_metadata)

        with pytest.raises(RuntimeError, match="Simulated metadata failure"):
            vector_store.add_embeddings(embeddings, metadata)

        assert vector_store.index.ntotal == original_count
        assert len(vector_store.vector_metadata) == original_metadata_count

    finally:
        vector_store.vector_metadata = original_metadata

