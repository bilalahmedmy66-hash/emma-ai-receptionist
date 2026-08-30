from pathlib import Path

KNOWLEDGE_FILE = Path("business/knowledge/default.txt")


def get_business_knowledge():

    if not KNOWLEDGE_FILE.exists():
        return ""

    return KNOWLEDGE_FILE.read_text(encoding="utf-8")