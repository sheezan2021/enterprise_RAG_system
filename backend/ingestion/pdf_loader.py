import os


def load_pdf_text(file_path: str) -> list[dict]:
    """Load text content from a PDF/text file and return pages"""
    chunks = []
    try:
        # For our synthetic data, we use .txt files as PDF content
        if file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(file_path)
                content = ""
                for i, page in enumerate(reader.pages):
                    text = page.extract_text() or ""
                    content += text + "\n"
            except Exception:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

        # Split into logical sections by chapters or headers
        sections = content.split('\n\n')
        page_num = 1
        current_section = ""

        for section in sections:
            section = section.strip()
            if not section:
                continue
            current_section += section + "\n\n"
            # Create chunk when section is big enough
            if len(current_section) > 300:
                chunks.append({
                    "content": current_section.strip(),
                    "page": page_num,
                    "source": os.path.basename(file_path)
                })
                current_section = ""
                page_num += 1

        # Add remaining content
        if current_section.strip():
            chunks.append({
                "content": current_section.strip(),
                "page": page_num,
                "source": os.path.basename(file_path)
            })

    except Exception as e:
        print(f"Error loading PDF {file_path}: {e}")

    return chunks
