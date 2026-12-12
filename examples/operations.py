from .client import Refused


def attempt(client, action, body):
    try:
        return client.post(action, **body)
    except Refused as error:
        return dict(status=error.status, reason=error.message)


def catalog(client):
    result = client.post("catalog")
    return dict(
        volumes=result["volumes"],
        windows=list(result["presets"]),
        orders=result["orders"],
    )


def plan(client):
    w = client.pick("needle")
    return dict(
        plans=client.post("plan", **w),
        outside=attempt(client, "plan", dict(w, start=[0, 0, 1])),
    )


def preview(client):
    w = client.pick("corner", order="xzy")
    results = []
    for v in ["first", "second"]:
        r = client.post("preview", **dict(w, volume=v))
        r.pop("image")
        results.append(r)
    return results


def raw(client):
    w = client.pick("comb")
    return [client.post("raw", **dict(w, order=axes)) for axes in ["zyx", "xzy"]]


def locate(client):
    w = client.pick("corner", order="yzx")
    return [attempt(client, "locate", dict(w, index=i)) for i in [0, 11, 12, 287, 288]]


def distribution(client):
    w = client.pick("corner")
    return {
        v: client.post("distribution", **dict(w, volume=v)) for v in ["first", "second"]
    }


def compare(client):
    w = client.pick("wall")
    return [attempt(client, "compare", dict(w, mode=m)) for m in ["wide", "exact"]]


def switch(client):
    base = client.identity()
    activated = client.post("switch", **base, mode="row")
    stale = attempt(client, "switch", dict(base, mode="wide"))
    return dict(
        activated=activated,
        conflict=stale,
        read=client.post("raw", **client.pick("comb")),
    )


def restore(client):
    base = client.identity()
    client.post("switch", **base, mode="wide")
    token = client.identity()
    missing = attempt(client, "restore", dict(token, origin=99))
    return dict(
        missing=missing,
        new=client.post("restore", **token, origin=base["epoch"]),
        history=client.post("state")["history"],
    )


def state(client):
    w = client.pick("sheet")
    client.post("raw", **w)
    attempt(client, "locate", dict(w, index=-1))
    return client.post("state")


def latency(client):
    w = client.pick("comb")
    rows = []
    for m in ["exact", "row"]:
        if m != "exact":
            client.post("switch", **client.identity(), mode=m)
        for _ in range(5):
            client.post("raw", **w)
        rows.append(client.post("latency"))
    return rows


def ranges(client):
    w = client.pick("needle")
    choice = dict(w, mode="wide", limit=2)
    first = client.post("ranges", **choice)
    return [
        first,
        client.post("ranges", **choice, skip=first["next"]),
        attempt(client, "ranges", dict(choice, skip=128)),
    ]


def receipt(client):
    raw = client.post("raw", **client.pick("sheet"))
    key = dict(seq=raw["seq"], instance=raw["instance"])
    return [
        client.post("receipt", **key),
        attempt(client, "receipt", dict(key, instance="expired")),
    ]
