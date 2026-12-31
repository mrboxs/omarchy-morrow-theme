"""Give each lock build its own QML URLs, even across uninstall and reinstall."""
import hashlib
import json
import os
import sys
from pathlib import Path


def fingerprint(folder):
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        digest.update(os.fsencode(path.relative_to(folder)) + b"\0")
        if path.is_symlink():
            digest.update(b"link:" + os.fsencode(path.readlink()))
        elif path.is_file():
            with path.open("rb") as stream:
                digest.update(hashlib.file_digest(stream, "sha256").digest())
    return digest.hexdigest()


def runtime_name(digest):
    return "qml-" + digest


def package(folder):
    # Qt caches both directory listings and compiled types for the lifetime
    # of an engine. Move the service, view and their imports together.
    runtime = folder / runtime_name(fingerprint(folder))
    manifest = folder / "manifest.json"
    data = json.loads(manifest.read_bytes())
    runtime.mkdir()
    for path in list(folder.iterdir()):
        if path not in (manifest, runtime, folder / "morrow-symbol.svg"):
            path.rename(runtime / path.name)
    data["entryPoints"]["service"] = runtime.name + "/MorrowLock.qml"
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    package(Path(sys.argv[1]))
