import json
from dataclasses import asdict
from pathlib import Path

from app.research.topic_manager import load_topics
from app.script.script_draft import ScriptDraft


SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "output" / "scripts"
SCRIPTS_FILE = SCRIPTS_DIR / "scripts.json"

UPDATABLE_FIELDS = {
    "title",
    "language",
    "platform",
    "hook",
    "sections",
    "conclusion",
    "status",
    "notes",
}


def save_script(script: ScriptDraft):
    script.validate()

    if not any(
        topic["topic_id"] == script.topic_id for topic in load_topics()
    ):
        raise ValueError("Topic ID not found.")

    scripts = load_scripts()

    for existing in scripts:
        if _is_duplicate(existing, script):
            raise ValueError("Duplicate script already exists.")

    scripts.append(asdict(script))
    _write_scripts(scripts)

    return SCRIPTS_FILE


def load_scripts():
    if not SCRIPTS_FILE.exists():
        return []

    with SCRIPTS_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_scripts_for_topic(topic_id: str):
    if not any(topic["topic_id"] == topic_id for topic in load_topics()):
        raise ValueError("Topic ID not found.")

    return [
        script for script in load_scripts()
        if script["topic_id"] == topic_id
    ]


def update_script(script_id: str, updates: dict):
    if not updates:
        raise ValueError("No updates provided.")

    invalid_fields = set(updates) - UPDATABLE_FIELDS

    if invalid_fields:
        raise ValueError(
            f"Invalid fields: {', '.join(sorted(invalid_fields))}"
        )

    scripts = load_scripts()

    for script in scripts:
        if script["script_id"] == script_id:
            candidate = ScriptDraft(**{**script, **updates})
            candidate.validate()

            for existing in scripts:
                if existing["script_id"] == script_id:
                    continue

                if _is_duplicate(existing, candidate):
                    raise ValueError(
                        "Another script with the same details already exists."
                    )

            script.update(asdict(candidate))
            _write_scripts(scripts)
            return True

    raise ValueError("Script ID not found.")


def delete_script(script_id: str):
    scripts = load_scripts()
    remaining = [
        script for script in scripts
        if script["script_id"] != script_id
    ]

    if len(remaining) == len(scripts):
        raise ValueError("Script ID not found.")

    _write_scripts(remaining)
    return True


def _is_duplicate(existing: dict, candidate: ScriptDraft):
    return (
        existing["topic_id"] == candidate.topic_id
        and existing["platform"] == candidate.platform
        and existing["language"] == candidate.language
        and existing["title"].strip().casefold()
        == candidate.title.strip().casefold()
    )


def _write_scripts(scripts):
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

    with SCRIPTS_FILE.open("w", encoding="utf-8") as file:
        json.dump(scripts, file, ensure_ascii=False, indent=4)