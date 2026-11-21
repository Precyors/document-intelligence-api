from app.services.extraction_service import (extract_text_from_pdf,
                                            extract_text_from_txt,
                                            extract_text)


file_path = "storage/documents/exam0PG.pdf"

extracted_text = extract_text_from_pdf(file_path)

print(extracted_text)


txt_file_path = "storage/documents/test_extraction.txt"

txt_extracted_text = extract_text_from_txt(txt_file_path)

print("\n--- TXT EXTRACTION ---")
print(txt_extracted_text)

# Unified Extraction
print("\n--- UNIFIED EXTRACTION ---")

pdf_text = extract_text("storage/documents/exam0PG.pdf")

txt_text = extract_text("storage/documents/test_extraction.txt")

print("PDF extraction successful:", len(pdf_text) > 0)
print("TXT extraction successful:", len(txt_text) > 0)