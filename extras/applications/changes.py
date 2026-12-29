"""Reversible per-file overlays. The journal stores only our inserted text."""
from contextlib import suppress
import json
import os
from pathlib import Path
import shutil
import tempfile


def read(path):
    if path.is_symlink():
        raise ValueError(f"Preserving symlink: {path}")
    return path.read_bytes().decode() if path.exists() else None


def write(path, text):
    if text is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        temp = Path(folder) / path.name
        temp.write_bytes(text.encode())
        if path.is_file():
            shutil.copymode(path, temp)
        else:
            temp.chmod(0o600)
        temp.replace(path)


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


class Changes:
    def __init__(self, journal):
        self.journal = journal
        self.saved = json.loads(read(journal) or "{}")
        self.next = {}
        self.files = {}

    def plan(self, path, before, after):
        if before != after:
            self.files[path] = before, after

    def block(self, path, contents, *, prepend=False):
        original = read(path)
        text = original or ""
        prev = self.saved.get(str(path), {})
        if prev.get("block") and text.count(prev["block"]) == 1:
            text = text.replace(prev["block"], "", 1)
        if "/* aurelorn-applications " in text:
            raise ValueError(f"Preserving edited Aurelorn block: {path}")
        created = prev.get("created", original is None)
        if contents is None:
            self.plan(path, original, None if created and not text else text)
            return
        block = f"/* aurelorn-applications begin */\n{contents.rstrip()}\n/* aurelorn-applications end */\n"
        if prepend:
            # Leave a possible CSS @charset directive before the import.
            start = len(text) - len(text.lstrip("\ufeff"))
            if text.startswith("@charset ", start) and ";" in text:
                start = text.index(";", start) + 1
            result = text[:start] + block + text[start:]
        else:
            if text and not text.endswith("\n"):
                block = "\n" + block
            result = text + block
        self.next[str(path)] = dict(block=block, created=created)
        self.plan(path, original, result)

    def asset(self, path, contents):
        original = read(path)
        prev = self.saved.get(str(path), {})
        if original is not None and original != prev.get("asset"):
            raise ValueError(f"Preserving unmanaged file: {path}")
        if contents is not None:
            self.next[str(path)] = {"asset": contents}
            if prev.get("created_parent") or not path.parent.exists():
                self.next[str(path)]["created_parent"] = True
        self.plan(path, original, contents)

    def remaining(self):
        for name, entry in self.saved.items():
            if name not in self.next:
                yield Path(name), entry

    def commit(self, backup=None, refresh=None):
        self.plan(self.journal, read(self.journal), dump(self.next) if self.next else None)
        applied = []
        try:
            for path, (before, after) in self.files.items():
                if read(path) != before:
                    raise RuntimeError(f"File changed during activation: {path}")
                if backup and before is not None:
                    dest = backup / "files" / path.relative_to(path.anchor)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, dest)
                write(path, after)
                applied.append(path)
            if refresh:
                refresh()
        except BaseException:
            for path in reversed(applied):
                before, after = self.files[path]
                if read(path) == after:
                    write(path, before)
            if refresh:
                refresh()
            raise
        # Zen chrome/ and Obsidian snippets/ may have first appeared with the
        # overlay. Leave existing directories and new user files in place.
        for path, record in self.remaining():
            if record.get("created_parent"):
                with suppress(OSError):  # rmdir refuses symlinks and nonempty directories.
                    path.parent.rmdir()
