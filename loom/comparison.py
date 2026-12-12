from .extraction import read_window
from .spans import MODES
from .validation import Rejection, choice


def compare(media, window, current, body):
    candidate = choice(body.get("mode"), MODES, "试读档位")
    if current == candidate:
        raise Rejection("请选择不同的试读档位", 409)
    base = read_window(media, window, current)
    trial = read_window(media, window, candidate)
    totals = {
        key: base.facts[key] + trial.facts[key] for key in ("fetched", "calls", "ms")
    }
    return totals, dict(
        base=base.facts, candidate=trial.facts, equal=base.raw == trial.raw
    )
