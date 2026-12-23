"""Command line entry point.

Usage (run from the project folder):
  python -m agent.run opportunities [--refresh]
  python -m agent.run buyers [--refresh]
  python -m agent.run pack
  python -m agent.run shortlist
  python -m agent.run all [--refresh]
"""

from __future__ import annotations

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description="Trade opportunity and buyer-finding agent")
    parser.add_argument("command", choices=["opportunities", "buyers", "pack", "shortlist", "all"])
    parser.add_argument("--refresh", action="store_true", help="ignore cached data and fetch again")
    args = parser.parse_args()

    if args.command in ("opportunities", "all"):
        from .opportunities import run_opportunities
        run_opportunities(refresh=args.refresh)
    if args.command in ("buyers", "all"):
        from .buyers import run_buyers
        run_buyers(refresh=args.refresh)
    if args.command in ("pack", "all"):
        from .pack import run_pack
        run_pack()
    if args.command == "shortlist":
        from .shortlist import run_shortlist
        run_shortlist()


if __name__ == "__main__":
    main()
