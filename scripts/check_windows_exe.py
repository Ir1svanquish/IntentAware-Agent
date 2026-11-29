"""Verify resources and the desktop demo in an extracted Windows package."""

from contextlib import closing, contextmanager
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time


def check_resources(executable: Path) -> None:
    bundle = executable.parent
    runtime = bundle / "_internal"
    source = Path(__file__).resolve().parents[1] / "src"
    prompts = sorted((source / "intentaware").glob("*/prompts/*.md"))
    if not prompts:
        raise RuntimeError("No prompts found in the source tree")

    expected = [
        bundle / "QUICKSTART.zh-CN.txt",
        bundle / "QUICKSTART.en.txt",
        runtime / "python311.dll",
        runtime / "PySide6" / "plugins" / "platforms" / "qwindows.dll",
        *(runtime / path.relative_to(source) for path in prompts),
    ]
    missing = [path.relative_to(bundle).as_posix() for path in expected if not path.is_file()]
    if missing:
        raise RuntimeError(f"Missing files in the portable package: {', '.join(missing)}")


def wait_for_classification(process: subprocess.Popen, database: Path) -> str:
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"IntentAware exited during startup with code {process.returncode}")
        if database.is_file():
            try:
                with closing(sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True)) as store:
                    events = [json.loads(payload) for (payload,) in store.execute("SELECT payload FROM events")]
                    if any(event["name"] == "activity_classified" for event in events):
                        (title,) = store.execute(
                            "SELECT title FROM goals JOIN active_goal ON goals.id = active_goal.goal_id"
                        ).fetchone()
                        return title
            except sqlite3.OperationalError:
                pass  # Startup may still be creating or writing the database.
        time.sleep(0.25)
    raise RuntimeError("The packaged desktop did not classify its simulated activity within 40 seconds")


@contextmanager
def run_executable(executable: Path, *args: str):
    windows = Path(os.environ["SystemRoot"])
    system32 = windows / "System32"
    env = {name: value for name, value in os.environ.items()
           if not name.upper().startswith(("PYTHON", "QT_", "INTENTAWARE_"))}
    env["PATH"] = os.pathsep.join(map(str, (system32, windows)))

    with TemporaryDirectory(prefix="intentaware-exe-") as folder:
        env["LOCALAPPDATA"] = folder
        command = [str(executable), *args]
        with subprocess.Popen(command, cwd=folder, env=env) as process:
            try:
                yield process, Path(folder)
            finally:
                if process.poll() is None:
                    subprocess.run(
                        [str(system32 / "taskkill.exe"), "/PID", str(process.pid), "/T", "/F"],
                        capture_output=True, check=False, timeout=10,
                    )
                    process.wait(timeout=10)


def check_demo(executable: Path, locale: str, expected_title: str) -> None:
    with run_executable(executable, "--demo", "--lang", locale) as (process, folder):
        database = folder / "IntentAware" / "demo" / "intentaware.sqlite3"
        title = wait_for_classification(process, database)
        if expected_title not in title or "IntentAware-Agent" not in title:
            raise RuntimeError(f"Unexpected {locale} demo task: {title!r}")
        print(f"{locale}: packaged app launched and classified the demo activity")


def wait_for_window(user32, process, *titles: str):
    deadline = time.monotonic() + 25.0
    while time.monotonic() < deadline and process.poll() is None:
        for title in titles:
            handle = user32.FindWindowW(None, title)
            if handle and user32.IsWindowVisible(handle):
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(handle, ctypes.byref(pid))
                if pid.value == process.pid:
                    return handle
        time.sleep(0.2)
    raise RuntimeError(f"Packaged application did not show: {titles!r}")


def check_indicator(executable: Path) -> None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.FindWindowW.argtypes = (wintypes.LPCWSTR, wintypes.LPCWSTR)
    user32.FindWindowW.restype = wintypes.HWND
    user32.IsWindowVisible.argtypes = (wintypes.HWND,)
    user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
    user32.ShowWindowAsync.argtypes = (wintypes.HWND, ctypes.c_int)
    user32.GetWindowLongPtrW.argtypes = (wintypes.HWND, ctypes.c_int)
    user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.GetWindowRect.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.RECT))
    with run_executable(executable) as (process, _):
        main = wait_for_window(user32, process, "IntentAware · 任务工作台", "IntentAware · Workbench")
        user32.ShowWindowAsync(main, 6)  # SW_MINIMIZE
        indicator = wait_for_window(user32, process, "IntentAware Focus Indicator")
        bounds = wintypes.RECT()
        topmost = user32.GetWindowLongPtrW(indicator, -20) & 0x8
        if (not topmost or not user32.GetWindowRect(indicator, ctypes.byref(bounds))
                or bounds.right - bounds.left >= 500 or bounds.bottom - bounds.top >= 150):
            raise RuntimeError("Focus indicator is not compact and topmost")
        print("Focus preview: minimizing the packaged app opened a compact, topmost window")


if __name__ == "__main__":
    exe = Path(sys.argv[1]).resolve(strict=True)
    check_resources(exe)
    check_demo(exe, "zh", "继续开发")
    check_demo(exe, "en", "Continue developing")
    check_indicator(exe)
