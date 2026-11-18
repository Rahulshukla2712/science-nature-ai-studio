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

    with TOPICS_FILE.open("w", encoding="utf-8") as file:
        json.dump(topics, file, ensure_ascii=False, indent=4)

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
        with TOPICS_FILE.open("w", encoding="utf-8") as file:
            json.dump(topics, file, ensure_ascii=False, indent=4)

    return topics