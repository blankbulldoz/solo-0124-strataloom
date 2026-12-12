from pathlib import Path

from .response import Response
from .validation import Rejection

WEB = Path(__file__).resolve().parent.parent / "web"
TYPES = {
    ".html": "text/html",
    ".css": "text/css",
    ".js": "text/javascript",
    ".svg": "image/svg+xml",
}


def load_assets():
    assets = {}
    for item in WEB.iterdir():
        if item.suffix in TYPES and item.is_file():
            path = "/" if item.name == "index.html" else "/" + item.name
            assets[path] = Response(
                item.read_bytes(), TYPES[item.suffix] + "; charset=utf-8"
            )
    return assets


def get_asset(assets, path):
    if path not in assets:
        raise Rejection("找不到页面", 404)
    return assets[path]
