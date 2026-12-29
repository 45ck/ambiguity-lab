"""Verify inert data and model assets. Downloads require an explicit command."""
import argparse
import os
import hashlib
import json
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE/"sources.json").read_text())


def check_file(path, sha):
    with path.open("rb") as f:
        digest = hashlib.sha256()
        for chunk in iter(lambda: f.read(1048576), b""):
            digest.update(chunk)
    if digest.hexdigest() != sha:
        raise ValueError(f"incorrect SHA-256 for {path.name}")


def validate(folder, name):
    path = folder/name
    check_file(path, PINS[name]["sha256"])
    return path


def fetch(folder, group):
    folder.mkdir(parents=True, exist_ok=True)
    for filename, item in PINS.items():
        if item["group"] != group:
            continue
        dst = folder/filename
        if not dst.exists():
            with tempfile.NamedTemporaryFile(dir=folder) as tmp:
                with urllib.request.urlopen(item["url"], timeout=90) as src:
                    for chunk in iter(lambda: src.read(1048576), b""):
                        tmp.write(chunk)
                        if tmp.tell() > 180_000_000:
                            raise ValueError("over size limit")
                tmp.flush()
                check_file(Path(tmp.name), item["sha256"])
                os.link(tmp.name, dst)
        validate(folder, filename)
        print("Verified", filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=sorted({p["group"] for p in PINS.values()}))
    parser.add_argument("--cache", type=Path, default=HERE/"cache")
    args = parser.parse_args()
    fetch(args.cache, args.group)
