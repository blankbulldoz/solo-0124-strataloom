from dataclasses import dataclass

MODES = ("exact", "row", "wide")
MAX_SPAN = 128 * 1024


@dataclass(frozen=True)
class Span:
    offset: int
    length: int
    rows: tuple


def spans(window, mode):
    width = 2 * (window.last[2] - window.start[2] + 1)
    group = []
    for pos in window.rows():
        if mode == "exact" and window.step[2] > 1:
            for x in range(window.count[2]):
                yield Span(pos + x * window.step[2] * 2, 2, ())
        elif mode != "wide":
            yield Span(pos, width, (0,))
        else:
            if group and pos + width - group[0] > MAX_SPAN:
                yield grouped(group, width)
                group = []
            group.append(pos)
    if group:
        yield grouped(group, width)


def grouped(rows, width):
    return Span(rows[0], rows[-1] + width - rows[0], tuple(p - rows[0] for p in rows))


def estimate(window, mode):
    calls = total = largest = 0
    for span in spans(window, mode):
        calls += 1
        total += span.length
        largest = max(largest, span.length)
    return dict(
        calls=calls, fetched=total, largest=largest, excess=total - 2 * window.size
    )
