import fitz  

def extract_text_from_pdf(file_content: bytes) -> str:

    doc = fitz.open(stream=file_content, filetype="pdf")
    
    full_text = ""

    for page in doc:

        full_text += page.get_text()
    
    doc.close()

    return " ".join(full_text.split())