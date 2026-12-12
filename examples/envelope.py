"""按实际回执汇总一次回放的读取放大和代次归属。"""

from collections import defaultdict


def usage(rows):
    delivered = sum(r["received"] for r in rows)
    fetched = sum(r["fetched"] for r in rows)
    times = [(r["start"], 1) for r in rows] + [(r["stop"], -1) for r in rows]
    peak = current = 0
    for _, delta in sorted(times):
        current += delta
        peak = max(peak, current)
    periods = sorted((item["start"], item["stop"]) for item in rows)
    occupied = 0
    latest = 0
    for start, stop in periods:
        if stop > latest:
            occupied += stop - max(start, latest)
            latest = stop
    return {
        "occupied_ms": round(occupied / 1e6, 3),
        "requests": len(rows),
        "peak_parallel": peak,
        "returned": delivered,
        "read": fetched,
        "amplification": round(fetched / delivered, 4) if delivered else None,
        "calls": sum(r["calls"] for r in rows),
    }


def timeline(records):
    buckets = defaultdict(list)
    for r in records:
        if "error" not in r:
            buckets[r["instance"], r["epoch"], r["mode"]].append(r)
    result = []
    for (instance, epoch, mode), items in sorted(buckets.items()):
        first = min(items, key=lambda item: item["start"])
        last = max(items, key=lambda item: item["stop"])
        result.append(
            {
                "instance": instance,
                "epoch": epoch,
                "mode": mode,
                "first_sent": first["seq"],
                "last_received": last["seq"],
                "wall_ms": round((last["stop"] - first["start"]) / 1e6, 3),
                **usage(items),
            }
        )
    return result
