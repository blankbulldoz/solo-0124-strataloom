from .geometry import Window

CASES = {
    "sheet": ([2, 0, 0], [1, 128, 128], [1, 1, 1]),
    "wall": ([0, 0, 17], [64, 256, 1], [1, 1, 1]),
    "comb": ([3, 24, 1], [1, 128, 128], [1, 1, 4]),
    "needle": ([0, 0, 0], [64, 8, 2], [1, 32, 511]),
    "bulk": ([0, 0, 0], [8, 256, 128], [1, 1, 4]),
    "corner": ([61, 248, 500], [3, 8, 12], [1, 1, 1]),
}


def presets():
    return {
        key: dict(start=a, count=b, step=c, volume="first", order="zyx")
        for key, (a, b, c) in CASES.items()
    }


def describe(window: Window):
    return dict(
        shape=window.shape,
        points=window.size,
        last=window.last,
        bytes=window.size * 2,
        order=window.order,
        volume=window.volume,
    )
