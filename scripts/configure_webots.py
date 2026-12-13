"""Make Webots run the project's controllers with the current Python environment.

Webots R2025a crashes when runtime.ini holds a relative interpreter path, so each
computer writes its own file with an absolute one.
"""

import sys
from pathlib import Path

CONTROLLERS = Path(__file__).resolve().parents[1] / "simulation" / "controllers"


def main() -> None:
    if sys.prefix == sys.base_prefix:
        sys.exit("Run this with the project's virtual environment, not the system Python.")
    python = Path(sys.executable).as_posix()
    for folder in sorted(p for p in CONTROLLERS.iterdir() if p.is_dir()):
        (folder / "runtime.ini").write_text(f"[python]\nCOMMAND = {python}\n", encoding="utf-8")
        print(f"{folder.name}: {python}")


if __name__ == "__main__":
    main()
