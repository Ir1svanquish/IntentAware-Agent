"""Configure a compatible service for either or both AI features."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import os

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QCompleter, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
)

from intentaware.activity.vision_catalog import list_service_models
from intentaware.localization import tr
from intentaware.model_service import model_base_url, model_service_config
from intentaware.nlp.errors import NlpError


IMAGE_ROLE = Qt.ItemDataRole.UserRole + 1
SEARCH_ROLE = Qt.ItemDataRole.UserRole + 2


class VisionModelDialog(QDialog):
    def __init__(self, parent, config, *, role: str = "vision", allow_both: bool = False) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("配置视觉模型" if role == "vision" else "配置委托模型"))
        self.setMinimumWidth(515)
        self.config = None
        self._previous = config
        self.role = role
        self.future = None
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="model-catalog")
        self.timer = QTimer(self, interval=80)
        self.timer.timeout.connect(self._poll_models)
        self.finished.connect(self._stop_listing)

        prefix = "INTENTAWARE_VISION" if role == "vision" else "INTENTAWARE_LLM"
        self.preferred = config.model if config else os.getenv(f"{prefix}_MODEL", "")
        self.url = QLineEdit(config.base_url if config else os.getenv(f"{prefix}_BASE_URL", ""))
        self.url.setPlaceholderText("http://localhost:11434/v1")
        self.key = QLineEdit(config.api_key if config else os.getenv(f"{prefix}_API_KEY", "") if self.url.text() else "")
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self._initial_key = self.key.text()
        self.model = QComboBox()
        self.model.setAccessibleName(tr("可用模型"))
        self.model.setEditable(True)
        self.model.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        completer = self.model.completer()
        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.model.lineEdit().setPlaceholderText(tr("读取或输入模型 ID"))
        self.model.setMinimumContentsLength(16)
        self.model.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.reload = QPushButton(tr("读取模型"))
        self.reload.clicked.connect(self._load_models)
        models = QHBoxLayout()
        models.setSpacing(8)
        models.addWidget(self.model, 1)
        models.addWidget(self.reload)
        self.feedback = QLabel(wordWrap=True)
        self.feedback.setTextFormat(Qt.TextFormat.PlainText)
        self.feedback.hide()

        self.form = QFormLayout(self)
        self.form.setContentsMargins(20, 18, 20, 18)
        self.form.setHorizontalSpacing(14)
        self.form.setVerticalSpacing(12)
        self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.form.addRow(tr("模型地址"), self.url)
        self.form.addRow("API key", self.key)
        self.form.addRow(tr("模型"), models)
        self.capabilities = QLabel()
        self.capabilities.setProperty("role", "field")
        self.capabilities.setTextFormat(Qt.TextFormat.PlainText)
        self.capabilities.hide()
        self.form.addRow("", self.capabilities)
        self.both = QCheckBox(tr("也用于后台委托" if role == "vision" else "也用于视觉识别"))
        self.both.setVisible(allow_both)
        self.form.addRow("", self.both)
        self.form.addRow("", self.feedback)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.apply_button = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.apply_button.setText(tr("应用"))
        self.apply_button.setProperty("primary", True)
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("取消"))
        buttons.accepted.connect(self._apply)
        buttons.rejected.connect(self.reject)
        if config is not None:
            reset = buttons.addButton(tr("恢复默认模型"), QDialogButtonBox.ButtonRole.ResetRole)
            reset.clicked.connect(self.accept)
        self.form.addRow(buttons)

        self.model.currentIndexChanged.connect(self._update_apply)
        self.model.editTextChanged.connect(self._update_apply)
        self.url.textEdited.connect(self._clear_remembered_key)
        self.url.textChanged.connect(self._clear_models)
        self.key.textChanged.connect(self._clear_models)
        self.model.setEditText(self.preferred)
        self._clear_models()

    def _clear_models(self, *_args) -> None:
        selected = self._model_id()
        self.model.clear()
        self.model.setEditText(selected)
        self._update_apply()
        self._message("")

    def _clear_remembered_key(self, *_args) -> None:
        if self._initial_key and self.key.text() == self._initial_key:
            self.key.clear()
        self._initial_key = ""

    def _message(self, text: str, *, error: bool = False) -> None:
        self.feedback.setProperty("role", "error" if error else "muted")
        self.feedback.setText(text)
        self.feedback.setVisible(bool(text))
        self.feedback.style().unpolish(self.feedback)
        self.feedback.style().polish(self.feedback)

    def _load_models(self) -> None:
        if self.future is not None:
            return
        try:
            address = model_base_url(self.url.text())
        except ValueError as error:
            self._message(str(error), error=True)
            return
        self._clear_models()
        self.preferred = self._model_id()
        for widget in (self.url, self.key, self.reload, self.model):
            widget.setEnabled(False)
        self._message(tr("正在读取模型…"))
        self.future = self.executor.submit(list_service_models, address, self.key.text(),
                                           modality="image" if self.role == "vision" else "text")
        self._update_apply()
        self.timer.start()

    def _poll_models(self) -> None:
        if self.future is None or not self.future.done():
            return
        pending, self.future = self.future, None
        self.timer.stop()
        for widget in (self.url, self.key, self.reload, self.model):
            widget.setEnabled(True)
        try:
            options = pending.result()
        except (NlpError, OSError, ValueError) as error:
            self.model.setEditText(self.preferred)
            self._message(str(error), error=True)
        else:
            for option in options:
                self.model.addItem(option.name, option.id)
                self.model.setItemData(self.model.count() - 1, option.supports_images, IMAGE_ROLE)
                self.model.setItemData(self.model.count() - 1, option.supports_web_search, SEARCH_ROLE)
            current = self.model.findData(self.preferred)
            self.model.setCurrentIndex(current)
            if current < 0:
                self.model.setEditText(self.preferred)
            self._message("")
        self._update_apply()

    def _model_id(self) -> str:
        index = self.model.currentIndex()
        text = self.model.currentText().strip()
        return self.model.itemData(index) if index >= 0 and text == self.model.itemText(index) else text

    @property
    def roles(self) -> tuple[str, ...]:
        return ("delegation", "vision") if self.both.isChecked() else (self.role,)

    def _update_apply(self, *_args) -> None:
        identifier = self._model_id()
        self.apply_button.setEnabled(self.future is None and bool(identifier) and bool(self.url.text().strip()))
        index = self.model.findData(identifier)
        images = self.model.itemData(index, IMAGE_ROLE)
        search = self.model.itemData(index, SEARCH_ROLE)
        if (index < 0 and self._previous and identifier == self._previous.model
                and self.url.text().strip().rstrip("/") == self._previous.base_url
                and self.key.text().strip() == self._previous.api_key):
            search = self._previous.supports_web_search
        labels = []
        if images is not None:
            labels.append(tr("支持图片") if images else tr("仅文本"))
        if self.role == "delegation" or not self.both.isHidden():
            if search is not None:
                labels.append(tr("支持原生联网") if search else tr("不支持原生联网"))
            elif index >= 0:
                labels.append(tr("原生联网能力未声明"))
        if not identifier and self.model.count():
            labels.append(tr("已读取 {0} 个模型", self.model.count()))
        self.capabilities.setText("  ·  ".join(labels))
        self.capabilities.setVisible(bool(labels) and self.future is None)
        if self.role == "delegation":
            if images is False:
                self.both.setChecked(False)
            self.both.setEnabled(images is not False)

    def _apply(self) -> None:
        identifier = self._model_id()
        index = self.model.findData(identifier)
        if "vision" in self.roles and index >= 0 and self.model.itemData(index, IMAGE_ROLE) is False:
            self._message(tr("请输入支持图像输入的模型名。"), error=True)
            return
        try:
            self.config = model_service_config(self.url.text(), identifier, self.key.text())
            if index >= 0:
                self.config = replace(self.config, supports_web_search=self.model.itemData(index, SEARCH_ROLE))
            elif (self._previous and self._previous.base_url == self.config.base_url
                  and self._previous.model == identifier and self._previous.api_key == self.config.api_key):
                self.config = replace(self.config, supports_web_search=self._previous.supports_web_search)
        except ValueError as error:
            self._message(str(error), error=True)
            return
        self.accept()

    def _stop_listing(self, *_args) -> None:
        self.timer.stop()
        self.executor.shutdown(wait=False, cancel_futures=True)
