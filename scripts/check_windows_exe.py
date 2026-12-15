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
        bundle / "LICENSE",
        bundle / "THIRD-PARTY.md",
        *(bundle / "licenses" / name for name in (
            "LGPL-3.0-only.txt", "GPL-3.0-only.txt", "Python.txt", "PyInstaller.txt", "versions.txt",
        )),
        runtime / "python311.dll",
        runtime / "PySide6" / "plugins" / "platforms" / "qwindows.dll",
        runtime / "intentaware" / "ui" / "assets" / "intentaware.ico",
        runtime / "intentaware" / "ui" / "assets" / "checkmark.svg",
        runtime / "intentaware" / "ui" / "assets" / "chevron-down.svg",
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
def run_executable(executable: Path, *args: str, saved_language: str | None = None):
    windows = Path(os.environ["SystemRoot"])
    system32 = windows / "System32"
    env = {name: value for name, value in os.environ.items()
           if not name.upper().startswith(("PYTHON", "QT_", "INTENTAWARE_"))}
    env["PATH"] = os.pathsep.join(map(str, (system32, windows)))

    with TemporaryDirectory(prefix="intentaware-exe-") as folder:
        env["LOCALAPPDATA"] = folder
        if saved_language is not None:
            database = Path(folder) / "IntentAware" / "intentaware.sqlite3"
            database.parent.mkdir()
            with closing(sqlite3.connect(database)) as store:
                store.execute("CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
                store.execute("INSERT INTO settings VALUES ('language', ?)", (json.dumps(saved_language),))
                store.commit()
        command = [str(executable), *args]
        process = subprocess.Popen(command, cwd=folder, env=env)
        try:
            yield process, Path(folder)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=10)


def check_demo(executable: Path, locale: str, expected_title: str) -> None:
    with run_executable(executable, "--demo", "--lang", locale) as (process, folder):
        database = folder / "IntentAware" / "demo" / "intentaware.sqlite3"
        title = wait_for_classification(process, database)
        if expected_title not in title or "IntentAware-Agent" not in title:
            raise RuntimeError(f"Unexpected {locale} demo task: {title!r}")
        print(f"{locale}: packaged app launched and classified the demo activity")


def wait_for_window(user32, process, *titles: str):
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows.argtypes = (callback_type, wintypes.LPARAM)
    match = None

    @callback_type
    def look_for_title(handle, _):
        nonlocal match
        if user32.IsWindowVisible(handle):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(handle, ctypes.byref(pid))
            if pid.value == process.pid:
                title = ctypes.create_unicode_buffer(200)
                user32.GetWindowTextW(handle, title, len(title))
                if title.value in titles:
                    match = handle
                    return False
        return True

    deadline = time.monotonic() + 25.0
    while time.monotonic() < deadline and process.poll() is None:
        user32.EnumWindows(look_for_title, 0)
        if match is not None:
            return match
        time.sleep(0.2)
    raise RuntimeError(f"Packaged application did not show: {titles!r}")


def check_indicator(executable: Path, locale: str | None = None) -> None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetWindowTextW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
    user32.IsWindowVisible.argtypes = (wintypes.HWND,)
    user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
    user32.ShowWindowAsync.argtypes = (wintypes.HWND, ctypes.c_int)
    user32.GetWindowLongPtrW.argtypes = (wintypes.HWND, ctypes.c_int)
    user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.GetWindowRect.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.RECT))
    user32.PostMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    with run_executable(executable, saved_language=locale) as (process, _):
        main_titles = ("IntentAware · 任务工作台", "IntentAware · Workbench")
        indicator_titles = ("专注指示灯", "Focus signal")
        panel_titles = ("专注悬浮窗", "Focus indicator")
        locale_index = {"zh": 0, "en": 1}.get(locale)
        if locale_index is not None:
            main_titles = (main_titles[locale_index],)
            indicator_titles = (indicator_titles[locale_index],)
            panel_titles = (panel_titles[locale_index],)
        main = wait_for_window(user32, process, *main_titles)
        user32.ShowWindowAsync(main, 6)  # SW_MINIMIZE
        indicator = wait_for_window(user32, process, *indicator_titles)
        bounds = wintypes.RECT()
        topmost = user32.GetWindowLongPtrW(indicator, -20) & 0x8
        if (not topmost or not user32.GetWindowRect(indicator, ctypes.byref(bounds))
                or bounds.right - bounds.left >= 500 or bounds.bottom - bounds.top >= 150):
            raise RuntimeError("Focus indicator is not compact and topmost")
        width, height = bounds.right - bounds.left, bounds.bottom - bounds.top
        point = (width // 2) | ((height // 2) << 16)
        if locale is None:
            # Drag left inside the client area using the native message path.
            target = (width // 5) | ((height // 2) << 16)
            user32.PostMessageW(indicator, 0x0201, 1, point)
            user32.PostMessageW(indicator, 0x0200, 1, target)  # WM_MOUSEMOVE
            until = time.monotonic() + 3
            position = wintypes.RECT()
            while time.monotonic() < until:
                if user32.GetWindowRect(indicator, ctypes.byref(position)) and position.left < bounds.left - 15:
                    break
                time.sleep(0.05)
            else:
                raise RuntimeError("Focus indicator did not move with the pointer")
            user32.PostMessageW(indicator, 0x0202, 0, point)
        user32.PostMessageW(indicator, 0x0201, 1, point)  # WM_LBUTTONDOWN
        user32.PostMessageW(indicator, 0x0202, 0, point)  # WM_LBUTTONUP
        wait_for_window(user32, process, *panel_titles)
        user32.PostMessageW(main, 0x0010, 0, 0)  # WM_CLOSE
        if process.wait(timeout=10) != 0:
            raise RuntimeError("Focus preview did not exit normally")
        print(f"{locale or 'default'} focus preview: compact topmost signal, expand and graceful exit")


if __name__ == "__main__":
    exe = Path(sys.argv[1]).resolve(strict=True)
    check_resources(exe)
    check_demo(exe, "zh", "继续开发")
    check_demo(exe, "en", "Continue developing")
    check_indicator(exe)
    check_indicator(exe, "zh")
    check_indicator(exe, "en")
