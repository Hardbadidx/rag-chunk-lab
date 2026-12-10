"""Fingerprint the frozen code. tests/test_reproduce.py fails if any of it changes.

    python eval/freeze.py --print     # show the current hash
"""
import hashlib
import sys

from common import ROOT

FROZEN_FILES = ["chunklab/text.py", "chunklab/chunkers.py", "chunklab/retrievers.py", "chunklab/evaluate.py"]


def fingerprint() -> str:
    h = hashlib.sha256()
    for f in FROZEN_FILES:
        h.update(f.encode() + b"\0" + (ROOT / f).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


if __name__ == "__main__":
    print(fingerprint() if "--print" in sys.argv else __doc__)
