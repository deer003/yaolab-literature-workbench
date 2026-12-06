"""Silent Windows launcher for YAO LAB Literature Workbench.

Ensures the local server on 127.0.0.1:8765 is running (starting it detached
with no console window if needed), then opens the workbench in the browser.
"""

from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
BASE_URL = f"http://{HOST}:{PORT}"
HEALTH_URL = f"{BASE_URL}/api/health"
REPO_ROOT = Path(__file__).resolve().parent
SERVER_SCRIPT = REPO_ROOT / "server.py"


def is_server_alive() -> bool:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=1.0) as resp:
            return resp.status == 200
    except Exception:
        return False


def start_server_detached() -> None:
    exe = Path(sys.executable)
    pythonw = exe.with_name("pythonw.exe")
    runner = str(pythonw if pythonw.exists() else exe)
    creationflags = 0
    if sys.platform == "win32":
        creationflags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        )
    subprocess.Popen(
        [runner, str(SERVER_SCRIPT), "--port", str(PORT)],
        cwd=str(REPO_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        creationflags=creationflags,
    )


def main() -> int:
    if not is_server_alive():
        start_server_detached()
        deadline = time.time() + 5.0
        while time.time() < deadline:
            if is_server_alive():
                break
            time.sleep(0.2)
    webbrowser.open(f"{BASE_URL}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
