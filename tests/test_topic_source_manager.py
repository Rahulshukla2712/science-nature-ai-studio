import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.research import source_manager
from app.research import topic_manager
from app.research import topic_source_manager
from app.research.source import ResearchSource
from app.research.topic import ResearchTopic


class TestTopicSourceManager(unittest.TestCase):

    def setUp(self):
        # Temporary folder, so real output/research files are never touched
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        base = Path(self.temp_dir.name)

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
        ]

        for module, name, value in replacements:
            patcher = patch.object(module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

        # One topic and one source ready to use in every test
        self.topic = ResearchTopic(
            title="How do plants communicate?",
            category="Nature",
        )
        self.source = ResearchSource(
            title="Plant signalling study",
            url="https://example.com/plants",
            source_type="paper",
        )
        topic_manager.save_topic(self.topic)
        source_manager.save_source(self.source)

    def make_second_topic(self):
        topic = ResearchTopic(title="Second topic", category="Science")
        topic_manager.save_topic(topic)
        return topic

    def make_second_source(self):
        source = ResearchSource(
            title="Second source",
            url="https://example.com/second",
            source_type="article",
        )
        source_manager.save_source(source)
        return source

    def test_load_links_empty_when_no_file(self):
        self.assertEqual(topic_source_manager.load_links(), [])

    def test_link_source_to_topic(self):
        result = topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )

        links = topic_source_manager.load_links()

        self.assertTrue(result)
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0]["topic_id"], self.topic.topic_id)
        self.assertEqual(links[0]["source_id"], self.source.source_id)

    def test_link_unknown_topic_raises(self):
        with self.assertRaises(ValueError):
            topic_source_manager.link_source_to_topic(
                "missing-topic", self.source.source_id
            )

        self.assertEqual(topic_source_manager.load_links(), [])

    def test_link_unknown_source_raises(self):
        with self.assertRaises(ValueError):
            topic_source_manager.link_source_to_topic(
                self.topic.topic_id, "missing-source"
            )

        self.assertEqual(topic_source_manager.load_links(), [])

    def test_duplicate_link_rejected(self):
        topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )

        with self.assertRaises(ValueError):
            topic_source_manager.link_source_to_topic(
                self.topic.topic_id, self.source.source_id
            )

        self.assertEqual(len(topic_source_manager.load_links()), 1)

    def test_get_topic_sources_returns_linked_source(self):
        topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )

        sources = topic_source_manager.get_topic_sources(self.topic.topic_id)

        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source_id"], self.source.source_id)

    def test_get_topic_sources_empty_when_no_links(self):
        sources = topic_source_manager.get_topic_sources(self.topic.topic_id)

        self.assertEqual(sources, [])

    def test_get_topic_sources_unknown_topic_raises(self):
        with self.assertRaises(ValueError):
            topic_source_manager.get_topic_sources("missing-topic")

    def test_get_topic_sources_only_returns_that_topics_sources(self):
        second_topic = self.make_second_topic()
        second_source = self.make_second_source()

        topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )
        topic_source_manager.link_source_to_topic(
            second_topic.topic_id, second_source.source_id
        )

        sources = topic_source_manager.get_topic_sources(self.topic.topic_id)

        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source_id"], self.source.source_id)

    def test_same_source_can_link_to_two_topics(self):
        second_topic = self.make_second_topic()

        first = topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )
        second = topic_source_manager.link_source_to_topic(
            second_topic.topic_id, self.source.source_id
        )

        self.assertTrue(first)
        self.assertTrue(second)
        self.assertEqual(len(topic_source_manager.load_links()), 2)

    def test_unlink_source_from_topic(self):
        topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )

        result = topic_source_manager.unlink_source_from_topic(
            self.topic.topic_id, self.source.source_id
        )

        self.assertTrue(result)
        self.assertEqual(topic_source_manager.load_links(), [])

    def test_unlink_unknown_link_raises(self):
        with self.assertRaises(ValueError):
            topic_source_manager.unlink_source_from_topic(
                self.topic.topic_id, self.source.source_id
            )

    def test_unlink_only_removes_that_link(self):
        second_source = self.make_second_source()

        topic_source_manager.link_source_to_topic(
            self.topic.topic_id, self.source.source_id
        )
        topic_source_manager.link_source_to_topic(
            self.topic.topic_id, second_source.source_id
        )

        topic_source_manager.unlink_source_from_topic(
            self.topic.topic_id, self.source.source_id
        )

        sources = topic_source_manager.get_topic_sources(self.topic.topic_id)

        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source_id"], second_source.source_id)


if __name__ == "__main__":
    unittest.main()