#!/usr/bin/env python3
"""Ship the loaf-hug picture as the entry image.

The picture was generated in the build session: a tiny flour-dusted
kitchen robot, chef hat slipping over one eye, hugging a sourdough
loaf far bigger than itself while the loaf droops against its cheek
and one little foot slides through the flour. This program validates
the shipped JPEG against the gate (whole file, 1024x1024, at most
1 MiB) and writes it byte for byte to /output/entry.png. Standard
library only, no network, deterministic output.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "loaf-hug-baker.jpg")
MAX_BYTES = 1_048_576
WANT = (1024, 1024)
OUT = "/output/entry.png"


def jpeg_size(data):
    """Return (width, height) from the first SOF marker, or None."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        seg_len = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            return None
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(
                ">HH", data[pos + 5:pos + 9])
            return (width, height)
        pos += 2 + seg_len
    return None


def main():
    with open(PICTURE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        sys.exit("picture over 1 MiB: %d bytes" % len(data))
    size = jpeg_size(data)
    if size != WANT:
        sys.exit("picture is %r, want %r" % (size, WANT))
    if data[-2:] != b"\xff\xd9":
        sys.exit("picture is truncated: no JPEG end marker")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as fh:
        fh.write(data)
    print("wrote %s %d bytes sha256=%s"
          % (OUT, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
