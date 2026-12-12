import math
import statistics
import sys
from array import array


def values(raw):
    data = array("H")
    data.frombytes(raw)
    if sys.byteorder != "little":
        data.byteswap()
    return data


def preview(window, raw):
    data = values(raw)
    _, h, w = window.shape
    dy = math.ceil(h / 40)
    dx = math.ceil(w / 80)
    picture = [data[y * w : (y + 1) * w : dx].tolist() for y in range(0, h, dy)]
    return dict(
        image=picture,
        spacing=[dy, dx],
        head=data[:6].tolist(),
        tail=data[-6:].tolist(),
        first=window.coordinate(0),
        last=window.coordinate(len(data) - 1),
    )


def distribution(raw):
    data = values(raw)
    bins = [0] * 16
    for n in data:
        bins[n >> 12] += 1
    return dict(
        points=len(data),
        minimum=min(data),
        maximum=max(data),
        mean=round(statistics.mean(data), 3),
        bins=bins,
    )
