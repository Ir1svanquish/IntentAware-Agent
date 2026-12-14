"""A quiet desktop palette with native CJK fonts and visible focus states."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFontDatabase, QPalette
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from intentaware.contracts import ActivityLabel
from intentaware.localization import get_language


APPEARANCE_SETTING = "appearance"
CHECKMARK = (Path(__file__).with_name("assets") / "checkmark.svg").as_posix()
CHEVRON = (Path(__file__).with_name("assets") / "chevron-down.svg").as_posix()
LIGHT = {
    "canvas": "#F3F6F3", "surface": "#FFFFFF", "sidebar": "#182823",
    "sidebar_hover": "#233B33", "sidebar_selected": "#2D4B40",
    "sidebar_text": "#D4E4DB", "sidebar_label": "#A4BCB0", "sidebar_focus": "#94D8BA",
    "text": "#203029", "muted": "#53665C", "border": "#DCE5DF",
    "input_border": "#AFBEB5", "accent": "#176B54",
    "accent_light": "#E7F2EA", "positive": "#277364", "positive_light": "#EDF7F3",
    "warning": "#845C23", "warning_light": "#FBF4E7", "error": "#A1394A", "error_light": "#FCECEF",
    "body": "#3D5046", "badge": "#EAF0EB", "next_bg": "#EDF2EE",
    "disabled_bg": "#EDF1EE", "disabled_text": "#58665E",
    "hover": "#F1F7F2", "pressed": "#E3EEE6", "scroll": "#BDCFC4",
    "primary": "#176B54", "primary_hover": "#135942", "primary_pressed": "#104836",
    "focus_button": "#147255", "focus_hover": "#0D5A43", "focus_border": "#319675",
    "mode_track": "#E8EFEB", "mode_selected": "#FFFFFF", "mode_edge": "#CFDDD3",
}
DARK = LIGHT | {
    "canvas": "#19221E", "surface": "#222C27", "sidebar": "#121E1A",
    "sidebar_hover": "#20332B", "sidebar_selected": "#294239",
    "text": "#EDF5EF", "muted": "#B2C5B9", "body": "#CBDBD1", "border": "#34483E",
    "input_border": "#536D60", "badge": "#2C3B34", "next_bg": "#293831",
    "accent": "#9AD8BA", "accent_light": "#2A4136", "positive": "#99E1BD",
    "positive_light": "#223D34", "warning": "#F2D18B", "warning_light": "#3D3422",
    "error": "#FFAAA9", "error_light": "#48262C",
    "disabled_bg": "#28362F", "disabled_text": "#A6BAAE", "hover": "#2D4036",
    "pressed": "#3A5144", "scroll": "#5C7668",
    "primary": "#20644C", "primary_hover": "#277457", "primary_pressed": "#194D3C",
    "focus_button": "#17684F", "focus_hover": "#1B775B", "focus_border": "#71D4A9",
    "mode_track": "#23312A", "mode_selected": "#35443F", "mode_edge": "#495C54",
}


def apply_application_appearance(appearance: str) -> None:
    app = QApplication.instance()
    colors = DARK if appearance == "dark" else LIGHT
    app.styleHints().setColorScheme(Qt.ColorScheme.Dark if appearance == "dark" else Qt.ColorScheme.Light)
    palette = QPalette(app.palette())
    for role, key in {
        "Window": "canvas", "WindowText": "text", "Base": "surface", "AlternateBase": "next_bg",
        "Text": "text", "Button": "surface", "ButtonText": "text", "Highlight": "accent_light",
        "HighlightedText": "text", "PlaceholderText": "muted", "ToolTipBase": "surface",
        "ToolTipText": "text", "Link": "accent", "LinkVisited": "accent",
    }.items():
        palette.setColor(getattr(QPalette.ColorRole, role), QColor(colors[key]))
    for role in (QPalette.ColorRole.Text, QPalette.ColorRole.WindowText, QPalette.ColorRole.ButtonText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor(colors["disabled_text"]))
    app.setPalette(palette)


def set_activity_text(widget: QLabel, text: str, label: ActivityLabel | None = None) -> None:
    widget.setText(text)
    state = label.value if label else ""
    if widget.property("activity") != state:
        widget.setProperty("activity", state)
        widget.style().unpolish(widget)
        widget.style().polish(widget)


def apply_theme(window: QWidget, appearance: str) -> None:
    font = window.font()
    available = set(QFontDatabase.families())
    fonts = ("Microsoft YaHei UI", "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei")
    if get_language() == "en":
        fonts = ("Segoe UI", "Noto Sans", *fonts)
    for family in fonts:
        if family in available:
            font.setFamily(family)
            break
    font.setPointSize(10)
    window.setFont(font)
    window.setStyleSheet("""
        QWidget { color: %(text)s; }
        QMainWindow, QDialog, QWidget#workbench, QWidget#canvas, QScrollArea, QStackedWidget {
            background: %(canvas)s;
        }
        QScrollArea { border: none; }
        QFrame#sidebar { background: %(sidebar)s; border: none; }
        QLabel#brand { color: #F1F8F4; font-size: 19px; font-weight: 700; }
        QLabel#sidebarSection { color: %(sidebar_label)s; font-size: 11px; }
        QPushButton[nav="true"] {
            text-align: left; color: %(sidebar_text)s; border: 1px solid transparent;
            background: transparent; padding: 11px 14px; border-radius: 8px;
            min-height: 22px; font-size: 14px; font-weight: 500;
        }
        QPushButton[nav="true"]:hover { background: %(sidebar_hover)s; color: #FFFFFF; }
        QPushButton[nav="true"]:checked {
            background: %(sidebar_selected)s; color: #FFFFFF; font-weight: 600;
        }
        QPushButton[nav="true"]:focus { border-color: %(sidebar_focus)s; }
        QFrame#pageHeader { background: %(canvas)s; }
        QLabel#pageTitle { font-size: 25px; font-weight: 700; }
        QFrame#card, QFrame#taskCard {
            background: %(surface)s; border: 1px solid %(border)s; border-radius: 12px;
        }
        QFrame#suggestionCard {
            background: %(accent_light)s; border: 1px solid %(border)s; border-radius: 10px;
        }
        QFrame#nextStep { background: %(next_bg)s; border: none; border-radius: 9px; }
        QFrame#line { background: %(border)s; border: none; max-height: 1px; }
        QLabel { background: transparent; }
        QLabel[role="heading"] { font-size: 15px; font-weight: 600; }
        QLabel[role="eyebrow"] { color: %(muted)s; font-size: 12px; font-weight: 600; }
        QLabel[role="muted"] { color: %(muted)s; font-size: 12px; }
        QLabel[role="body"] { color: %(body)s; font-size: 13px; }
        QLabel[role="field"] { color: %(body)s; font-size: 12px; font-weight: 600; }
        QLabel[role="error"] { color: %(error)s; font-size: 12px; }
        QLabel[role="shortcut"] { color: %(body)s; font-size: 12px; }
        QLabel[role="notice"] {
            color: %(warning)s; background: %(warning_light)s; padding: 12px 14px; border-radius: 8px;
        }
        QLabel#taskTitle { font-size: 28px; font-weight: 700; }
        QLabel#taskNextStep { font-size: 15px; font-weight: 500; color: %(body)s; }
        QLabel#activityTitle { font-size: 17px; font-weight: 600; }
        QLabel#classificationTitle { font-size: 19px; font-weight: 600; color: %(muted)s; }
        QLabel#classificationTitle[activity="direct_progress"] { color: %(positive)s; }
        QLabel#classificationTitle[activity="necessary_preparation"] { color: %(warning)s; }
        QLabel#classificationTitle[activity="optional_exploration"] { color: %(error)s; }
        QLabel#suggestionTitle { font-size: 15px; font-weight: 600; }
        QLabel#emptyTitle { font-size: 18px; font-weight: 600; }
        QLabel[role="badge"] {
            color: %(muted)s; background: %(badge)s; border-radius: 5px;
            padding: 4px 8px; font-size: 11px; font-weight: 500;
        }
        QLabel[role="badge"][tone="active"] { color: %(positive)s; background: %(positive_light)s; }
        QLabel[role="badge"][tone="accent"] { color: %(accent)s; background: %(accent_light)s; }
        QLabel[role="badge"][tone="warning"] { color: %(warning)s; background: %(warning_light)s; }
        QLineEdit, QPlainTextEdit, QTextBrowser, QListWidget, QComboBox {
            background: %(surface)s; color: %(text)s; border: 1px solid %(input_border)s;
            border-radius: 7px; selection-background-color: %(accent_light)s; selection-color: %(text)s;
        }
        QLineEdit, QComboBox { min-height: 24px; padding: 7px 10px; }
        QComboBox { padding-right: 30px; }
        QComboBox::drop-down {
            subcontrol-origin: padding; subcontrol-position: top right;
            width: 27px; border: none; background: transparent;
        }
        QComboBox::down-arrow { image: url("%(chevron)s"); width: 14px; height: 14px; }
        QComboBox QAbstractItemView {
            background: %(surface)s; color: %(text)s; border: 1px solid %(input_border)s;
            selection-background-color: %(accent_light)s; selection-color: %(text)s;
        }
        QPlainTextEdit, QTextBrowser { padding: 8px; }
        QTextBrowser#answerText { font-size: 14px; border-color: %(border)s; padding: 9px 11px; }
        QTextBrowser#answerText:focus { border-color: %(input_border)s; }
        QListWidget { border-color: %(border)s; padding: 4px; outline: none; }
        QListWidget::item { padding: 12px 10px; border-bottom: 1px solid %(border)s; }
        QListWidget#delegationJobs::item { padding: 7px 10px; }
        QListWidget#historyItems::item { padding: 0; }
        QListWidget#historyItems::item:hover:!selected { background: %(hover)s; }
        QListWidget::item:selected { background: %(accent_light)s; color: %(text)s; border-radius: 5px; }
        QLineEdit:focus, QPlainTextEdit:focus, QTextBrowser:focus, QListWidget:focus, QComboBox:focus {
            border: 1px solid %(accent)s;
        }
        QLineEdit:disabled, QPlainTextEdit:disabled, QListWidget:disabled, QComboBox:disabled {
            background: %(disabled_bg)s; color: %(disabled_text)s; border-color: %(border)s;
        }
        QPushButton {
            min-height: 22px; padding: 8px 13px; border-radius: 7px; border: 1px solid %(input_border)s;
            background: %(surface)s; color: %(text)s; font-weight: 500;
        }
        QPushButton:hover { background: %(hover)s; border-color: %(accent)s; }
        QPushButton:pressed { background: %(pressed)s; }
        QPushButton[primary="true"] {
            background: %(primary)s; border-color: %(primary)s; color: #FFFFFF; font-weight: 600;
        }
        QPushButton[primary="true"]:hover { background: %(primary_hover)s; border-color: %(primary_hover)s; }
        QPushButton[primary="true"]:pressed { background: %(primary_pressed)s; }
        QPushButton[quiet="true"] { border-color: transparent; color: %(accent)s; background: transparent; }
        QPushButton[quiet="true"]:hover { background: %(accent_light)s; }
        QPushButton:focus { border: 2px solid %(accent)s; padding: 7px 12px; }
        QPushButton:disabled, QPushButton[primary="true"]:disabled {
            color: %(disabled_text)s; background: %(disabled_bg)s; border-color: %(border)s;
        }
        QPushButton#startFocus {
            background: %(focus_button)s; color: #FFFFFF; border: 1px solid %(focus_border)s;
            border-radius: 8px; font-size: 15px; font-weight: 700; padding: 10px 17px; min-height: 22px;
        }
        QPushButton#startFocus:hover, QPushButton#startFocus:focus { background: %(focus_hover)s; }
        QPushButton#startFocus:focus { border: 2px solid #82D4AA; padding: 9px 16px; }
        QFrame#recognitionModeSwitch {
            background: %(mode_track)s; border: 1px solid %(border)s; border-radius: 8px;
        }
        QFrame#recognitionModeSwitch QPushButton {
            background: transparent; color: %(muted)s; border: 1px solid transparent;
            border-radius: 5px; min-width: 68px; min-height: 23px; padding: 5px 7px;
            font-size: 13px; font-weight: 500;
        }
        QFrame#recognitionModeSwitch QPushButton:hover { color: %(text)s; }
        QFrame#recognitionModeSwitch QPushButton:checked {
            background: %(mode_selected)s; color: %(positive)s; border-color: %(mode_edge)s; font-weight: 700;
        }
        QFrame#recognitionModeSwitch QPushButton:focus { border-color: %(accent)s; }
        QCheckBox { spacing: 8px; color: %(text)s; }
        QCheckBox:disabled { color: %(disabled_text)s; }
        QCheckBox::indicator {
            width: 16px; height: 16px; border: 1px solid %(input_border)s;
            border-radius: 4px; background: %(surface)s;
        }
        QCheckBox::indicator:checked {
            background: %(focus_button)s; border-color: %(focus_button)s; image: url("%(checkmark)s");
        }
        QCheckBox::indicator:hover, QCheckBox:focus::indicator {
            border-color: %(focus_border)s;
        }
        QFrame#focusControls { background: %(surface)s; border: 1px solid %(border)s; border-radius: 10px; }
        QLabel#focusModelWarning { color: %(error)s; font-weight: 600; }
        QLabel#focusContext { background: %(next_bg)s; color: %(text)s; padding: 10px 12px; border-radius: 7px; }
        QLabel#focusOutcome {
            background: %(badge)s; color: %(muted)s; padding: 11px 12px; border-radius: 7px;
            font-size: 14px; font-weight: 600;
        }
        QLabel#focusOutcome[activity="direct_progress"] { background: %(positive_light)s; color: %(positive)s; }
        QLabel#focusOutcome[activity="necessary_preparation"] { background: %(warning_light)s; color: %(warning)s; }
        QLabel#focusOutcome[activity="optional_exploration"] { background: %(error_light)s; color: %(error)s; }
        QLabel#screenPreview {
            color: %(muted)s; background: %(surface)s; border: 1px solid %(border)s; border-radius: 8px;
            padding: 6px;
        }
        QPushButton#manualToggle { text-align: left; padding-left: 0; color: %(muted)s; }
        QFrame#footer { background: %(canvas)s; border-top: 1px solid %(border)s; }
        QLabel#status_label { color: %(muted)s; font-size: 11px; }
        QLabel#status_label[error="true"] { color: %(error)s; }
        QScrollBar:vertical { width: 8px; background: transparent; margin: 2px; }
        QScrollBar::handle:vertical { background: %(scroll)s; border-radius: 3px; min-height: 24px; }
        QScrollBar::handle:vertical:hover { background: %(input_border)s; }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
        QToolTip { color: %(text)s; background: %(surface)s; border: 1px solid %(border)s; padding: 6px; }
    """ % ((DARK if appearance == "dark" else LIGHT) | {"checkmark": CHECKMARK, "chevron": CHEVRON}))
