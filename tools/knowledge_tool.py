import logging
from pathlib import Path

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = PROJECT_ROOT / "data" / "documents"

def search_kb(query: str) -> str:
    """Search company policy documents for relevant content."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query must not be empty.")

    try:
        documents = list(DOCUMENTS_DIR.glob("*.txt"))

        if not documents:
            raise FileNotFoundError("No knowledge-base documents found.")

        query_words = set(query.lower().split())
        matches = []

        for document in documents:
            content = document.read_text(encoding="utf-8")
            lines = content.splitlines()

            for line_number, line in enumerate(lines, start=1):
                if query_words.intersection(line.lower().split()):
                    matches.append(
                        f"Source: {document.name}, Line: {line_number}\n{line.strip()}"
                    )

        if not matches:
            return "No relevant information found in company documents."

        logger.info("Knowledge-base search completed.")

        return "\n\n".join(matches[:5])

    except OSError:
        logger.exception("Knowledge-base search failed.")
        raise