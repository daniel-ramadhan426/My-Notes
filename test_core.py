import json
import tempfile
import unittest
from pathlib import Path

from src.core import Note, Notes


class NotesTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "nested" / "notes.json"
        self.notes = Notes(self.path)

    def test_missing_notebook_is_empty_without_creating_file(self):
        self.assertEqual(self.notes.search(), [])
        self.assertFalse(self.notes.delete(1))
        self.assertFalse(self.path.exists())

    def test_add_trims_text_and_survives_reload(self):
        note = self.notes.add("  Café ideas\n ")
        self.assertEqual(note, Note(1, "Café ideas"))
        self.assertEqual(Notes(self.path).search(), [note])

    def test_search_is_case_insensitive_and_ordered(self):
        first = self.notes.add("Straße walk")
        self.notes.add("Buy bread")
        third = self.notes.add("STRASSE photos")
        self.assertEqual(self.notes.search("strasse"), [first, third])
        self.assertEqual(self.notes.search("missing"), [])

    def test_blank_note_does_not_change_storage(self):
        original = self.notes.add("Keep this")
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            self.notes.add(" \n\t")
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.notes.search(), [original])

    def test_delete_persists_and_ids_are_not_reused(self):
        first = self.notes.add("First")
        self.assertTrue(self.notes.delete(first.id))
        self.assertFalse(self.notes.delete(first.id))
        self.assertEqual(Notes(self.path).search(), [])
        second = Notes(self.path).add("Second")
        self.assertEqual(second.id, 2)

    def test_corrupt_json_is_not_overwritten(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            self.notes.add("New note")
        self.assertEqual(self.path.read_text(encoding="utf-8"), "{broken")

    def test_invalid_records_are_rejected(self):
        self.path.parent.mkdir(parents=True)
        invalid_documents = [
            [],
            {"next_id": True, "notes": []},
            {"next_id": 2, "notes": [{"id": 1, "text": " "}]},
            {"next_id": 1, "notes": [{"id": 1, "text": "Bad ID"}]},
            {"next_id": 2, "notes": [
                {"id": 1, "text": "One"}, {"id": 1, "text": "Duplicate"}
            ]},
        ]
        for document in invalid_documents:
            with self.subTest(document=document):
                self.path.write_text(json.dumps(document), encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.notes.search()


if __name__ == "__main__":
    unittest.main()
