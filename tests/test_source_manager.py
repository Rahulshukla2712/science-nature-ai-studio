import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.research import source_manager
from app.research.source import ResearchSource


class TestSourceManager(unittest.TestCase):

    def setUp(self):
        # Temporary folder, so real output/research files are never touched
        self.temp_dir = tempfile.TemporaryDirectory()
        base = Path(self.temp_dir.name)

        self.dir_patch = patch.object(source_manager, "SOURCES_DIR", base)
        self.file_patch = patch.object(
            source_manager, "SOURCES_FILE", base / "sources.json"
        )
        self.dir_patch.start()
        self.file_patch.start()

    def tearDown(self):
        self.dir_patch.stop()
        self.file_patch.stop()
        self.temp_dir.cleanup()

    def make_source(self, **overrides):
        data = {
            "title": "How plants communicate",
            "url": "https://example.com/plants",
            "source_type": "article",
        }
        data.update(overrides)
        return ResearchSource(**data)

    def test_load_sources_empty_when_no_file(self):
        self.assertEqual(source_manager.load_sources(), [])

    def test_save_and_load_source(self):
        source = self.make_source()

        source_manager.save_source(source)
        sources = source_manager.load_sources()

        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["title"], "How plants communicate")
        self.assertEqual(sources[0]["source_id"], source.source_id)

    def test_save_invalid_source_raises(self):
        source = self.make_source(title="")

        with self.assertRaises(ValueError):
            source_manager.save_source(source)

        self.assertEqual(source_manager.load_sources(), [])

    def test_duplicate_source_rejected(self):
        source_manager.save_source(self.make_source())

        duplicate = self.make_source(
            title="HOW PLANTS COMMUNICATE",
            url="HTTPS://EXAMPLE.COM/PLANTS",
        )

        with self.assertRaises(ValueError):
            source_manager.save_source(duplicate)

    def test_same_title_different_url_allowed(self):
        source_manager.save_source(self.make_source())
        source_manager.save_source(
            self.make_source(url="https://example.com/other")
        )

        self.assertEqual(len(source_manager.load_sources()), 2)

    def test_update_source(self):
        source = self.make_source()
        source_manager.save_source(source)

        result = source_manager.update_source(
            source.source_id, {"notes": "Checked", "verification_status": "verified"}
        )

        sources = source_manager.load_sources()

        self.assertTrue(result)
        self.assertEqual(sources[0]["notes"], "Checked")
        self.assertEqual(sources[0]["verification_status"], "verified")

    def test_update_with_no_updates_raises(self):
        source = self.make_source()
        source_manager.save_source(source)

        with self.assertRaises(ValueError):
            source_manager.update_source(source.source_id, {})

    def test_update_with_invalid_field_raises(self):
        source = self.make_source()
        source_manager.save_source(source)

        with self.assertRaises(ValueError):
            source_manager.update_source(source.source_id, {"color": "red"})

    def test_update_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            source_manager.update_source("missing-id", {"notes": "x"})

    def test_update_to_duplicate_rejected(self):
        first = self.make_source(title="Source A", url="https://example.com/a")
        second = self.make_source(title="Source B", url="https://example.com/b")
        source_manager.save_source(first)
        source_manager.save_source(second)

        with self.assertRaises(ValueError):
            source_manager.update_source(
                second.source_id,
                {"title": "Source A", "url": "https://example.com/a"},
            )

    def test_delete_source(self):
        source = self.make_source()
        source_manager.save_source(source)

        result = source_manager.delete_source(source.source_id)

        self.assertTrue(result)
        self.assertEqual(source_manager.load_sources(), [])

    def test_delete_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            source_manager.delete_source("missing-id")

    def test_load_sources_adds_missing_ids(self):
        old_data = [
            {
                "title": "Old source",
                "url": "https://example.com/old",
                "source_type": "article",
            }
        ]
        source_manager.SOURCES_FILE.write_text(
            json.dumps(old_data), encoding="utf-8"
        )

        first_load = source_manager.load_sources()
        second_load = source_manager.load_sources()

        self.assertTrue(first_load[0]["source_id"])
        self.assertEqual(
            first_load[0]["source_id"], second_load[0]["source_id"]
        )

    def test_hindi_title_saved_correctly(self):
        # Hindi word for "plants", written as escape codes
        hindi_title = "\u092a\u094c\u0927\u0947"
        source_manager.save_source(self.make_source(title=hindi_title))

        raw_text = source_manager.SOURCES_FILE.read_text(encoding="utf-8")

        self.assertIn(hindi_title, raw_text)


if __name__ == "__main__":
    unittest.main()