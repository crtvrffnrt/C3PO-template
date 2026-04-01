from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.engine import run_engine


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default=None)
    parser.add_argument("--input", default="")
    parser.add_argument("--config", default=str(ROOT / "config" / "project.yaml"))
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args(argv)
    result = run_engine(
        mode=args.mode,
        user_input=args.input,
        config_path=Path(args.config),
        debug=args.debug,
    )
    print(result["final_summary"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
