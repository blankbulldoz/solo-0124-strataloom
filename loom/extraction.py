import hashlib
import struct
import time
from dataclasses import dataclass

from .geometry import address
from .layout import permute, select_rows
from .media import Positioned
from .spans import spans


@dataclass(frozen=True)
class Slice:
    raw: bytes
    facts: dict


def read_window(media, window, mode):
    started = time.perf_counter_ns()
    positioned = Positioned(media.descriptor(window.volume))
    data = bytearray()
    for span in spans(window, mode):
        block = positioned.take(span.offset, span.length)
        data.extend(select_rows(block, span, window))
    if len(data) != 2 * window.size:
        raise OSError("取样点数不一致")
    result = permute(data, window)
    digest = hashlib.sha256(result).hexdigest()
    return Slice(
        result,
        dict(
            mode=mode,
            calls=positioned.calls,
            fetched=positioned.fetched,
            bytes=len(result),
            sha256=digest,
            ms=round((time.perf_counter_ns() - started) / 1e6, 3),
        ),
    )


def locate(media, window, index):
    pos = window.coordinate(index)
    offset = address(*pos)
    block = Positioned(media.descriptor(window.volume)).take(offset, 2)
    return dict(
        index=index, coordinate=pos, offset=offset, value=struct.unpack("<H", block)[0]
    )
