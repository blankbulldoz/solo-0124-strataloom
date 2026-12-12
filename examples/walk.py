import argparse
import json

from . import operations
from .session import temporary_service

OPERATIONS = {
    op.__name__: op
    for op in (
        operations.catalog,
        operations.ranges,
        operations.receipt,
        operations.plan,
        operations.preview,
        operations.raw,
        operations.locate,
        operations.distribution,
        operations.compare,
        operations.switch,
        operations.restore,
        operations.state,
        operations.latency,
    )
}


def main():
    parser = argparse.ArgumentParser(description="在临时实例上执行一次切片操作")
    parser.add_argument("action", choices=OPERATIONS)
    args = parser.parse_args()
    with temporary_service() as client:
        print(json.dumps(OPERATIONS[args.action](client), ensure_ascii=False))


if __name__ == "__main__":
    main()
