import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.research import source_manager
from app.research import topic_manager
from app.research import topic_source_manager
from app.research.source import ResearchSource
from app.research.topic import ResearchTopic
from app.script import prompt_builder


TEMPLATE = (
    "Intro line\n\n"
    "Create a documentary about:\n"
    "[ENTER VIDEO TOPIC]\n\n"
    "Duration: 8\u201315 minutes\n"
)


class TestPromptBuilder(unittest.TestCase):

    def setUp(self):
        # Keep the path of the real template, before it is replaced below
        self.real_prompt_file = prompt_builder.PROMPT_FILE

        # Temporary folder, so real output files are never touched
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        base = Path(self.temp_dir.name)

        self.template_file = base / "template.md"
        self.template_file.write_text(TEMPLATE, encoding="utf-8")

        replacements = [
            (topic_manager, "TOPICS_DIR", base),
            (topic_manager, "TOPICS_FILE", base / "topics.json"),
            (source_manager, "SOURCES_DIR", base),
            (source_manager, "SOURCES_FILE", base / "sources.json"),
            (topic_source_manager, "LINKS_DIR", base),
            (
                topic_source_manager,
                "LINKS_FILE",
                base / "topic_source_links.json",
            ),
            (prompt_builder, "PROMPT_FILE", self.template_file),
        ]

        for module, name, value in replacements:
            patcher = patch.object(module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

        # One topic with one linked source, ready for every test
        self.topic = ResearchTopic(
            title="How do plants communicate?",
            category="Nature",
            target_audience="students",
            research_questions=["Why do roots signal?"],
            notes="Prefer peer-reviewed papers",
        )
        self.source = ResearchSource(
            title="Plant signalling study",
            url="https://example.com/plants",
            source_type="paper",
        )
        topic_manager.save_topic(self.topic)
        source_manager.save_source(self.source)
        topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )

    def make_second_topic(self, **overrides):
        data = {"title": "Second topic", "category": "Science"}
        data.update(overrides)
        topic = ResearchTopic(**data)
        topic_manager.save_topic(topic)
        return topic

    def test_placeholder_is_replaced(self):
        prompt = prompt_builder.build_script_prompt(self.topic.topic_id)

        self.assertNotIn("[ENTER VIDEO TOPIC]", prompt)
        self.assertIn("How do plants communicate?", prompt)

    def test_rest_of_template_is_kept(self):
        prompt = prompt_builder.build_script_prompt(self.topic.topic_id)

        self.assertIn("Intro line", prompt)
        self.assertIn("Duration: 8\u201315 minutes", prompt)

    def test_topic_details_are_included(self):
        prompt = prompt_builder.build_script_prompt(self.topic.topic_id)

        self.assertIn("Category: Nature", prompt)
        self.assertIn("Preferred main language: Hindi", prompt)
        self.assertIn("Target audience: students", prompt)
        self.assertIn("- Why do roots signal?", prompt)
        self.assertIn("Notes: Prefer peer-reviewed papers", prompt)

    def test_linked_source_is_included(self):
        prompt = prompt_builder.build_script_prompt(self.topic.topic_id)

        self.assertIn("Plant signalling study", prompt)
        self.assertIn("https://example.com/plants", prompt)
        self.assertIn("paper, pending", prompt)

    def test_rejected_source_is_excluded(self):
        source_manager.update_source(
            self.source.source_id, {"verification_status": "rejected"}
        )

        prompt = prompt_builder.build_script_prompt(self.topic.topic_id)

        self.assertNotIn("Plant signalling study", prompt)
        self.assertIn("No sources linked yet", prompt)

    def test_topic_without_sources_gets_warning(self):
        second_topic = self.make_second_topic()

        prompt = prompt_builder.build_script_prompt(second_topic.topic_id)

        self.assertIn("No sources linked yet", prompt)
        self.assertNotIn("Plant signalling study", prompt)

    def test_topic_without_research_questions(self):
        second_topic = self.make_second_topic()

        prompt = prompt_builder.build_script_prompt(second_topic.topic_id)

        self.assertIn("- None provided.", prompt)

    def test_unknown_topic_raises(self):
        with self.assertRaises(ValueError):
            prompt_builder.build_script_prompt("missing-topic")

    def test_template_without_placeholder_raises(self):
        self.template_file.write_text("No placeholder here", encoding="utf-8")

        with self.assertRaises(ValueError):
            prompt_builder.build_script_prompt(self.topic.topic_id)

    def test_real_template_has_placeholder(self):
        text = self.real_prompt_file.read_text(encoding="utf-8")

        self.assertIn(prompt_builder.PLACEHOLDER, text)

    def test_hindi_title_is_included(self):
        # Hindi word for "plants", written as escape codes
        hindi_title = "\u092a\u094c\u0927\u0947"
        second_topic = self.make_second_topic(title=hindi_title)

        prompt = prompt_builder.build_script_prompt(second_topic.topic_id)

        self.assertIn(hindi_title, prompt)


if __name__ == "__main__":
    unittest.main()