"""Configure the optional OpenAI-compatible visual service."""

from concurrent.futures import ThreadPoolExecutor
import os

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton

from intentaware.activity.vision import vision_config, vision_endpoint
from intentaware.activity.vision_catalog import list_service_models
from intentaware.localization import tr
from intentaware.nlp.errors import NlpError


class VisionModelDialog(QDialog):
    def __init__(self, parent, config) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("配置兼容视觉服务"))
        self.setMinimumWidth(515)
        self.config = None
        self.future = None
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="model-catalog")
        self.timer = QTimer(self, interval=80)
        self.timer.timeout.connect(self._poll_models)
        self.finished.connect(self._stop_listing)

        self.preferred = config.model if config else os.getenv("INTENTAWARE_VISION_MODEL", "")
        self.url = QLineEdit(config.base_url if config else os.getenv("INTENTAWARE_VISION_BASE_URL", ""))
        self.url.setPlaceholderText("http://localhost:11434/v1")
        self.key = QLineEdit(config.api_key if config else os.getenv("INTENTAWARE_VISION_API_KEY", ""))
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.model = QComboBox()
        self.model.setAccessibleName(tr("可用模型"))
        self.model.setPlaceholderText(tr("选择模型"))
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
        self.form.addRow(tr("可用模型"), models)
        self.form.addRow("", self.feedback)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.apply_button = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.apply_button.setText(tr("应用"))
        self.apply_button.setProperty("primary", True)
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("取消"))
        buttons.accepted.connect(self._apply)
        buttons.rejected.connect(self.reject)
        self.form.addRow(buttons)

        self.model.currentIndexChanged.connect(self._update_apply)
        self.model.editTextChanged.connect(self._update_apply)
        for field in (self.url, self.key):
            field.textChanged.connect(self._clear_models)
        self._clear_models()

    def _clear_models(self, *_args) -> None:
        self.model.setEditable(False)
        self.model.clear()
        self.model.setEnabled(False)
        self.apply_button.setEnabled(False)
        self._message("")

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
            address = vision_endpoint(self.url.text())
        except ValueError as error:
            self._message(str(error), error=True)
            return
        self._clear_models()
        for widget in (self.url, self.key, self.reload):
            widget.setEnabled(False)
        self._message(tr("正在读取模型…"))
        self.future = self.executor.submit(list_service_models, address, self.key.text())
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
            self.model.setEditable(True)
            self.model.lineEdit().setPlaceholderText(tr("输入模型名称"))
            self.model.setEditText(self.preferred)
            self._message(str(error), error=True)
        else:
            for option in options:
                self.model.addItem(option.name, option.id)
            self.model.setCurrentIndex(self.model.findData(self.preferred))
            self._message("")
        self._update_apply()

    def _model_id(self) -> str:
        return self.model.currentText().strip() if self.model.isEditable() else (self.model.currentData() or "")

    def _update_apply(self, *_args) -> None:
        self.apply_button.setEnabled(self.future is None and bool(self._model_id()))

    def _apply(self) -> None:
        try:
            self.config = vision_config(self.url.text(), self._model_id(), self.key.text())
        except ValueError as error:
            self._message(str(error), error=True)
            return
        self.accept()

    def _stop_listing(self, *_args) -> None:
        self.timer.stop()
        self.executor.shutdown(wait=False, cancel_futures=True)
