# Cleanup test files after test
from pathlib import Path
from app.db.database import delete_document

delete_document("failure-test-001")

file_path = Path("storage/documents/failure-test.pdf")

if file_path.exists():
    file_path.unlink()