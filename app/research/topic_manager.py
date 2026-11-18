import json
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4

from app.research.topic import ResearchTopic

TOPICS_DIR = Path(__file__).resolve().parents[2] / "output" / "research"
TOPICS_FILE = TOPICS_DIR / "topics.json"


def save_topic(topic: ResearchTopic):
    topic.validate()
    TOPICS_DIR.mkdir(parents=True, exist_ok=True)

    topics = load_topics()

    for existing in topics:
        same_title = existing["title"].strip().casefold() == topic.title.strip().casefold()
        same_category = existing["category"].strip().casefold() == topic.category.strip().casefold()
        same_language = existing.get("language", "hi") == topic.language

        if same_title and same_category and same_language:
            raise ValueError("Duplicate topic already exists.")

    topics.append(asdict(topic))
    _write_topics(topics)

    return TOPICS_FILE


def load_topics():
    if not TOPICS_FILE.exists():
        return []

    with TOPICS_FILE.open("r", encoding="utf-8") as file:
        topics = json.load(file)

    updated = False

    for topic in topics:
        if not topic.get("topic_id"):
            topic["topic_id"] = str(uuid4())
            updated = True

    if updated:
        _write_topics(topics)

    return topics


def update_topic(topic_id: str, updates: dict):
    allowed_fields = {
        "title",
        "category",
        "language",
        "target_audience",
        "research_questions",
        "source_urls",
        "notes",
    }

    if not updates:
        raise ValueError("No updates provided.")

    invalid_fields = set(updates) - allowed_fields
    if invalid_fields:
        raise ValueError(f"Invalid fields: {', '.join(sorted(invalid_fields))}")

    topics = load_topics()

    for topic in topics:
        if topic["topic_id"] == topic_id:
            updated_topic = topic.copy()
            updated_topic.update(updates)

            candidate = ResearchTopic(
                title=updated_topic["title"],
                category=updated_topic["category"],
                language=updated_topic.get("language", "hi"),
                target_audience=updated_topic.get("target_audience", "general"),
                research_questions=updated_topic.get("research_questions", []),
                source_urls=updated_topic.get("source_urls", []),
                notes=updated_topic.get("notes", ""),
                topic_id=topic_id,
            )
            candidate.validate()

            for existing in topics:
                if existing["topic_id"] == topic_id:
                    continue

                same_title = existing["title"].strip().casefold() == candidate.title.strip().casefold()
                same_category = existing["category"].strip().casefold() == candidate.category.strip().casefold()
                same_language = existing.get("language", "hi") == candidate.language

                if same_title and same_category and same_language:
                    raise ValueError("Another topic with the same details already exists.")

            topic.update(asdict(candidate))
            _write_topics(topics)
            return True

    raise ValueError("Topic ID not found.")


def delete_topic(topic_id: str):
    topics = load_topics()
    remaining = [topic for topic in topics if topic["topic_id"] != topic_id]

    if len(remaining) == len(topics):
        raise ValueError("Topic ID not found.")

    _write_topics(remaining)
    return True


def _write_topics(topics):
    TOPICS_DIR.mkdir(parents=True, exist_ok=True)

    with TOPICS_FILE.open("w", encoding="utf-8") as file:
        json.dump(topics, file, ensure_ascii=False, indent=4)