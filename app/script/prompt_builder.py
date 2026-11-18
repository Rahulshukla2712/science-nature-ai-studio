from pathlib import Path

from app.research.topic_manager import load_topics
from app.research.topic_source_manager import get_topic_sources


PROMPT_FILE = (
    Path(__file__).resolve().parents[2] / "prompts" / "video_script_prompt.md"
)
PLACEHOLDER = "[ENTER VIDEO TOPIC]"

LANGUAGE_NAMES = {"hi": "Hindi", "en": "English"}


def build_script_prompt(topic_id: str):
    topic = _find_topic(topic_id)

    sources = [
        source for source in get_topic_sources(topic_id)
        if source["verification_status"] != "rejected"
    ]

    template = load_template()
    topic_block = _format_topic_block(topic, sources)

    return template.replace(PLACEHOLDER, topic_block)


def load_template():
    text = PROMPT_FILE.read_text(encoding="utf-8")

    if PLACEHOLDER not in text:
        raise ValueError(
            f"Prompt template is missing the {PLACEHOLDER} placeholder."
        )

    return text


def _find_topic(topic_id: str):
    for topic in load_topics():
        if topic["topic_id"] == topic_id:
            return topic

    raise ValueError("Topic ID not found.")


def _format_topic_block(topic: dict, sources: list):
    language_code = topic.get("language", "hi")
    language = LANGUAGE_NAMES.get(language_code, language_code)

    lines = [
        topic["title"],
        "",
        f"- Category: {topic['category']}",
        f"- Preferred main language: {language}",
        f"- Target audience: {topic.get('target_audience', 'general')}",
        "",
        "Research questions:",
    ]

    questions = topic.get("research_questions", [])

    if questions:
        lines.extend(f"- {question}" for question in questions)
    else:
        lines.append("- None provided.")

    notes = topic.get("notes", "").strip()

    if notes:
        lines.extend(["", f"Notes: {notes}"])

    lines.extend(["", "Linked research sources:"])

    if sources:
        for number, source in enumerate(sources, start=1):
            lines.append(
                f"{number}. {source['title']} "
                f"({source['source_type']}, {source['verification_status']})"
                f" - {source['url']}"
            )
    else:
        lines.append(
            "No sources linked yet. "
            "Treat every factual claim as needing verification."
        )

    return "\n".join(lines)