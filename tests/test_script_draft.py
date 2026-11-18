import unittest

from app.script.script_draft import ScriptDraft


class TestScriptDraft(unittest.TestCase):

    def make_draft(self, **overrides):
        data = {
            "topic_id": "topic-1",
            "title": "Plant communication",
        }
        data.update(overrides)
        return ScriptDraft(**data)

    def test_valid_draft(self):
        draft = self.make_draft()

        self.assertTrue(draft.validate())

    def test_defaults(self):
        draft = self.make_draft()

        self.assertEqual(draft.language, "hi")
        self.assertEqual(draft.platform, "youtube_long")
        self.assertEqual(draft.status, "draft")

    def test_empty_topic_id(self):
        draft = self.make_draft(topic_id="")

        with self.assertRaises(ValueError):
            draft.validate()

    def test_empty_title(self):
        draft = self.make_draft(title="  ")

        with self.assertRaises(ValueError):
            draft.validate()

    def test_invalid_language(self):
        draft = self.make_draft(language="fr")

        with self.assertRaises(ValueError):
            draft.validate()

    def test_invalid_platform(self):
        draft = self.make_draft(platform="tiktok")

        with self.assertRaises(ValueError):
            draft.validate()

    def test_valid_platforms(self):
        platforms = (
            "youtube_long",
            "youtube_shorts",
            "facebook_reels",
            "instagram_reels",
        )

        for platform in platforms:
            with self.subTest(platform=platform):
                draft = self.make_draft(platform=platform)
                self.assertTrue(draft.validate())

    def test_invalid_status(self):
        draft = self.make_draft(status="published")

        with self.assertRaises(ValueError):
            draft.validate()

    def test_approved_needs_hook(self):
        draft = self.make_draft(
            status="approved", hook="", sections=["Part one"]
        )

        with self.assertRaises(ValueError):
            draft.validate()

    def test_approved_needs_section(self):
        draft = self.make_draft(
            status="approved", hook="Hook", sections=["   "]
        )

        with self.assertRaises(ValueError):
            draft.validate()

    def test_approved_with_hook_and_section_is_valid(self):
        draft = self.make_draft(
            status="approved", hook="Hook", sections=["Part one"]
        )

        self.assertTrue(draft.validate())

    def test_full_text_joins_parts_in_order(self):
        draft = self.make_draft(
            hook="Hook",
            sections=["Part one", "Part two"],
            conclusion="End",
        )

        self.assertEqual(
            draft.full_text(), "Hook\n\nPart one\n\nPart two\n\nEnd"
        )

    def test_full_text_skips_empty_parts(self):
        draft = self.make_draft(hook="Hook")

        self.assertEqual(draft.full_text(), "Hook")

    def test_word_count(self):
        draft = self.make_draft(
            hook="One two",
            sections=["three four five"],
            conclusion="six",
        )

        self.assertEqual(draft.word_count(), 6)

    def test_unique_script_ids(self):
        draft1 = self.make_draft(title="Script One")
        draft2 = self.make_draft(title="Script Two")

        self.assertNotEqual(draft1.script_id, draft2.script_id)


if __name__ == "__main__":
    unittest.main()