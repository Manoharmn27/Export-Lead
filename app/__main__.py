"""Ready-to-use launcher for Invictus Gate p3.0.

    python -m app
    python -m app --no-browser
"""

from __future__ import annotations

import argparse
import pathlib
import threading
import webbrowser

from .api import DEFAULT_DB, DEFAULT_WORM, serve
from .keyring import generate, save


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app", description="Start Invictus Gate p3.0")
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--keyring", default="keys/keyring.json")
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--worm", default=str(DEFAULT_WORM))
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)

    kr = pathlib.Path(args.keyring)
    if not kr.exists():
        save(generate(), kr)
        print(f"initialized keyring at {kr}")

    if not args.no_browser:
        browser_host = "127.0.0.1" if args.host in ("0.0.0.0", "") else args.host
        url = f"http://{browser_host}:{args.port}/app/gate.html"
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    serve(
        args.port,
        args.host,
        str(kr),
        db_path=pathlib.Path(args.db),
        worm_dir=pathlib.Path(args.worm),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
