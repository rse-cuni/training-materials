# /// script
# requires-python = ">=3.10"
# dependencies = ["cairosvg", "numpy", "pillow"]
# ///
"""Score an SVG against reference.png.

Usage:  uv run score.py drawing.svg

Renders the SVG at 512x512 and prints SCORE = PSNR in dB against reference.png
(higher is better). It also checks the rules; a broken rule gives a score of 0.
"""
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cairosvg
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
MAX_BYTES = 30_000
MAX_ELEMENTS = 200
FORBIDDEN_TAGS = {"image", "foreignObject", "script"}


def fail(msg):
    print(f"RULE VIOLATION: {msg}")
    print("SCORE: 0.00")
    sys.exit(1)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = Path(sys.argv[1])
    data = path.read_bytes()

    if len(data) > MAX_BYTES:
        fail(f"file is {len(data)} bytes, limit is {MAX_BYTES}")
    if re.search(rb"base64|data:", data):
        fail("embedded data is not allowed")
    for m in re.finditer(rb"url\(\s*['\"]?([^)'\"]*)", data):
        if not m.group(1).startswith(b"#"):
            fail("only local url(#id) references are allowed")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        fail(f"not valid XML: {e}")
    for el in root.iter():
        for k, v in el.attrib.items():
            if k.split("}")[-1] == "href" and not v.startswith("#"):
                fail("only local href=\"#id\" references are allowed")
    tags = [el.tag.split("}")[-1] for el in root.iter()]
    bad = FORBIDDEN_TAGS.intersection(tags)
    if bad:
        fail(f"forbidden elements: {sorted(bad)}")
    if len(tags) > MAX_ELEMENTS:
        fail(f"{len(tags)} elements, limit is {MAX_ELEMENTS}")

    png = cairosvg.svg2png(bytestring=data, output_width=512, output_height=512,
                           background_color="white")
    got = np.asarray(Image.open(io.BytesIO(png)).convert("RGB"), dtype=np.float64)
    ref = np.asarray(Image.open(HERE / "reference.png").convert("RGB"), dtype=np.float64)

    mse = ((ref - got) ** 2).mean()
    psnr = 10 * np.log10(255.0 ** 2 / max(mse, 1e-10))
    mae = np.abs(ref - got).mean()
    print(f"elements: {len(tags)}  bytes: {len(data)}")
    print(f"mean abs pixel error: {mae:.2f}")
    print(f"SCORE: {psnr:.2f}")


if __name__ == "__main__":
    main()
