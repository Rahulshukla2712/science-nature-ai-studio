import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.research import topic_manager
from app.research.topic import ResearchTopic
from app.script import script_manager
from app.script.script_draft import ScriptDraft


class TestScriptManager(unittest.TestCase):

    def setUp(self):
        # Temporary folder, so real output files are never touched
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        base = Path(self.temp_dir.name)

        replacements = [
            (topic_manager, "TOPICS_DIR", base),
            (topic_manager, "TOPICS_FILE", base / "topics.json"),
            (script_manager, "SCRIPTS_DIR", base),
            (script_manager, "SCRIPTS_FILE", base / "scripts.json"),
        ]

        for module, name, value in replacements:
            patcher = patch.object(module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

        # One saved topic, ready to use in every test
        self.topic = ResearchTopic(
            title="How do plants communicate?",
            category="Nature",
        )
        topic_manager.save_topic(self.topic)

    def make_script(self, **overrides):
        data = {
            "topic_id": self.topic.topic_id,
            "title": "Plant communication intro",
        }
        data.update(overrides)
        return ScriptDraft(**data)

    def test_load_scripts_empty_when_no_file(self):
        self.assertEqual(script_manager.load_scripts(), [])

    def test_save_and_load_script(self):
        script = self.make_script(hook="Plants can talk")

        script_manager.save_script(script)
        scripts = script_manager.load_scripts()

        self.assertEqual(len(scripts), 1)
        self.assertEqual(scripts[0]["title"], "Plant communication intro")
        self.assertEqual(scripts[0]["script_id"], script.script_id)
        self.assertEqual(scripts[0]["hook"], "Plants can talk")

    def test_save_invalid_script_raises(self):
        script = self.make_script(title="")

        with self.assertRaises(ValueError):
            script_manager.save_script(script)

        self.assertEqual(script_manager.load_scripts(), [])

    def test_save_unknown_topic_raises(self):
        script = self.make_script(topic_id="missing-topic")

        with self.assertRaises(ValueError):
            script_manager.save_script(script)

        self.assertEqual(script_manager.load_scripts(), [])

    def test_duplicate_script_rejected(self):
        script_manager.save_script(self.make_script())

        duplicate = self.make_script(title="PLANT COMMUNICATION INTRO")

        with self.assertRaises(ValueError):
            script_manager.save_script(duplicate)

    def test_same_topic_different_titles_allowed(self):
        for number in (1, 2, 3):
            script_manager.save_script(
                self.make_script(
                    title=f"Short {number}", platform="youtube_shorts"
                )
            )

        self.assertEqual(len(script_manager.load_scripts()), 3)

    def test_same_title_different_platform_allowed(self):
        script_manager.save_script(self.make_script())
        script_manager.save_script(
            self.make_script(platform="facebook_reels")
        )

        self.assertEqual(len(script_manager.load_scripts()), 2)

    def test_get_scripts_for_topic_returns_only_that_topics_scripts(self):
        second_topic = ResearchTopic(title="Second topic", category="Science")
        topic_manager.save_topic(second_topic)

        first = self.make_script(title="First script")
        second = self.make_script(
            topic_id=second_topic.topic_id, title="Second script"
        )
        script_manager.save_script(first)
        script_manager.save_script(second)

        scripts = script_manager.get_scripts_for_topic(self.topic.topic_id)

        self.assertEqual(len(scripts), 1)
        self.assertEqual(scripts[0]["script_id"], first.script_id)

    def test_get_scripts_for_unknown_topic_raises(self):
        with self.assertRaises(ValueError):
            script_manager.get_scripts_for_topic("missing-topic")

    def test_update_script(self):
        script = self.make_script()
        script_manager.save_script(script)

        result = script_manager.update_script(
            script.script_id,
            {"hook": "New hook", "status": "reviewed"},
        )

        scripts = script_manager.load_scripts()

        self.assertTrue(result)
        self.assertEqual(scripts[0]["hook"], "New hook")
        self.assertEqual(scripts[0]["status"], "reviewed")

    def test_update_with_no_updates_raises(self):
        script = self.make_script()
        script_manager.save_script(script)

        with self.assertRaises(ValueError):
            script_manager.update_script(script.script_id, {})

    def test_update_with_invalid_field_raises(self):
        script = self.make_script()
        script_manager.save_script(script)

        with self.assertRaises(ValueError):
            script_manager.update_script(
                script.script_id, {"topic_id": "another-topic"}
            )

    def test_update_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            script_manager.update_script("missing-id", {"hook": "x"})

    def test_update_to_approved_without_hook_raises(self):
        script = self.make_script()
        script_manager.save_script(script)

        with self.assertRaises(ValueError):
            script_manager.update_script(
                script.script_id, {"status": "approved"}
            )

        # The saved script must stay unchanged
        self.assertEqual(script_manager.load_scripts()[0]["status"], "draft")

    def test_update_to_duplicate_rejected(self):
        first = self.make_script(title="Script A")
        second = self.make_script(title="Script B")
        script_manager.save_script(first)
        script_manager.save_script(second)

        with self.assertRaises(ValueError):
            script_manager.update_script(
                second.script_id, {"title": "Script A"}
            )

    def test_delete_script(self):
        script = self.make_script()
        script_manager.save_script(script)

        result = script_manager.delete_script(script.script_id)

        self.assertTrue(result)
        self.assertEqual(script_manager.load_scripts(), [])

    def test_delete_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            script_manager.delete_script("missing-id")

    def test_hindi_hook_saved_correctly(self):
        # Hindi word for "plants", written as escape codes
        hindi_hook = "\u092a\u094c\u0927\u0947"
        script_manager.save_script(self.make_script(hook=hindi_hook))

        raw_text = script_manager.SCRIPTS_FILE.read_text(encoding="utf-8")

        self.assertIn(hindi_hook, raw_text)


if __name__ == "__main__":
    unittest.main()