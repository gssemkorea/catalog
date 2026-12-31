"""freeze -> inline -> pytest, in one go (the same order as .github/workflows/pages.yml).

    python tools/release.py [--skip-tests]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import config  # noqa: E402


def run(*cmd: str) -> None:
    print("+", " ".join(cmd))
    subprocess.run([sys.executable, *cmd], check=True, cwd=config.ROOT)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skip-tests", action="store_true")
    args = ap.parse_args()
    run("tools/freeze.py")
    run("tools/inline.py")
    if not args.skip_tests:
        run("-m", "pytest", "-q")


if __name__ == "__main__":
    main()
