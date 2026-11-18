
from dataclasses import dataclass, field
from typing import Optional
from uuid import uuid4


@dataclass
class ResearchSource:
    title: str
    url: str
    source_type: str
    organization: str = ""
    author: str = ""
    publication_date: Optional[str] = None
    verification_status: str = "pending"
    notes: str = ""
    source_id: str = field(default_factory=lambda: str(uuid4()))

    def validate(self):
        if not self.title.strip():
            raise ValueError("Source title cannot be empty.")

        if not self.url.strip():
            raise ValueError("Source URL cannot be empty.")

        if not self.source_type.strip():
            raise ValueError("Source type cannot be empty.")

        allowed_statuses = ("pending", "verified", "rejected")

        if self.verification_status not in allowed_statuses:
            raise ValueError(
                "Verification status must be pending, verified, or rejected."
            )

        return True
