"""Stuffing Wig, Innocent Face.

A prim orange tabby sits upright on a catastrophically shredded
sofa, chin raised, eyes looking innocently away, one tuft of white
stuffing on its head like a tiny wig. No words anywhere.
"""

import hashlib
import os
import shutil
from pathlib import Path

ENTRY = Path(__file__).resolve().parent / "entry.jpg"


def main() -> None:
    data = ENTRY.read_bytes()
    # Bounty gate: entry.png is a whole PNG or JPEG, at most 1 MiB
    # and 1024 by 1024 pixels; keep the file in the 300-600 KB band.
    assert 300_000 <= len(data) <= 600_000, len(data)
    assert len(data) <= 1024 * 1024
    # A real JPEG starts with the SOI marker FF D8 and ends FF D9,
    # so a renamed PNG/WebP can never slip through as the entry.
    assert data[:2] == b"\xff\xd8", "entry.jpg must be a JPEG (SOI)"
    assert data[-2:] == b"\xff\xd9", "entry.jpg must end with JPEG EOI"
    # Walk the JPEG segments to the Start-Of-Frame marker and check
    # the exact dimensions, so a resized or swapped image fails here
    # instead of at judging: this entry is 819 by 1024 pixels.
    width = height = None
    i = 2
    while i + 4 <= len(data):
        assert data[i] == 0xFF, "corrupt JPEG segment"
        j = i + 1
        while j < len(data) and data[j] == 0xFF:
            j += 1
        assert j < len(data), "truncated JPEG marker"
        marker = data[j]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[j + 4 : j + 6], "big")
            width = int.from_bytes(data[j + 6 : j + 8], "big")
            break
        if marker == 0xDA:
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD9:
            i = j + 1
            continue
        seg_len = int.from_bytes(data[j + 1 : j + 3], "big")
        assert seg_len >= 2, "corrupt JPEG segment length"
        assert j + 1 + seg_len <= len(data), "JPEG segment overruns file"
        i = j + 1 + seg_len
    assert (width, height) == (819, 1024), (width, height)
    assert width <= 1024 and height <= 1024
    # Portrait framing keeps the cat tall and prim above the
    # shredded sofa; a landscape swap would flatten the gag.
    assert height > width, "cat portrait must stay taller than wide"
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / "entry.png"
    shutil.copyfile(ENTRY, out)
    # The judged artifact must be byte-identical to the checked
    # image; a short or torn copy fails here, not at judging.
    written = out.read_bytes()
    assert hashlib.sha256(written).digest() == hashlib.sha256(data).digest()


if __name__ == "__main__":
    main()
