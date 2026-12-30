"""No steps; read which colors are on a PNG picture.

---
rules: [COMPONENT-08]
"""

import colorsys
import struct
import zlib

_NAMES = {0: "red", 120: "green", 240: "blue"}
_DARK = 60
"""The edges of a solid are nearly black, and that can have any hue."""
_ENOUGH = 200
"""Fewer pixels than this are the edge between two colors."""


def colors_on(png):
    """Name the colors that a good part of the picture has, without the gray ones."""
    counts = dict.fromkeys(_NAMES.values(), 0)
    for red, green, blue, alpha in _pixels(png):
        hue, saturation, brightest = colorsys.rgb_to_hsv(red, green, blue)
        if alpha and saturation > 0.5 and brightest > _DARK:
            nearest = round(hue * 3) % 3 * 120
            counts[_NAMES[nearest]] += 1
    return {name for name, count in counts.items() if count > _ENOUGH}


def _pixels(png):
    """Give the pixels of a picture with 8 bits for each channel."""
    width, _, depth, kind = struct.unpack(">IIBB", png[16:26])
    channels = {2: 3, 6: 4}[kind]
    assert depth == 8, "a picture with 8 bits for each channel"
    data = zlib.decompress(b"".join(_parts(png)))
    step = width * channels + 1
    above = bytes(step - 1)
    for start in range(0, len(data), step):
        above = _row(data[start], data[start + 1 : start + step], above, channels)
        for at in range(0, len(above), channels):
            pixel = above[at : at + channels]
            yield (*pixel, 255) if channels == 3 else pixel


def _parts(png):
    at = 8
    while at < len(png):
        (size,) = struct.unpack(">I", png[at : at + 4])
        if png[at + 4 : at + 8] == b"IDAT":
            yield png[at + 8 : at + 8 + size]
        at += size + 12


def _row(way, data, above, channels):
    """Undo the filter of one row: a byte holds the difference with its neighbors."""
    row = bytearray(data)
    for at in range(len(row)):
        left = row[at - channels] if at >= channels else 0
        corner = above[at - channels] if at >= channels else 0
        row[at] = (row[at] + _guess(way, left, above[at], corner)) % 256
    return bytes(row)


def _guess(way, left, above, corner):
    if way == 4:
        ahead = left + above - corner
        near = (left, above, corner)
        return min(near, key=lambda one: abs(ahead - one))
    return (0, left, above, (left + above) // 2)[way]
