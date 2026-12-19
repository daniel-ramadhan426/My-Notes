"""Small, file-backed notebook using only the standard library."""

import json
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Note:
    id: int
    text: str


class Notes:
    """Store notes in JSON. Intended for one writer at a time."""

    def __init__(self, path):
        self.path = Path(path)

    def _load(self):
        try:
            raw = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {"next_id": 1, "notes": []}
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("Invalid notebook format")
        next_id = data.get("next_id")
        rows = data.get("notes")
        if type(next_id) is not int or next_id < 1 or not isinstance(rows, list):
            raise ValueError("Invalid notebook format")
        seen = set()
        for row in rows:
            if (
                not isinstance(row, dict)
                or set(row) != {"id", "text"}
                or type(row["id"]) is not int
                or not 0 < row["id"] < next_id
                or row["id"] in seen
                or not isinstance(row["text"], str)
                or not row["text"].strip()
            ):
                raise ValueError("Invalid note record")
            seen.add(row["id"])
        return data

    def _save(self, data):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent,
                prefix=".notes-", suffix=".tmp", delete=False
            ) as handle:
                temporary = Path(handle.name)
                json.dump(data, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
            temporary.replace(self.path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def add(self, text: str) -> Note:
        text = text.strip()
        if not text:
            raise ValueError("Note text cannot be empty")
        data = self._load()
        note = Note(data["next_id"], text)
        data["next_id"] += 1
        data["notes"].append(asdict(note))
        self._save(data)
        return note

    def search(self, query: str = "") -> list[Note]:
        """Return matching notes in insertion order; empty query returns all."""
        query = query.casefold()
        return [
            Note(**row) for row in self._load()["notes"]
            if query in row["text"].casefold()
        ]

    def delete(self, note_id: int) -> bool:
        data = self._load()
        remaining = [row for row in data["notes"] if row["id"] != note_id]
        if len(remaining) == len(data["notes"]):
            return False
        data["notes"] = remaining
        self._save(data)
        return True
