import argparse
import json

from .client import Client
from .envelope import timeline
from .traffic import crossing, overview, run_flow


def bounded(n):
    n = int(n)
    if not 1 <= n <= 500:
        raise argparse.ArgumentTypeError("次数应在 1 至 500 之间")
    return n


def main():
    parser = argparse.ArgumentParser(description="回放合成窗口并输出逐次读数")
    parser.add_argument("--url", default="http://127.0.0.1:8764")
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=2)
    parser.add_argument("--repeat", type=bounded, default=12)
    parser.add_argument(
        "--cases", nargs="+", default=["sheet", "comb", "wall", "needle"]
    )
    parser.add_argument("--cross", action="store_true", help="在厚片在途时切换当前档位")
    parser.add_argument("--mode", choices=["exact", "row", "wide"])
    parser.add_argument("--volume", choices=["first", "second"], default="first")
    parser.add_argument("--order", default="zyx")
    args = parser.parse_args()
    client = Client(args.url)
    catalog = client.post("catalog")
    specs = catalog["presets"]
    if args.order not in catalog["orders"]:
        parser.error("轴序不正确")
    if any(name not in specs for name in args.cases):
        parser.error("未知窗口")
    for item in specs.values():
        item.update(volume=args.volume, order=args.order)
    if args.mode:
        snapshot = client.post("state")
        now = snapshot["current"]
        if now["mode"] != args.mode:
            client.post(
                "switch",
                instance=snapshot["instance"],
                epoch=now["epoch"],
                mode=args.mode,
            )
    if args.cross:
        result = crossing(client, specs)
    else:
        tasks = [(name, specs[name]) for name in args.cases] * args.repeat
        rows = run_flow(client, tasks, args.workers)
        result = dict(summary=overview(rows), records=rows)
    result["timeline"] = timeline(result["records"])
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
