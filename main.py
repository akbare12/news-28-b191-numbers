"""main.py — entry program for make.fun news-image-20261128 (b191).

The image is rendered at build time by gen.py (Pillow) and committed to
this repository as entry.png. This program is the only thing the grader
runs: it copies that committed image to the output directory, byte for
byte, and nothing else.

Standard library only (os, shutil, struct, sys): the grader runs with no
network and no third-party packages installed, so this file must not
import anything else.

Determinism: the copy is byte-identical on every run, and the output
file is left world-readable (mode 0644) so the scorer can read it.

Layout of the image (1024x1024, rendered by gen.py):
  header -> six-number strip -> three hero cards (Kunar, Taiwan,
  Myanmar) -> UTC time strip -> ten numbered cards (scenes 4-13) ->
  world map with pins 1-13 (bottom-left) + ALSO list 14-44 ->
  DATE CHECK + HOW SURE legend.
"""

import os
import shutil
import struct
import sys

SRC_NAME = "entry.png"
MAX_BYTES = 1048576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
OUTPUT_MODE = 0o644  # world-readable: the grader runs as nobody,
                      # so a 0600 output would be unreadable to the scorer


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print("main.py: error: %s" % message, file=sys.stderr)
    sys.exit(1)


def repo_dir():
    """Directory holding this file (and therefore entry.png)."""
    return os.path.dirname(os.path.abspath(__file__))


def read_png_size(path):
    """Return (width, height) from a PNG IHDR chunk, stdlib only."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        fail("%s is not a PNG file" % path)
    if header[12:16] != b"IHDR":
        fail("%s has no IHDR chunk where one is expected" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate_source(path):
    """Check the committed image meets the competition gate."""
    if not os.path.isfile(path):
        fail("source image not found: %s" % path)
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        fail("source image is %d bytes, over the 1048576 limit" % size)
    width, height = read_png_size(path)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("source image is %dx%d, expected 1024x1024"
             % (width, height))
    return size


def output_path():
    """Output file inside MAKEFUN_OUTPUT_DIR (default 'out')."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, "entry.png")


def main():
    src = os.path.join(repo_dir(), SRC_NAME)
    src_size = validate_source(src)

    dst = output_path()
    dst_dir = os.path.dirname(os.path.abspath(dst))
    # makedirs is a no-op when the directory already exists; the mode of
    # the output directory itself is never changed here.
    os.makedirs(dst_dir, exist_ok=True)

    shutil.copyfile(src, dst)
    dst_size = os.path.getsize(dst)
    if dst_size != src_size:
        fail("copy size mismatch: src %d bytes, dst %d bytes"
             % (src_size, dst_size))

    os.chmod(dst, OUTPUT_MODE)
    mode = os.stat(dst).st_mode & 0o777
    if mode != OUTPUT_MODE:
        fail("output mode is %o, expected 0644" % mode)

    print("main.py: wrote %s (%d bytes, 1024x1024, mode 0644)"
          % (dst, dst_size))


if __name__ == "__main__":
    main()
