from pathlib import Path
import fitz

class PdfLoader:
    def extract_pages(self, file_path: Path) -> list[dict]:
        pages: list[dict] = []
        with fitz.open(file_path) as document:
            for index, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append({"page": index, "text": text})
        return pages
