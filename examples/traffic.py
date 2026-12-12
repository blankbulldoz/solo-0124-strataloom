import math
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from time import monotonic_ns


def run_flow(client, sequence, workers):
    def once(index):
        label, body = sequence[index]
        record = dict(label=label, ordinal=index)
        try:
            record.update(client.post("raw", **body))
        except Exception as e:
            record.update(error=str(e))
        return record

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(once, i) for i in range(len(sequence))]
        return [future.result() for future in futures]


def overview(records):
    failed = []
    groups = defaultdict(list)
    for r in records:
        if "error" in r or r["received"] != r["bytes"] or r["digest"] != r["sha256"]:
            failed.append(r)
            continue
        groups[(r["label"], r["epoch"], r["mode"])].append(r)
    summaries = []
    for (label, epoch, mode), rows in groups.items():
        elapsed = sorted(r["roundtrip_ms"] for r in rows)
        start = min(r["start"] for r in rows)
        end = max(r["stop"] for r in rows)
        summaries.append(
            dict(
                label=label,
                epoch=epoch,
                mode=mode,
                count=len(rows),
                calls=sorted({r["calls"] for r in rows}),
                fetched=sorted({r["fetched"] for r in rows}),
                p50_ms=elapsed[math.ceil(0.5 * len(rows)) - 1],
                p95_ms=elapsed[math.ceil(0.95 * len(rows)) - 1],
                duration_ms=round((end - start) / 1e6, 3),
                digests=sorted({r["digest"] for r in rows}),
            )
        )
    return dict(
        groups=summaries,
        errors=failed,
        instances=sorted({r["instance"] for r in records if "instance" in r}),
    )


def crossing(client, specs):
    # 先送出实际厚片。只有服务确实报告在途时才尝试切换。
    first = client.post("state")
    current = first["current"]
    ident = first["instance"]
    target = "row" if current["mode"] == "exact" else "exact"
    with ThreadPoolExecutor(max_workers=2) as pool:
        outstanding = pool.submit(run_flow, client, [("bulk", specs["bulk"])] * 2, 2)
        stream = pool.submit(run_flow, client, [("sheet", specs["sheet"])] * 48, 2)
        deadline = monotonic_ns() + 5_000_000_000
        change = None
        while monotonic_ns() < deadline and not outstanding.done():
            snap = client.post("state")
            if any(item["count"] == specs["bulk"]["count"] for item in snap["active"]):
                change = client.post(
                    "switch", instance=ident, epoch=current["epoch"], mode=target
                )
                break
        readings = outstanding.result() + stream.result()
    readings.extend(run_flow(client, [("comb", specs["comb"])] * 4, 2))
    final = client.post("state")
    during = (
        []
        if change is None
        else [r["seq"] for r in readings if r.get("seq") in change["active"]]
    )
    return dict(
        before=[ident, first["process"]["pid"]],
        change=change,
        overlap=during,
        after=[final["instance"], final["process"]["pid"]],
        summary=overview(readings),
        records=readings,
    )
