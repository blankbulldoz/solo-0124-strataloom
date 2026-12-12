from itertools import islice

from .spans import MODES, spans
from .validation import Rejection, choice, number


def extents(window, body):
    mode = choice(body.get("mode"), MODES, "档位")
    start = number(body.get("skip", 0), 0, window.size - 1, "起始区间")
    limit = number(body.get("limit", 16), 1, 128, "显示区间数")
    page = list(islice(spans(window, mode), start, start + limit + 1))
    if not page:
        raise Rejection("起始区间超出此档位的范围")
    records = []
    for index, span in enumerate(page[:limit], start):
        selected = len(span.rows) * window.count[2] if span.rows else 1
        records.append(
            dict(
                index=index,
                offset=span.offset,
                end=span.offset + span.length,
                points=selected,
                extra=span.length - 2 * selected,
            )
        )
    return dict(
        mode=mode, ranges=records, next=start + limit if len(page) > limit else None
    )


def receipt(activity, instance, body):
    if body.get("instance") != instance:
        raise Rejection("请求不属于当前实例", 409)
    seq = number(body.get("seq"), 1, 2**63 - 1, "请求号")
    if seq in activity.live:
        return dict(status="active", ticket=activity.live[seq].snapshot())
    for record in activity.recent:
        if record["seq"] == seq:
            return dict(status="done" if record["ok"] else "failed", ticket=record)
    if seq > activity.serial:
        raise Rejection("尚未接入该请求", 404)
    raise Rejection("该请求已经离开保留区", 410)
