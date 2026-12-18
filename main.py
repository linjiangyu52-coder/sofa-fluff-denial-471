#!/usr/bin/env python3
"""Sofa Fluff Denial: Pairwise Image Judge entry.

The picture: a golden retriever holds a press conference in front of
the sofa it definitely did not explode -- paw raised in oath, fluff
wig on its head, a tuft on its nose, microphones waiting for a
statement it will never give.

This program copies the shipped 1024x1024 picture (sofa.png, beside
this file) to /output/entry.png, after checking the PNG header really
says 1024x1024 and the file fits the competition's 1 MiB cap, so a
bad asset fails loudly here instead of silently at the gate.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "sofa.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576  # 1 MiB gate cap
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Return (width, height) from a PNG IHDR chunk, or None."""
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        return None
    if header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_source(path):
    """Raise ValueError unless path is a gate-ready picture."""
    if not os.path.isfile(path):
        raise ValueError(f"missing picture: {path}")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"picture is {size} bytes, over the 1 MiB cap")
    dims = png_dimensions(path)
    if dims is None:
        raise ValueError("picture is not a readable PNG")
    if dims != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"picture is {dims[0]}x{dims[1]}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return size


def main() -> int:
    try:
        size = check_source(SOURCE)
    except ValueError as err:
        print(f"entry check failed: {err}", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    written = os.path.getsize(OUTPUT)
    if written != size:
        print("copy truncated: size mismatch", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT} ({written} bytes, 1024x1024 PNG)")
    print("statement from the retriever: no comment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
