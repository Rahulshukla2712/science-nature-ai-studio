
import json
from pathlib import Path

from app.research.topic_manager import load_topics
from app.research.source_manager import load_sources


LINKS_DIR = Path(__file__).resolve().parents[2] / "output" / "research"
LINKS_FILE = LINKS_DIR / "topic_source_links.json"


def load_links():
    if not LINKS_FILE.exists():
        return []

    with LINKS_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def link_source_to_topic(topic_id: str, source_id: str):
    topics = load_topics()
    sources = load_sources()

    topic_exists = any(
        topic["topic_id"] == topic_id for topic in topics
    )
    source_exists = any(
        source["source_id"] == source_id for source in sources
    )

    if not topic_exists:
        raise ValueError("Topic ID not found.")

    if not source_exists:
        raise ValueError("Source ID not found.")

    links = load_links()

    for link in links:
        if (
            link["topic_id"] == topic_id
            and link["source_id"] == source_id
        ):
            raise ValueError("This source is already linked to this topic.")

    links.append({
        "topic_id": topic_id,
        "source_id": source_id,
    })

    _write_links(links)
    return True


def get_topic_sources(topic_id: str):
    topics = load_topics()

    if not any(topic["topic_id"] == topic_id for topic in topics):
        raise ValueError("Topic ID not found.")

    sources = load_sources()
    links = load_links()

    linked_source_ids = {
        link["source_id"]
        for link in links
        if link["topic_id"] == topic_id
    }

    return [
        source for source in sources
        if source["source_id"] in linked_source_ids
    ]


def unlink_source_from_topic(topic_id: str, source_id: str):
    links = load_links()

    remaining = [
        link for link in links
        if not (
            link["topic_id"] == topic_id
            and link["source_id"] == source_id
        )
    ]

    if len(remaining) == len(links):
        raise ValueError("Topic-source link not found.")

    _write_links(remaining)
    return True


def _write_links(links):
    LINKS_DIR.mkdir(parents=True, exist_ok=True)

    with LINKS_FILE.open("w", encoding="utf-8") as file:
        json.dump(links, file, ensure_ascii=False, indent=4)
