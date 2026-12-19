# My Notes

- Maintainer: Maya Griffin (Serang).
- Python 3.10+; standard library only.
- Add, search, and delete local notes with stable integer IDs.
- UTF-8 JSON storage; atomic file replacement, one writer at a time.
- Invalid files raise errors rather than being silently replaced.
- Tests: `python -m unittest discover -v` from the repository root.
- Tests use temporary directories and no clock-dependent behavior.

```python
from src.core import Notes

notes = Notes("notes.json")
note = notes.add("Read about SQLite")
print(notes.search("sqlite"))
notes.delete(note.id)
```

- `search()` returns all notes in insertion order.
- Search uses case-insensitive substring matching.
- `delete(id)` returns whether a note was removed.
- Storage is plain text, not encrypted; avoid sensitive information.
