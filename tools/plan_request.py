#!/usr/bin/env python3
"""Resolve a checked-in render request or an explicit workflow input."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, default=Path("render_request.json"))
    parser.add_argument("--override", default="")
    args = parser.parse_args()
    request = json.loads(args.request.read_text(encoding="utf-8"))
    mode = args.override or request.get("mode")
    if mode not in {"proof", "full"}:
        raise SystemExit("render_request.json mode must be proof or full")
    result = {"mode": mode, "frame_count": 2999, "fps": 60,
              "ranges": [[0, 750], [750, 1500], [1500, 2250], [2250, 2999]]}
    if os.environ.get("GITHUB_OUTPUT"):
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
            output.write(f"mode={mode}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
