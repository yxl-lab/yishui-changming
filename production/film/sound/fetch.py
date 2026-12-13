"""Fetch pinned notes. Pass --check to verify an offline sample cache."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "notes.json").read_text(encoding="utf-8"))
DEST = HERE / "samples"


def valid(data, ref):
    if len(data) != ref["bytes"]:
        return False
    prefix = f"blob {len(data)}\0".encode()
    return hashlib.sha1(prefix+data).hexdigest() == ref["sha"]


def fetch(key, offline):
    ref = MANIFEST[key]
    target = DEST / (key + ".wav")
    if not key.isalnum() or ref["library"] not in ("VCSL", "VSCO-2-CE"):
        raise ValueError("Invalid sample descriptor: " + key)
    if target.is_file() and valid(target.read_bytes(), ref):
        return
    if offline:
        raise ValueError(f"Missing or invalid sample: {target.name}")
    url = ("https://raw.githubusercontent.com/sgossner/"
           f"{ref['library']}/{ref['revision']}/{quote(ref['path'])}")
    with urlopen(url, timeout=60) as response:
        data = response.read(ref["bytes"] + 1)
    if not valid(data, ref):
        raise ValueError("Integrity check failed: " + key)
    temp = target.with_suffix(".part")
    temp.write_bytes(data)
    temp.replace(target)
    print(target.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check:
        DEST.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as jobs:
        list(jobs.map(lambda k: fetch(k, args.check), MANIFEST))
    print(len(MANIFEST), "samples verified")
