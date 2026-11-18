import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.research import source_manager
from app.research import topic_manager
from app.research import topic_source_manager
from app.research.topic import ResearchTopic
from app.script import prompt_builder
from app.script import script_generator
from app.script import script_manager


TEMPLATE = (
    "Intro line\n\n"
    "Create a documentary about:\n"
    "[ENTER VIDEO TOPIC]\n"
)


class FakeModelClient:
    """A pretend AI model: records prompts and returns a fixed answer."""

    def __init__(self, response="Generated script text"):
        self.response = response
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.response


class TestScriptGenerator(unittest.TestCase):

    def setUp(self):
        # Temporary folder, so real output files are never touched
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        base = Path(self.temp_dir.name)

        template_file = base / "template.md"
        template_file.write_text(TEMPLATE, encoding="utf-8")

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
            (prompt_builder, "PROMPT_FILE", template_file),
            (script_manager, "SCRIPTS_DIR", base),
            (script_manager, "SCRIPTS_FILE", base / "scripts.json"),
        ]

        for module, name, value in replacements:
            patcher = patch.object(module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

        self.topic = ResearchTopic(
            title="How do plants communicate?",
            category="Nature",
        )
        topic_manager.save_topic(self.topic)

        self.client = FakeModelClient()

    def test_generate_saves_draft(self):
        draft = script_generator.generate_script(
            self.topic.topic_id, self.client
        )

        saved = script_manager.load_scripts()

        self.assertEqual(draft.status, "draft")
        self.assertEqual(draft.platform, "youtube_long")
        self.assertEqual(draft.language, "hi")
        self.assertEqual(draft.sections, ["Generated script text"])
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0]["script_id"], draft.script_id)

    def test_prompt_sent_to_model_has_topic_and_task(self):
        script_generator.generate_script(
            self.topic.topic_id,
            self.client,
            platform="youtube_shorts",
            language="en",
        )

        prompt = self.client.prompts[0]

        self.assertEqual(len(self.client.prompts), 1)
        self.assertIn("How do plants communicate?", prompt)
        self.assertNotIn("[ENTER VIDEO TOPIC]", prompt)
        self.assertIn(
            "Write ONLY the YouTube Shorts script in English", prompt
        )

    def test_response_is_stripped(self):
        self.client.response = "  Some script  \n"

        draft = script_generator.generate_script(
            self.topic.topic_id, self.client
        )

        self.assertEqual(draft.sections, ["Some script"])

    def test_empty_response_raises(self):
        self.client.response = ""

        with self.assertRaises(ValueError):
            script_generator.generate_script(
                self.topic.topic_id, self.client
            )

        self.assertEqual(script_manager.load_scripts(), [])

    def test_whitespace_response_raises(self):
        self.client.response = "   \n  "

        with self.assertRaises(ValueError):
            script_generator.generate_script(
                self.topic.topic_id, self.client
            )

        self.assertEqual(script_manager.load_scripts(), [])

    def test_unknown_topic_raises(self):
        with self.assertRaises(ValueError):
            script_generator.generate_script("missing-topic", self.client)

        self.assertEqual(self.client.prompts, [])

    def test_unsupported_platform_raises(self):
        with self.assertRaises(ValueError):
            script_generator.generate_script(
                self.topic.topic_id, self.client, platform="tiktok"
            )

        self.assertEqual(self.client.prompts, [])

    def test_unsupported_language_raises(self):
        with self.assertRaises(ValueError):
            script_generator.generate_script(
                self.topic.topic_id, self.client, language="fr"
            )

        self.assertEqual(self.client.prompts, [])

    def test_invalid_variant_raises(self):
        with self.assertRaises(ValueError):
            script_generator.generate_script(
                self.topic.topic_id, self.client, variant=0
            )

        self.assertEqual(self.client.prompts, [])

    def test_variants_allow_three_shorts(self):
        for variant in (1, 2, 3):
            script_generator.generate_script(
                self.topic.topic_id,
                self.client,
                platform="youtube_shorts",
                variant=variant,
            )

        self.assertEqual(len(script_manager.load_scripts()), 3)

    def test_same_variant_twice_raises_without_calling_model(self):
        script_generator.generate_script(self.topic.topic_id, self.client)

        with self.assertRaises(ValueError):
            script_generator.generate_script(
                self.topic.topic_id, self.client
            )

        # The model was called only once, so no money is wasted
        self.assertEqual(len(self.client.prompts), 1)

    def test_title_includes_platform_and_variant(self):
        draft = script_generator.generate_script(
            self.topic.topic_id,
            self.client,
            platform="youtube_shorts",
            variant=2,
        )

        self.assertEqual(
            draft.title, "How do plants communicate? - YouTube Shorts #2"
        )


if __name__ == "__main__":
    unittest.main()