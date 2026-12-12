import json
from dataclasses import dataclass, field


@dataclass
class Response:
    data: bytes
    mime: str
    headers: dict = field(default_factory=dict)
    status: int = 200

    @classmethod
    def json(cls, content, status=200):
        payload = json.dumps(
            content, ensure_ascii=False, separators=(",", ":")
        ).encode()
        return cls(payload, "application/json; charset=utf-8", status=status)

    @classmethod
    def binary(cls, result, ticket, instance):
        facts = dict(
            result.facts, epoch=ticket.epoch, seq=ticket.seq, instance=instance
        )
        headers = {"X-Loom-" + k.title(): str(v) for k, v in facts.items()}
        headers["Content-Disposition"] = (
            f'attachment; filename="strataloom-{instance[:8]}-{ticket.seq}.u16"'
        )
        return cls(result.raw, "application/octet-stream", headers)
