import unittest

from app.research.source import ResearchSource


class TestResearchSource(unittest.TestCase):

    def make_source(self, **overrides):
        data = {
            "title": "How plants communicate",
            "url": "https://example.com/plants",
            "source_type": "article",
        }
        data.update(overrides)
        return ResearchSource(**data)

    def test_valid_source(self):
        source = self.make_source()

        self.assertTrue(source.validate())

    def test_default_verification_status(self):
        source = self.make_source()

        self.assertEqual(source.verification_status, "pending")

    def test_empty_title(self):
        source = self.make_source(title="")

        with self.assertRaises(ValueError):
            source.validate()

    def test_whitespace_title(self):
        source = self.make_source(title="   ")

        with self.assertRaises(ValueError):
            source.validate()

    def test_empty_url(self):
        source = self.make_source(url="")

        with self.assertRaises(ValueError):
            source.validate()

    def test_empty_source_type(self):
        source = self.make_source(source_type="")

        with self.assertRaises(ValueError):
            source.validate()

    def test_invalid_verification_status(self):
        source = self.make_source(verification_status="approved")

        with self.assertRaises(ValueError):
            source.validate()

    def test_valid_verification_statuses(self):
        for status in ("pending", "verified", "rejected"):
            with self.subTest(status=status):
                source = self.make_source(verification_status=status)
                self.assertTrue(source.validate())

    def test_unique_source_ids(self):
        source1 = self.make_source(title="Source One")
        source2 = self.make_source(title="Source Two")

        self.assertNotEqual(source1.source_id, source2.source_id)


if __name__ == "__main__":
    unittest.main()