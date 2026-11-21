from pathlib import Path
from unittest.mock import patch

from app.services.document_service import remove_document
from app.db.database import (
    insert_document,
    get_document_by_id,
    delete_document
)


document_id = "failure-test-001"

file_path = Path("storage/documents/failure-test.pdf")


# Remove leftovers from a previous test run
if get_document_by_id(document_id) is not None:
    delete_document(document_id)

if file_path.exists():
    file_path.unlink()


# Create test file
file_path.parent.mkdir(parents=True, exist_ok=True)

file_path.write_bytes(b"Test PDF content")


# Insert test database record
insert_document(
    document_id=document_id,
    original_filename="failure-test.pdf",
    stored_filename="failure-test.pdf",
    content_type="application/pdf",
    file_path=str(file_path)
)

with patch(
    "app.services.document_service.delete_document",
    side_effect=Exception("Simulated database failure")
):

    try:
        remove_document(document_id)

    except Exception as error:
        print("Error:", error)


print("Original file exists:", file_path.exists())
print("Original file restored:", file_path.exists())

print(
    "Temporary files:",
    list(file_path.parent.glob("*.deleting"))
)


document = get_document_by_id("failure-test-001")
print("Database record exists:", document is not None)

