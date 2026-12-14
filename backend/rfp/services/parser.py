import re
from abc import ABC, abstractmethod


class RfpParser(ABC):
    @abstractmethod
    def parse(self, content: str | bytes) -> list[dict]:
        ...

    def get_text(self, content: str | bytes) -> str:
        return ""


class PlainTextParser(RfpParser):
    def get_text(self, content: str | bytes) -> str:
        return content.decode("utf-8", errors="replace") if isinstance(content, bytes) else content

    def parse(self, content: str | bytes) -> list[dict]:
        text = self.get_text(content)
        sections = []
        lines = text.strip().split("\n")
        current_section = None
        current_content = []

        for line in lines:
            stripped = line.strip()
            if re.match(r"^(#{1,3}\s|\d+\.\s|[A-Z][A-Z\s]+:)", stripped):
                if current_section:
                    sections.append({
                        "heading": current_section,
                        "content": "\n".join(current_content).strip(),
                    })
                current_section = stripped
                current_content = []
            else:
                current_content.append(stripped)

        if current_section:
            sections.append({
                "heading": current_section,
                "content": "\n".join(current_content).strip(),
            })

        return sections


class PdfParser(RfpParser):
    def _extract_text(self, content: bytes) -> str:
        import pdfplumber
        import io

        text_parts = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return "\n".join(text_parts)

    def get_text(self, content: str | bytes) -> str:
        if isinstance(content, bytes):
            return self._extract_text(content)
        return content

    def parse(self, content: str | bytes) -> list[dict]:
        text = self.get_text(content)
        return PlainTextParser().parse(text)


class DocxParser(RfpParser):
    def _extract_text(self, content: bytes) -> str:
        from docx import Document
        import io

        doc = Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)

    def get_text(self, content: str | bytes) -> str:
        if isinstance(content, bytes):
            return self._extract_text(content)
        return content

    def parse(self, content: str | bytes) -> list[dict]:
        text = self.get_text(content)
        return PlainTextParser().parse(text)


class ParserFactory:
    _parsers = {
        "txt": PlainTextParser,
        "pdf": PdfParser,
        "docx": DocxParser,
    }

    @classmethod
    def get_parser(cls, file_type: str = "txt") -> RfpParser:
        parser_cls = cls._parsers.get(file_type, PlainTextParser)
        return parser_cls()


def extract_competitor_mentions(text: str, competitor_names: list[str]) -> list[str]:
    mentioned = []
    text_lower = text.lower()
    for name in competitor_names:
        if name.lower() in text_lower:
            mentioned.append(name)
    return mentioned
