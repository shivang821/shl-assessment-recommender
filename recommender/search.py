import re

from .catalog import Assessment


def find_titles(text: str, catalog: list[Assessment]) -> list[Assessment]:
    """Return catalog entries explicitly named in the request."""
    matches = []
    for assessment in catalog:
        title = re.escape(assessment.item.name.strip())
        if re.search(rf"(?<!\w){title}(?!\w)", text, re.IGNORECASE):
            matches.append(assessment)
    return matches[:5]
