
import json
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4

from app.research.source import ResearchSource


SOURCES_DIR = Path(__file__).resolve().parents[2] / "output" / "research"
SOURCES_FILE = SOURCES_DIR / "sources.json"


def save_source(source: ResearchSource):
    source.validate()
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)

    sources = load_sources()

    for existing in sources:
        same_title = (
            existing["title"].strip().casefold()
            == source.title.strip().casefold()
        )
        same_url = (
            existing["url"].strip().casefold()
            == source.url.strip().casefold()
        )

        if same_title and same_url:
            raise ValueError("Duplicate source already exists.")

    sources.append(asdict(source))
    _write_sources(sources)

    return SOURCES_FILE


def load_sources():
    if not SOURCES_FILE.exists():
        return []

    with SOURCES_FILE.open("r", encoding="utf-8") as file:
        sources = json.load(file)

    updated = False

    for source in sources:
        if not source.get("source_id"):
            source["source_id"] = str(uuid4())
            updated = True

    if updated:
        _write_sources(sources)

    return sources


def update_source(source_id: str, updates: dict):
    allowed_fields = {
        "title",
        "url",
        "source_type",
        "organization",
        "author",
        "publication_date",
        "verification_status",
        "notes",
    }

    if not updates:
        raise ValueError("No updates provided.")

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Invalid fields: {', '.join(sorted(invalid_fields))}"
        )

    sources = load_sources()

    for source in sources:
        if source["source_id"] == source_id:
            updated_source = source.copy()
            updated_source.update(updates)

            candidate = ResearchSource(
                title=updated_source["title"],
                url=updated_source["url"],
                source_type=updated_source["source_type"],
                organization=updated_source.get("organization", ""),
                author=updated_source.get("author", ""),
                publication_date=updated_source.get("publication_date"),
                verification_status=updated_source.get(
                    "verification_status", "pending"
                ),
                notes=updated_source.get("notes", ""),
                source_id=source_id,
            )

            candidate.validate()

            for existing in sources:
                if existing["source_id"] == source_id:
                    continue

                same_title = (
                    existing["title"].strip().casefold()
                    == candidate.title.strip().casefold()
                )
                same_url = (
                    existing["url"].strip().casefold()
                    == candidate.url.strip().casefold()
                )

                if same_title and same_url:
                    raise ValueError(
                        "Another source with the same details already exists."
                    )

            source.update(asdict(candidate))
            _write_sources(sources)
            return True

    raise ValueError("Source ID not found.")


def delete_source(source_id: str):
    sources = load_sources()
    remaining = [
        source for source in sources
        if source["source_id"] != source_id
    ]

    if len(remaining) == len(sources):
        raise ValueError("Source ID not found.")

    _write_sources(remaining)
    return True


def _write_sources(sources):
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)

    with SOURCES_FILE.open("w", encoding="utf-8") as file:
        json.dump(sources, file, ensure_ascii=False, indent=4)
