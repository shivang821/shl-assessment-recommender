import json
from dataclasses import dataclass
from pathlib import Path

from .schemas import Recommendation

CATALOG_PATH = Path(__file__).resolve().parents[1] / "data" / "shl_product_catalog.json"
TYPE_CODES = {
    "Ability & Aptitude": "A",
    "Biodata & Situational Judgment": "B",
    "Competencies": "C",
    "Development & 360": "D",
    "Assessment Exercises": "E",
    "Knowledge & Skills": "K",
    "Personality & Behavior": "P",
    "Simulations": "S",
}


@dataclass(frozen=True)
class Assessment:
    item: Recommendation
    description: str


def load_catalog() -> list[Assessment]:
    with CATALOG_PATH.open(encoding="utf-8") as source:
        records = json.load(source, strict=False)
    return [
        Assessment(
            Recommendation(
                name=row["name"],
                url=row["link"],
                test_type=", ".join(TYPE_CODES[key] for key in row["keys"]),
            ),
            row.get("description") or "",
        )
        for row in records
    ]
