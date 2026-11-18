from dataclasses import dataclass, field
from typing import List
from uuid import uuid4


@dataclass
class ResearchTopic:
    title: str
    category: str
    language: str = "hi"
    target_audience: str = "general"
    research_questions: List[str] = field(default_factory=list)
    source_urls: List[str] = field(default_factory=list)
    notes: str = ""
    topic_id: str = field(default_factory=lambda: str(uuid4()))

    def validate(self):
        if not self.title.strip():
            raise ValueError("Topic title cannot be empty.")

        if self.language not in ("hi", "en"):
            raise ValueError("Language must be 'hi' or 'en'.")

        if not self.category.strip():
            raise ValueError("Topic category cannot be empty.")

        return True