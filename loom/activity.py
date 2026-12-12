import math
from collections import Counter, deque
from dataclasses import asdict, dataclass
from time import monotonic_ns


@dataclass(frozen=True)
class Ticket:
    seq: int
    epoch: int
    mode: str
    action: str
    volume: str
    start: tuple
    count: tuple
    step: tuple
    order: str
    since: int

    def snapshot(self):
        data = asdict(self)
        data["elapsed_ms"] = round((monotonic_ns() - data.pop("since")) / 1e6, 3)
        return data


class Activity:
    def __init__(self):
        self.serial = 0
        self.live = {}
        self.recent = deque(maxlen=256)
        self.admitted = Counter()
        self.failed = 0

    def begin(self, rev, action, w):
        self.serial += 1
        ticket = Ticket(
            self.serial,
            rev.epoch,
            rev.mode,
            action,
            w.volume,
            w.start,
            w.count,
            w.step,
            w.order,
            monotonic_ns(),
        )
        self.live[ticket.seq] = ticket
        self.admitted[rev.epoch] += 1
        return ticket

    def finish(self, ticket, ok, facts):
        row = self.live.pop(ticket.seq).snapshot()
        row.update(ok=ok, reading=facts)
        self.failed += int(not ok)
        self.recent.appendleft(row)

    def trim(self, oldest):
        pinned = {t.epoch for t in self.live.values()}
        for key in list(self.admitted):
            if key < oldest and key not in pinned:
                del self.admitted[key]

    def view(self):
        return dict(
            total=self.serial,
            failed=self.failed,
            active=[t.snapshot() for t in self.live.values()],
            admitted=dict(self.admitted),
            recent=list(self.recent)[:24],
        )

    def percentiles(self, epoch, action):
        rows = [
            row
            for row in self.recent
            if row["epoch"] == epoch and row["action"] == action
        ]
        times = sorted(row["elapsed_ms"] for row in rows if row["ok"])

        def percentile(q):
            return times[math.ceil(len(times) * q) - 1] if times else None

        return dict(
            epoch=epoch,
            action=action,
            samples=len(times),
            failures=len(rows) - len(times),
            p50=percentile(0.50),
            p95=percentile(0.95),
            p99=percentile(0.99),
            fetched=sum(r["reading"].get("fetched", 0) for r in rows if r["ok"]),
        )
