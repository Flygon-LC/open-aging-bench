"""Fetch and verify the pinned public files for one local pilot."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch(track, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for source in json.loads(Path(__file__).with_name("sources.json").read_text()):
        if source["track"] != track:
            continue
        url = source["url"]
        path = dest / url.rsplit("/", 1)[1]
        if path.exists() and sha(path) == source["sha256"]:
            continue
        with NamedTemporaryFile(dir=dest, delete=False) as tmp:
            partial = Path(tmp.name)
        try:
            with urlopen(url, timeout=120) as src, partial.open("wb") as out:
                shutil.copyfileobj(src, out)
            if sha(partial) != source["sha256"]:
                raise ValueError(f"checksum mismatch for {url}")
            partial.replace(path)
        finally:
            partial.unlink(missing_ok=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("track", choices=("age", "transfer"))
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    fetch(args.track, args.destination)
