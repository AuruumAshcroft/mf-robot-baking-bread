#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

The picture is pre-rendered (entry.jpg, 1024x1024 JPEG): a tiny,
flour-dusted kitchen robot in an oversized chef hat proudly balancing a
hilariously lopsided sourdough loaf bigger than itself, one foot lifted
as it counterbalances the weight. This program copies those exact bytes
to /output/entry.png using only the Python standard library, after
verifying the asset really is a 1024x1024 JPEG within the 1 MiB gate.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "entry.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers, or None."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    return None


def main():
    if not os.path.isfile(ASSET):
        sys.exit(f"missing pre-rendered asset: {ASSET}")
    with open(ASSET, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        sys.exit(f"asset is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_size(data)
    if size != EXPECTED:
        sys.exit(f"asset dimensions {size}, expected {EXPECTED}")
    if data[-2:] != b"\xff\xd9":
        sys.exit("asset is truncated: missing JPEG end-of-image marker")
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    tmp = OUTPUT + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, OUTPUT)
    with open(OUTPUT, "rb") as fh:
        written = fh.read()
    if written != data:
        sys.exit("read-back mismatch: output differs from the asset")
    print(f"wrote {OUTPUT}: {len(data)} bytes, {size[0]}x{size[1]} JPEG")
    print("tiny flour-dusted robot, one enormous lopsided loaf, total pride")


if __name__ == "__main__":
    main()
