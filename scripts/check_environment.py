"""Report whether this computer is ready for the project."""

import importlib
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find_webots() -> Path | None:
    candidates = [
        os.environ.get("WEBOTS_HOME"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Webots",
        r"C:\Program Files\Webots",
        "/usr/local/webots",
        "/Applications/Webots.app",
    ]
    return next((Path(c) for c in candidates if c and Path(c).is_dir()), None)


def main() -> int:
    failures = 0

    def report(ok: bool, name: str, detail: str) -> None:
        nonlocal failures
        failures += not ok
        print(f"[{'ok' if ok else 'MISSING':^7}] {name:<16} {detail}")

    report(sys.version_info >= (3, 12), "Python 3.12+", sys.version.split()[0])
    report(sys.prefix != sys.base_prefix, "virtual env", sys.prefix)
    for module in ("cv2", "numpy", "matplotlib", "yaml", "pytest", "autonomous_robot"):
        try:
            loaded = importlib.import_module(module)
            report(True, module, getattr(loaded, "__version__", "installed"))
        except ImportError as error:
            report(False, module, str(error))
    report(shutil.which("git") is not None, "git", shutil.which("git") or "not on PATH")
    webots = find_webots()
    report(webots is not None, "Webots", str(webots or "https://cyberbotics.com"))
    ini = ROOT / "simulation" / "controllers" / "rover" / "runtime.ini"
    hint = "configured" if ini.exists() else "run scripts/configure_webots.py"
    report(ini.exists(), "Webots Python", hint)

    print("\nReady." if not failures else f"\n{failures} item(s) need attention.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
