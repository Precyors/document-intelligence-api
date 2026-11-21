import pymupdf
from pathlib import Path

def extract_text_from_pdf(file_path: str):

    document = pymupdf.open(file_path)

    extracted_text = []

    for page in document:

        page_text = page.get_text()

        extracted_text.append(page_text)

    document.close()

    return "\n".join(extracted_text)


def extract_text_from_txt(file_path: str):

    with open(file_path, "r", encoding="utf-8") as file:

        extracted_text = file.read()

    return extracted_text



# Step 4: Create a unified extraction function
def extract_text(file_path: str):

    file_extension = Path(file_path).suffix.lower()

    if file_extension == ".pdf":
        return extract_text_from_pdf(file_path)

    if file_extension == ".txt":
        return extract_text_from_txt(file_path)

    raise ValueError("Unsupported document type")