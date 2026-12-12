from contextlib import contextmanager

from .comparison import compare
from .extraction import locate, read_window
from .geometry import ORDERS, Window
from .inspection import extents, receipt
from .media import Media
from .presets import describe, presets
from .response import Response
from .runtime import Runtime
from .spans import MODES, estimate
from .summary import distribution, preview
from .validation import Rejection

READS = ("preview", "raw", "locate", "distribution", "compare")


class Service:
    def __init__(self):
        self.media = Media()
        self.runtime = Runtime()

    def close(self):
        self.media.close()

    def control(self, action, body):
        if action == "catalog":
            return dict(
                volumes=self.media.catalog,
                presets=presets(),
                orders=ORDERS,
                modes=MODES,
            )
        if action == "state":
            return self.runtime.snapshot()
        if action == "ranges":
            return extents(Window.decode(body), body)
        if action == "receipt":
            with self.runtime.lock:
                return receipt(self.runtime.log, self.runtime.instance, body)
        if action == "latency":
            return self.runtime.latency(body, READS)
        if action in ("switch", "restore"):
            return self.runtime.change(body, action == "restore")
        if action == "plan":
            window = Window.decode(body)
            return dict(
                **describe(window), plans={m: estimate(window, m) for m in MODES}
            )
        raise Rejection("未找到此操作", 404)

    @contextmanager
    def handle(self, action, body):
        if action not in READS:
            yield Response.json(self.control(action, body))
            return
        window = Window.decode(body)
        ticket = self.runtime.begin(action, window)
        facts = {}
        ok = False
        try:
            response = self.execute(ticket, window, body, facts)
            yield response
            ok = True
        finally:
            self.runtime.finish(ticket, ok, facts)

    def execute(self, ticket, window, body, facts):
        envelope = dict(
            instance=self.runtime.instance,
            epoch=ticket.epoch,
            mode=ticket.mode,
            seq=ticket.seq,
            **describe(window),
        )
        if ticket.action == "locate":
            point = locate(self.media, window, body.get("index"))
            facts.update(calls=1, fetched=2)
            return Response.json(dict(**envelope, **point))
        if ticket.action == "compare":
            total, pair = compare(self.media, window, ticket.mode, body)
            facts.update(total)
            return Response.json(dict(**envelope, **pair))
        result = read_window(self.media, window, ticket.mode)
        facts.update(result.facts)
        if ticket.action == "raw":
            return Response.binary(result, ticket, self.runtime.instance)
        extra = (
            preview(window, result.raw)
            if ticket.action == "preview"
            else distribution(result.raw)
        )
        return Response.json({**envelope, **facts, **extra})
