"""MossScout CLI.

  python -m mossscout --sample                 # demo memo, no key needed
  python -m mossscout <ticker-or-address>      # live memo (EN)
  python -m mossscout <ticker> --lang id       # live memo (Bahasa Indonesia)
  python -m mossscout <ticker> --lang both --json
  python -m mossscout --serve 8000             # web UI
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from . import agent, memo


def _load_dotenv(path: str = ".env") -> None:
    """Minimal .env loader (KEY=value lines); real env vars win."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mossscout", description=__doc__)
    parser.add_argument("query", nargs="?", help="Solana token ticker or mint address")
    parser.add_argument("--lang", choices=["en", "id", "both"], default="en")
    parser.add_argument("--sample", action="store_true",
                        help="render the labelled SAMPLE memo (no API key needed)")
    parser.add_argument("--json", action="store_true", help="also print the raw report JSON")
    parser.add_argument("--serve", type=int, metavar="PORT", help="start the web UI")
    args = parser.parse_args(argv)
    _load_dotenv()

    if args.serve:
        from .web import serve
        serve(args.serve)
        return 0
    if args.sample:
        report = agent.sample_report()
    elif args.query:
        if not os.environ.get("COINGECKO_API_KEY"):
            print("COINGECKO_API_KEY is not set — copy .env.example to .env and add "
                  "your key, or try --sample.", file=sys.stderr)
            return 2
        try:
            report = agent.scout(args.query)
        except Exception as exc:  # surface the real failure, never fake a memo
            print(f"MossScout failed: {exc}", file=sys.stderr)
            return 1
    else:
        parser.print_help()
        return 2

    langs = ["en", "id"] if args.lang == "both" else [args.lang]
    for lang in langs:
        print(memo.render(report, lang))
    if args.json:
        print(json.dumps(report, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
