"""Exercise the real desktop startup in separate processes."""

from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

import pytest


_STARTUP = """
import sys
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox
from intentaware.__main__ import main
from intentaware.ui.window import MainWindow

ready, release, *args = sys.argv[1:]
show_window = MainWindow.show

def show(self):
    show_window(self)
    if not ready:
        QTimer.singleShot(0, self.close)
        return
    Path(ready).touch()

    def close_on_release():
        if Path(release).exists():
            self.close()
        else:
            QTimer.singleShot(50, close_on_release)

    close_on_release()

def print_dialog(parent, title, text):
    print(text, flush=True)
    return QMessageBox.StandardButton.Ok

MainWindow.show = show
QMessageBox.warning = print_dialog
QMessageBox.critical = print_dialog
sys.exit(main(args))
"""


@pytest.mark.skipif(sys.platform != "win32", reason="Windows desktop entry point")
@pytest.mark.parametrize("options, condition, experiments, focus", [
    ([], "D", False, True),
    (["--condition", "D"], "D", True, True),
    (["--condition", "G"], "G", True, True),
    (["--demo"], "D", True, False),
    (["--manual"], "D", False, False),
])
def test_windows_launcher_modes(tmp_path, options, condition, experiments, focus):
    root = Path(__file__).resolve().parents[1]
    probe = """
import json, runpy, sys
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication
from intentaware.ui.vision_preview import VisionPreview
from intentaware.ui.window import MainWindow, SETTINGS

def inspect_window(app):
    window = next(w for w in app.topLevelWidgets() if isinstance(w, MainWindow))
    assert window.language_combo.currentData() == "en"
    panel = next((w for w in app.topLevelWidgets() if isinstance(w, VisionPreview)), None)
    study = window.experiment_nav is not None
    assert window.pages.count() == len(window.nav_buttons) == 4 + int(study)
    if study:
        window.experiment_nav.click()
        assert window.condition_combo.isVisible()
    if panel is not None:
        assert panel.navigation.count() == window.pages.count() + 1
        window.showMinimized()
        app.processEvents()
        assert panel.indicator.isVisible() and not panel.auto
        panel._open_model_settings()
        assert window.pages.currentIndex() == SETTINGS
        panel._restore()
        assert not panel.indicator.isVisible()
    print(json.dumps([window.session.condition.value, study, panel is not None]))
    window.close()
    return 0

QSettings.value = lambda self, key, default, **kwargs: default
QApplication.exec = inspect_window
runpy.run_path("scripts/windows_entry.py", run_name="__main__")
"""
    env = {**os.environ, "PYTHONPATH": str(root / "src"), "QT_QPA_PLATFORM": "offscreen"}
    run = subprocess.run(
        [sys.executable, "-c", probe, "--data-dir", str(tmp_path), *options],
        cwd=root, env=env, capture_output=True, timeout=20,
    )
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout) == [condition, experiments, focus]


@pytest.mark.parametrize("shutdown", ["normal", "forced"])
def test_desktop_rejects_concurrent_use_of_the_same_data_directory(tmp_path, shutdown):
    source = Path(__file__).resolve().parents[1] / "src"
    env = {**os.environ, "PYTHONPATH": str(source), "QT_QPA_PLATFORM": "offscreen", "PYTHONIOENCODING": "utf-8"}
    shared = tmp_path / "shared"
    ready = tmp_path / "ready"
    release = tmp_path / "release"

    def command(path, *, holding=False, language="en"):
        return [
            sys.executable, "-c", _STARTUP, str(ready) if holding else "",
            str(release) if holding else "", "--manual", "--lang", language, "--data-dir", str(path),
        ]

    first = subprocess.Popen(command(shared, holding=True), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + 10
        while not ready.exists() and first.poll() is None and time.monotonic() < deadline:
            time.sleep(0.05)
        assert ready.exists(), "The first desktop window did not start"
        another = subprocess.run(command(tmp_path / "separate"), env=env, capture_output=True, timeout=15)
        assert another.returncode == 0, another.stderr

        for path, language, message in ((shared, "en", "already open"), (shared / ".." / shared.name, "zh", "已在另一个")):
            duplicate = subprocess.run(command(path, language=language), env=env, capture_output=True, timeout=15)
            assert duplicate.returncode == 1, duplicate
            assert message in duplicate.stdout.decode("utf-8")
        with closing(sqlite3.connect(shared / "intentaware.sqlite3")) as database:
            started = database.execute("SELECT COUNT(*) FROM events WHERE payload LIKE '%session_started%'").fetchone()[0]
        assert started == 1

        if shutdown == "forced":
            first.kill()
        else:
            release.touch()
        first.wait(timeout=10)
        if shutdown == "normal":
            assert first.returncode == 0

        reopened = subprocess.run(command(shared), env=env, capture_output=True, timeout=15)
        assert reopened.returncode == 0, reopened
    finally:
        if first.poll() is None:
            first.kill()
        first.communicate(timeout=10)
