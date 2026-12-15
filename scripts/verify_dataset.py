"""Verify local files against a user-supplied dataset manifest, without downloading."""
import argparse
import hashlib
import json
from pathlib import Path


def verify_files(root, files):
    root = root.resolve()
    if not files:
        raise ValueError("Manifest has no acquired files")
    seen = set()
    for entry in files:
        path = (root / entry["path"]).resolve()
        if not path.is_relative_to(root) or path in seen:
            raise ValueError("Unsafe or duplicate manifest path")
        seen.add(path)
        if not path.is_file() or path.stat().st_size != entry["bytes"]:
            raise ValueError(f"Missing file or size mismatch: {entry['path']}")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != entry["sha256"]:
            raise ValueError(f"Digest mismatch: {entry['path']}")
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    print(f"Verified {verify_files(args.root, manifest['files'])} file(s); integrity only.")


if __name__ == "__main__":
    main()
