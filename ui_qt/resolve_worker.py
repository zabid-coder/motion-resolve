"""
Non-blocking background worker for DaVinci Resolve diagnostics (port conflicts & process checks).
Uses a lightweight daemon Python thread emitting a queued Qt signal so subprocesses never block
the GUI thread AND window destruction/GC can never abort with 'QThread: Destroyed while running'.
"""

import platform
import subprocess
import threading
from PyQt6.QtCore import QObject, pyqtSignal


def detect_resolve_port_conflict():
    """macOS/Linux: check if another app stole Resolve's 127.0.0.1 scripting port."""
    if platform.system() == "Windows":
        return None
    try:
        pid = subprocess.run(["pgrep", "-x", "Resolve"], capture_output=True, text=True, timeout=2).stdout.split()
        if not pid:
            return None
        out = subprocess.run(
            ["lsof", "-nP", "-a", "-p", pid[0], "-iTCP", "-sTCP:LISTEN"],
            capture_output=True,
            text=True,
            timeout=3,
        ).stdout
        ports = {line.split()[8].rsplit(":", 1)[-1] for line in out.splitlines()[1:] if len(line.split()) > 8}
        for port in ports:
            out = subprocess.run(
                ["lsof", "-nP", f"-iTCP@127.0.0.1:{port}", "-sTCP:LISTEN"],
                capture_output=True,
                text=True,
                timeout=3,
            ).stdout
            for line in out.splitlines()[1:]:
                cols = line.split()
                if cols and cols[0] not in ("Resolve", "fuscript"):
                    return (port, cols[0])
    except Exception:
        return None
    return None


def detect_resolve_process_running() -> bool:
    """Return True if the DaVinci Resolve binary is currently running."""
    try:
        if platform.system() == "Windows":
            extra = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)}
            out = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq Resolve.exe"],
                capture_output=True,
                text=True,
                timeout=2,
                **extra,
            ).stdout
            return "Resolve.exe" in out
        return subprocess.run(["pgrep", "-x", "Resolve"], capture_output=True, timeout=2).returncode == 0
    except Exception:
        return False


def build_disconnected_status_message() -> str:
    conflict = detect_resolve_port_conflict()
    if conflict:
        return (
            f"Resolve's scripting port {conflict[0]} is taken by '{conflict[1]}'. "
            f"Quit and reopen {conflict[1]} — Motion Resolve reconnects automatically."
        )
    if detect_resolve_process_running():
        return (
            "Resolve is open but refuses scripts: Preferences > System > General > "
            "External scripting using = Local (needs DaVinci Resolve Studio), then restart Resolve."
        )
    return "DaVinci Resolve is not running. Running in preview mode."


class ResolveDiagnosticsWorker(QObject):
    """Runs slow OS process/port diagnostics on a daemon thread and emits queued Qt signals."""

    diagnosticsReady = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = False
        self._closed = False
        self._lock = threading.Lock()

    def stop(self):
        with self._lock:
            self._closed = True

    def trigger_async(self):
        with self._lock:
            if self._running or self._closed:
                return
            self._running = True

        def _worker():
            try:
                msg = build_disconnected_status_message()
            except Exception:
                msg = "DaVinci Resolve is not running. Running in preview mode."
            with self._lock:
                self._running = False
                if self._closed:
                    return
            try:
                self.diagnosticsReady.emit(msg)
            except RuntimeError:
                pass

        t = threading.Thread(target=_worker, name="resolve-diagnostics", daemon=True)
        t.start()
