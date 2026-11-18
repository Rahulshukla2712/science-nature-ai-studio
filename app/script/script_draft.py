from dataclasses import dataclass, field
from typing import List
from uuid import uuid4


ALLOWED_LANGUAGES = ("hi", "en")
ALLOWED_PLATFORMS = (
    "youtube_long",
    "youtube_shorts",
    "facebook_reels",
    "instagram_reels",
)
ALLOWED_STATUSES = ("draft", "reviewed", "approved")


@dataclass
class ScriptDraft:
    topic_id: str
    title: str
    language: str = "hi"
    platform: str = "youtube_long"
    hook: str = ""
    sections: List[str] = field(default_factory=list)
    conclusion: str = ""
    status: str = "draft"
    notes: str = ""
    script_id: str = field(default_factory=lambda: str(uuid4()))

    def validate(self):
        if not self.topic_id.strip():
            raise ValueError("Topic ID cannot be empty.")

        if not self.title.strip():
            raise ValueError("Script title cannot be empty.")

        if self.language not in ALLOWED_LANGUAGES:
            raise ValueError("Language must be 'hi' or 'en'.")

        if self.platform not in ALLOWED_PLATFORMS:
            raise ValueError(
                "Platform must be youtube_long, youtube_shorts, "
                "facebook_reels, or instagram_reels."
            )

        if self.status not in ALLOWED_STATUSES:
            raise ValueError(
                "Status must be draft, reviewed, or approved."
            )

        if self.status == "approved":
            if not self.hook.strip():
                raise ValueError("An approved script needs a hook.")

            if not any(section.strip() for section in self.sections):
                raise ValueError(
                    "An approved script needs at least one section."
                )

        return True

    def full_text(self):
        parts = [self.hook, *self.sections, self.conclusion]
        return "\n\n".join(part for part in parts if part.strip())

    def word_count(self):
        return len(self.full_text().split())