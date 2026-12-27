"""Build PNG files in memory, for the image reader's tests and every other test that reads images.

A picture made here is a real PNG, one white bit for every pixel, so any viewer opens it, but it
holds no figures: a test that needs the model to read something hands it a replay. The pixel data
is stored, not compressed. The zlib stream is written block by block, by hand, so the bytes of a
picture, and their sha256, are the same on every machine and with every zlib. Nothing binary is
committed and nothing here reads a file.
"""

from __future__ import annotations

import struct
import zlib

_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_STORED_BLOCK = 65_535  # the most that one stored deflate block holds


def _chunk(kind: bytes, data: bytes) -> bytes:
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))


def _stored(data: bytes) -> bytes:
    """A zlib stream whose deflate blocks are stored, not compressed."""
    blocks = [data[start : start + _STORED_BLOCK] for start in range(0, len(data), _STORED_BLOCK)]
    stream = b"\x78\x01"  # deflate, a 32 KB window, no compression asked for
    for number, block in enumerate(blocks, start=1):
        final = number == len(blocks)
        stream += struct.pack("<BHH", final, len(block), len(block) ^ 0xFFFF) + block
    return stream + struct.pack(">I", zlib.adler32(data))


def png(width: int = 300, height: int = 300) -> bytes:
    """A white PNG of this size (at least 1 by 1): grey scale, one bit for each pixel."""
    row = b"\x00" + b"\xff" * ((width + 7) // 8)  # filter type 0, then the pixels of the row
    header = struct.pack(">IIBBBBB", width, height, 1, 0, 0, 0, 0)  # 1 bit, grey, no interlace
    pixels = _chunk(b"IDAT", _stored(row * height))
    return _SIGNATURE + _chunk(b"IHDR", header) + pixels + _chunk(b"IEND", b"")
