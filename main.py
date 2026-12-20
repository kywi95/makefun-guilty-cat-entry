#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat — entry program.

The picture sits beside this script as entry.jpg: one 1024x1024
JPEG under 1 MiB, a cat, a tipped mug, and no plausible deniability.
Running the program copies it to /output/entry.png for the gate.

Standard library only; the cat accepts no responsibility.
"""

import os
import sys
from pathlib import Path

LIMIT_BYTES = 1024 * 1024
WANT_WIDTH = 1024
WANT_HEIGHT = 1024
FRAME_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def locate_picture() -> Path:
    """Find entry.jpg, honouring MAKEFUN_BOT_DIR when the runner sets it."""
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        candidate = Path(bot_dir) / "entry.jpg"
        if candidate.is_file():
            return candidate
    return Path(__file__).resolve().parent / "entry.jpg"


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"broken JPEG at byte {pos}")
        marker = data[pos + 1]
        if marker == 0xDA:  # scan data starts; frame should have shown by now
            break
        seg_len = int.from_bytes(data[pos + 2:pos + 4], "big")
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            raise ValueError(f"bad segment length at byte {pos}")
        if marker in FRAME_MARKERS:
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        pos += 2 + seg_len
    raise ValueError("no start-of-frame segment in JPEG")


def check_picture(data: bytes, source: Path) -> tuple[int, int]:
    """Validate entry.jpg against the bounty gate; raise ValueError if not."""
    if not data:
        raise ValueError(f"picture is empty: {source}")
    if len(data) > LIMIT_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB limit")
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("picture is not a complete JPEG")
    width, height = jpeg_size(data)
    if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
        raise ValueError(f"picture is {width}x{height}, want 1024x1024")
    return width, height


def main() -> int:
    source = locate_picture()
    if not source.is_file():
        print(f"error: entry.jpg not found: {source}", file=sys.stderr)
        return 1
    data = source.read_bytes()
    try:
        width, height = check_picture(data, source)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    output = Path("/output/entry.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    print(f"wrote {output} ({len(data)} bytes, {width}x{height} JPEG)")
    print("the cat was nowhere near the mug, allegedly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
