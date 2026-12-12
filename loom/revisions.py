import time
from collections import deque
from dataclasses import asdict, dataclass

from .spans import MODES
from .validation import Rejection, choice, number


@dataclass(frozen=True)
class Revision:
    epoch: int
    mode: str
    at: float
    origin: int | None


class Revisions:
    """所有调用方持有运行锁，比较和安装共用一次临界区。"""

    def __init__(self, instance):
        self.instance = instance
        self.items = deque([Revision(1, "exact", time.time(), None)], maxlen=32)

    @property
    def current(self):
        return self.items[-1]

    def change(self, body, restore):
        epoch = number(body.get("epoch"), 1, 2**63 - 1, "当前代")
        if body.get("instance") != self.instance or epoch != self.current.epoch:
            raise Rejection("实例或代次已变化，请刷新后核对", 409)
        origin = None
        if restore:
            origin = number(body.get("origin"), 1, 2**63 - 1, "历史代")
            previous = next((r for r in self.items if r.epoch == origin), None)
            if not previous:
                raise Rejection("找不到保留的历史代", 404)
            mode = previous.mode
        else:
            mode = choice(body.get("mode"), MODES, "档位")
        if mode == self.current.mode:
            raise Rejection("当前已使用此档位", 409)
        revision = Revision(epoch + 1, mode, time.time(), origin)
        self.items.append(revision)
        return asdict(revision)

    def history(self):
        return [asdict(item) for item in reversed(self.items)]
