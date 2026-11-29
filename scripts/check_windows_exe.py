"""Verify resources and the desktop demo in an extracted Windows package."""

from contextlib import closing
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


def check_demo(executable: Path, locale: str, expected_title: str) -> None:
    windows = Path(os.environ["SystemRoot"])
    system32 = windows / "System32"
    env = {name: value for name, value in os.environ.items()
           if not name.upper().startswith(("PYTHON", "QT_", "INTENTAWARE_"))}
    env["PATH"] = os.pathsep.join(map(str, (system32, windows)))

    with TemporaryDirectory(prefix="intentaware-exe-") as folder:
        database = Path(folder) / "demo" / "intentaware.sqlite3"
        command = [str(executable), "--demo", "--lang", locale, "--data-dir", str(database.parent)]
        with subprocess.Popen(command, cwd=folder, env=env) as process:
            try:
                title = wait_for_classification(process, database)
                if expected_title not in title or "IntentAware-Agent" not in title:
                    raise RuntimeError(f"Unexpected {locale} demo task: {title!r}")
                print(f"{locale}: packaged app launched and classified the demo activity")
            finally:
                if process.poll() is None:
                    subprocess.run(
                        [str(system32 / "taskkill.exe"), "/PID", str(process.pid), "/T", "/F"],
                        capture_output=True, check=False, timeout=10,
                    )
                    process.wait(timeout=10)


if __name__ == "__main__":
    exe = Path(sys.argv[1]).resolve(strict=True)
    check_resources(exe)
    check_demo(exe, "zh", "继续开发")
    check_demo(exe, "en", "Continue developing")
