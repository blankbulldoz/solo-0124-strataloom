from threading import Lock
from time import monotonic
from uuid import uuid4

from .activity import Activity
from .process import resources
from .revisions import Revisions
from .validation import choice, number


class Runtime:
    def __init__(self):
        self.lock = Lock()
        self.instance = uuid4().hex
        self.boot = monotonic()
        self.revisions = Revisions(self.instance)
        self.log = Activity()

    def change(self, body, restore=False):
        with self.lock:
            record = self.revisions.change(body, restore)
            self.log.trim(self.revisions.items[0].epoch)
            return dict(
                instance=self.instance,
                **record,
                active=[t.seq for t in self.log.live.values()],
            )

    def begin(self, action, w):
        with self.lock:
            return self.log.begin(self.revisions.current, action, w)

    def finish(self, ticket, ok, facts):
        with self.lock:
            self.log.finish(ticket, ok, facts)
            self.log.trim(self.revisions.items[0].epoch)

    def snapshot(self):
        proc = resources()
        with self.lock:
            versions = self.revisions.history()
            return dict(
                instance=self.instance,
                uptime=round(monotonic() - self.boot, 3),
                current=versions[0],
                history=versions,
                process=proc,
                **self.log.view(),
            )

    def latency(self, body, actions):
        with self.lock:
            epoch = number(
                body.get("epoch", self.revisions.current.epoch),
                1,
                self.revisions.current.epoch,
                "代次",
            )
            return self.log.percentiles(
                epoch, choice(body.get("action", "raw"), actions, "操作")
            )
