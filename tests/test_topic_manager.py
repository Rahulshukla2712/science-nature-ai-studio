import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.research import topic_manager
from app.research.topic import ResearchTopic


class TestTopicManager(unittest.TestCase):

    def setUp(self):
        # Temporary folder, so real output/research files are never touched
        self.temp_dir = tempfile.TemporaryDirectory()
        base = Path(self.temp_dir.name)

        self.dir_patch = patch.object(topic_manager, "TOPICS_DIR", base)
        self.file_patch = patch.object(
            topic_manager, "TOPICS_FILE", base / "topics.json"
        )
        self.dir_patch.start()
        self.file_patch.start()

    def tearDown(self):
        self.dir_patch.stop()
        self.file_patch.stop()
        self.temp_dir.cleanup()

    def make_topic(self, **overrides):
        data = {
            "title": "How do plants communicate?",
            "category": "Nature",
        }
        data.update(overrides)
        return ResearchTopic(**data)

    def test_load_topics_empty_when_no_file(self):
        self.assertEqual(topic_manager.load_topics(), [])

    def test_save_and_load_topic(self):
        topic = self.make_topic(research_questions=["Why do roots signal?"])

        topic_manager.save_topic(topic)
        topics = topic_manager.load_topics()

        self.assertEqual(len(topics), 1)
        self.assertEqual(topics[0]["title"], "How do plants communicate?")
        self.assertEqual(topics[0]["topic_id"], topic.topic_id)
        self.assertEqual(
            topics[0]["research_questions"], ["Why do roots signal?"]
        )

    def test_save_invalid_topic_raises(self):
        topic = self.make_topic(title="")

        with self.assertRaises(ValueError):
            topic_manager.save_topic(topic)

        self.assertEqual(topic_manager.load_topics(), [])

    def test_duplicate_topic_rejected(self):
        topic_manager.save_topic(self.make_topic())

        duplicate = self.make_topic(
            title="HOW DO PLANTS COMMUNICATE?",
            category="NATURE",
        )

        with self.assertRaises(ValueError):
            topic_manager.save_topic(duplicate)

    def test_same_title_different_language_allowed(self):
        topic_manager.save_topic(self.make_topic(language="hi"))
        topic_manager.save_topic(self.make_topic(language="en"))

        self.assertEqual(len(topic_manager.load_topics()), 2)

    def test_update_topic(self):
        topic = self.make_topic()
        topic_manager.save_topic(topic)

        result = topic_manager.update_topic(
            topic.topic_id,
            {"notes": "Draft", "research_questions": ["How?"]},
        )

        topics = topic_manager.load_topics()

        self.assertTrue(result)
        self.assertEqual(topics[0]["notes"], "Draft")
        self.assertEqual(topics[0]["research_questions"], ["How?"])

    def test_update_with_no_updates_raises(self):
        topic = self.make_topic()
        topic_manager.save_topic(topic)

        with self.assertRaises(ValueError):
            topic_manager.update_topic(topic.topic_id, {})

    def test_update_with_invalid_field_raises(self):
        topic = self.make_topic()
        topic_manager.save_topic(topic)

        with self.assertRaises(ValueError):
            topic_manager.update_topic(topic.topic_id, {"color": "red"})

    def test_update_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            topic_manager.update_topic("missing-id", {"notes": "x"})

    def test_update_to_duplicate_rejected(self):
        first = self.make_topic(title="Topic A")
        second = self.make_topic(title="Topic B")
        topic_manager.save_topic(first)
        topic_manager.save_topic(second)

        with self.assertRaises(ValueError):
            topic_manager.update_topic(
                second.topic_id, {"title": "Topic A"}
            )

    def test_update_with_invalid_language_raises(self):
        topic = self.make_topic()
        topic_manager.save_topic(topic)

        with self.assertRaises(ValueError):
            topic_manager.update_topic(topic.topic_id, {"language": "fr"})

        # The saved topic must stay unchanged
        self.assertEqual(topic_manager.load_topics()[0]["language"], "hi")

    def test_delete_topic(self):
        topic = self.make_topic()
        topic_manager.save_topic(topic)

        result = topic_manager.delete_topic(topic.topic_id)

        self.assertTrue(result)
        self.assertEqual(topic_manager.load_topics(), [])

    def test_delete_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            topic_manager.delete_topic("missing-id")

    def test_load_topics_adds_missing_ids(self):
        old_data = [
            {
                "title": "Old topic",
                "category": "Nature",
                "language": "hi",
            }
        ]
        topic_manager.TOPICS_FILE.write_text(
            json.dumps(old_data), encoding="utf-8"
        )

        first_load = topic_manager.load_topics()
        second_load = topic_manager.load_topics()

        self.assertTrue(first_load[0]["topic_id"])
        self.assertEqual(
            first_load[0]["topic_id"], second_load[0]["topic_id"]
        )

    def test_hindi_title_saved_correctly(self):
        # Hindi word for "plants", written as escape codes
        hindi_title = "\u092a\u094c\u0927\u0947"
        topic_manager.save_topic(self.make_topic(title=hindi_title))

        raw_text = topic_manager.TOPICS_FILE.read_text(encoding="utf-8")

        self.assertIn(hindi_title, raw_text)


if __name__ == "__main__":
    unittest.main()