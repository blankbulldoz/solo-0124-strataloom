import random
import struct

from .geometry import SHAPE

# 区间为左闭右开。变化量在 16 位范围内回绕。
PATCHES = [
    ((3, 12), (24, 88), (7, 99), 1700),
    ((11, 30), (88, 126), (99, 200), -800),
    ((31, 33), (0, 256), (250, 267), 3200),
    ((61, 64), (248, 256), (500, 512), -13),
]


def layers():
    generator = random.Random(834721)
    for z in range(SHAPE[0]):
        base = generator.randbytes(SHAPE[1] * SHAPE[2] * 2)
        changed = bytearray(base)
        for (lo, hi), (a, b), (c, d), amount in PATCHES:
            if not lo <= z < hi:
                continue
            for y in range(a, b):
                for x in range(c, d):
                    offset = 2 * (y * SHAPE[2] + x)
                    value = struct.unpack_from("<H", base, offset)[0]
                    struct.pack_into("<H", changed, offset, (value + amount) % 65536)
        yield base, changed
