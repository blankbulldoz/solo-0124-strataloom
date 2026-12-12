import itertools
import math
from dataclasses import dataclass

from .validation import Rejection, choice, number, triple

SHAPE = (64, 256, 512)
AXES = "zyx"
ORDERS = ["".join(p) for p in itertools.permutations(AXES)]


def address(z, y, x):
    return ((z * SHAPE[1] + y) * SHAPE[2] + x) * 2


@dataclass(frozen=True)
class Window:
    volume: str
    start: tuple
    count: tuple
    step: tuple
    order: str

    @classmethod
    def decode(cls, body):
        result = cls(
            choice(body.get("volume"), ("first", "second"), "采样体"),
            triple(body, "start", 0, 511, "起点"),
            triple(body, "count", 1, 512, "点数"),
            triple(body, "step", 1, 512, "步距"),
            choice(body.get("order", "zyx"), ORDERS, "轴序"),
        )
        for name, last, size in zip("层行列", result.last, SHAPE):
            if last >= size:
                raise Rejection(f"{name}末点 {last} 超出上界 {size - 1}")
        if result.size > 262144:
            raise Rejection("窗口超过 262144 点")
        return result

    @property
    def last(self):
        return tuple(
            a + (n - 1) * s for a, n, s in zip(self.start, self.count, self.step)
        )

    @property
    def size(self):
        return math.prod(self.count)

    @property
    def shape(self):
        return tuple(self.count[AXES.index(k)] for k in self.order)

    def coordinate(self, index):
        number(index, 0, self.size - 1, "输出序号")
        point = list(self.start)
        for axis in reversed(self.order):
            i = AXES.index(axis)
            index, digit = divmod(index, self.count[i])
            point[i] += digit * self.step[i]
        return tuple(point)

    def rows(self):
        for z in range(self.start[0], self.last[0] + 1, self.step[0]):
            for y in range(self.start[1], self.last[1] + 1, self.step[1]):
                yield address(z, y, self.start[2])
