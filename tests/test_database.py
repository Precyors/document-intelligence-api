
import pytest

from app.db import database


@pytest.fixture
def temporary_database(tmp_path, monkeypatch):
    """Provide an isolated SQLite database for each test."""

    test_database_path = tmp_path / "test_documents.db"

    monkeypatch.setattr(
        database,
        "DB_PATH",
        str(test_database_path)
    )

    database.create_documents_table()
    database.add_extracted_text_column()
    database.create_document_chunks_table()

    return test_database_path


def test_temporary_database_is_created(temporary_database):
    assert temporary_database.exists()


def test_insert_and_retrieve_document(temporary_database):
    database.insert_document(
        document_id="test-001",
        original_filename="invoice.pdf",
        stored_filename="abc123.pdf",
        content_type="application/pdf",
        file_path="storage/documents/abc123.pdf"
    )

    document = database.get_document_by_id("test-001")

    assert document is not None
    assert document["document_id"] == "test-001"
    assert document["original_filename"] == "invoice.pdf"
    assert document["content_type"] == "application/pdf"


def test_retrieve_nonexistent_document(temporary_database):
    document = database.get_document_by_id("unknown-id")

    assert document is None


def test_delete_document(temporary_database):
    database.insert_document(
        document_id="test-002",
        original_filename="report.pdf",
        stored_filename="report.pdf",
        content_type="application/pdf",
        file_path="storage/documents/report.pdf"
    )

    deleted = database.delete_document("test-002")

    assert deleted is True
    assert database.get_document_by_id("test-002") is None


def test_insert_and_retrieve_document_chunks(temporary_database):
    database.insert_document(
        document_id="test-003",
        original_filename="notes.pdf",
        stored_filename="notes.pdf",
        content_type="application/pdf",
        file_path="storage/documents/notes.pdf"
    )

    chunks = [
        "Python is a programming language.",
        "FastAPI is a framework for building APIs."
    ]

    embeddings = [
        [0.12, 0.45, 0.78],
        [0.21, 0.56, 0.89]
    ]

    inserted_count = database.insert_document_chunks(
        "test-003",
        chunks,
        embeddings
    )

    retrieved_chunks = database.get_document_chunks("test-003")

    assert inserted_count == 2
    assert len(retrieved_chunks) == 2
    assert retrieved_chunks[0]["chunk_text"] == chunks[0]
    assert retrieved_chunks[0]["embedding"] == embeddings[0]
    assert isinstance(retrieved_chunks[0]["embedding"], list)


def test_delete_document_chunks(temporary_database):
    database.insert_document(
        document_id="test-004",
        original_filename="notes.pdf",
        stored_filename="notes.pdf",
        content_type="application/pdf",
        file_path="storage/documents/notes.pdf"
    )

    database.insert_document_chunks(
        "test-004",
        ["A test chunk."],
        [[0.12, 0.45, 0.78]]
    )

    deleted_count = database.delete_document_chunks("test-004")

    remaining_chunks = database.get_document_chunks("test-004")

    assert deleted_count == 1
    assert remaining_chunks == []


def test_document_deletion_cascades_to_chunks(temporary_database):
    database.insert_document(
        document_id="test-005",
        original_filename="notes.pdf",
        stored_filename="notes.pdf",
        content_type="application/pdf",
        file_path="storage/documents/notes.pdf"
    )

    database.insert_document_chunks(
        "test-005",
        ["A test chunk."],
        [[0.12, 0.45, 0.78]]
    )

    database.delete_document("test-005")

    remaining_chunks = database.get_document_chunks("test-005")

    assert remaining_chunks == []


def test_insert_document_chunks_rejects_mismatched_counts(
    temporary_database
):
    database.insert_document(
        document_id="test-006",
        original_filename="notes.pdf",
        stored_filename="notes.pdf",
        content_type="application/pdf",
        file_path="storage/documents/notes.pdf"
    )

    with pytest.raises(ValueError):
        database.insert_document_chunks(
            "test-006",
            ["First chunk", "Second chunk"],
            [[0.12, 0.45, 0.78]]
        )


def test_replace_document_chunks(temporary_database):
    database.insert_document(
        document_id="test-007",
        original_filename="notes.pdf",
        stored_filename="notes.pdf",
        content_type="application/pdf",
        file_path="storage/documents/notes.pdf"
    )

    database.insert_document_chunks(
        "test-007",
        ["Old chunk"],
        [[0.12, 0.45, 0.78]]
    )

    new_chunks = ["New first chunk", "New second chunk"]
    new_embeddings = [
        [0.11, 0.22, 0.33],
        [0.44, 0.55, 0.66]
    ]

    replaced_count = database.replace_document_chunks(
        "test-007",
        new_chunks,
        new_embeddings
    )

    retrieved_chunks = database.get_document_chunks("test-007")

    assert replaced_count == 2
    assert len(retrieved_chunks) == 2
    assert retrieved_chunks[0]["chunk_text"] == "New first chunk"
    assert retrieved_chunks[1]["chunk_text"] == "New second chunk"
