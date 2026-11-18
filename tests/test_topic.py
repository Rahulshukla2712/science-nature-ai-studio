
import unittest

from app.research.topic import ResearchTopic


class TestResearchTopic(unittest.TestCase):

    def test_valid_topic(self):
        topic = ResearchTopic(
            title="How do plants communicate?",
            category="Nature"
        )

        self.assertTrue(topic.validate())

    def test_default_language(self):
        topic = ResearchTopic(
            title="How do plants communicate?",
            category="Nature"
        )

        self.assertEqual(topic.language, "hi")

    def test_invalid_language(self):
        topic = ResearchTopic(
            title="How do plants communicate?",
            category="Nature",
            language="fr"
        )

        with self.assertRaises(ValueError):
            topic.validate()

    def test_empty_title(self):
        topic = ResearchTopic(
            title="",
            category="Nature"
        )

        with self.assertRaises(ValueError):
            topic.validate()

    def test_empty_category(self):
        topic = ResearchTopic(
            title="How do plants communicate?",
            category=""
        )

        with self.assertRaises(ValueError):
            topic.validate()

    def test_unique_topic_ids(self):
        topic1 = ResearchTopic(
            title="Topic One",
            category="Nature"
        )

        topic2 = ResearchTopic(
            title="Topic Two",
            category="Science"
        )

        self.assertNotEqual(topic1.topic_id, topic2.topic_id)


if __name__ == "__main__":
    unittest.main()
