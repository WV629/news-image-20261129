"""Move the finished poster into the grading output directory.

The sandbox that grades this entry has no network access and no
Pillow, so the poster is drawn ahead of time by generate.py. This
entrypoint only copies the finished PNG to wherever the harness
expects it.
"""
import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    src = here / "entry.png"
    if not src.is_file():
        raise SystemExit("entry.png missing: run python3 generate.py first")
    shutil.copyfile(src, out / "entry.png")


if __name__ == "__main__":
    main()
