"""Read-only delegation text with links restricted to the displayed answer's sources."""

from html import escape

from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QDesktopServices, QPalette, QTextBlockFormat, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import QApplication, QTextBrowser

from intentaware.contracts import DelegationJob, JobStatus
from intentaware.localization import tr


SEARCH_MODES = {"off": "普通问答", "native": "模型联网", "public": "网页检索"}


def answer_text(job: DelegationJob) -> str:
    if job.status != JobStatus.DELIVERED or not job.result:
        return ""
    sources = "\n".join(
        tr("[来源 {0}] {1}\n{2}", index, source.title, source.url)
        for index, source in enumerate(job.result.sources, start=1)
    )
    return tr("{0}\n\n来源\n{1}", job.result.answer, sources) if sources else job.result.answer


class AnswerView(QTextBrowser):
    open_failed = Signal(str)

    def __init__(self):
        super().__init__(openLinks=False, openExternalLinks=False)
        self.setObjectName("answerText")
        self.setAccessibleName(tr("委托结果"))
        self._job = None
        self.anchorClicked.connect(self._open_source)

    def display(self, job: DelegationJob | None) -> None:
        text = answer_text(job) if job else ""
        if self._job is job and self.toPlainText() == text:
            return
        self._job = job
        self.setPlainText(text)
        if text:
            cursor = QTextCursor(self.document())
            cursor.select(QTextCursor.SelectionType.Document)
            block = QTextBlockFormat()
            block.setLineHeight(122, QTextBlockFormat.LineHeightTypes.ProportionalHeight.value)
            cursor.mergeBlockFormat(block)
            self.link_sources(job)

    @staticmethod
    def _web_source(url: QUrl) -> bool:
        return url.isValid() and url.scheme() in ("http", "https") and bool(url.host()) and not url.userInfo()

    def _open_source(self, url: QUrl) -> None:
        job = self._job
        if not (job and job.status == JobStatus.DELIVERED and job.result and self._web_source(url)):
            return
        if any(url == QUrl(source.url) for source in job.result.sources) and not QDesktopServices.openUrl(url):
            self.open_failed.emit(tr("无法打开来源链接。"))

    def link_sources(self, job: DelegationJob) -> None:
        # Keep the answer plain text. Bind numbered references only to the selected job's sources.
        document = self.document()
        end = document.characterCount() - 1
        for index in range(len(job.result.sources), 0, -1):
            source = job.result.sources[index - 1]
            url = QUrl(source.url, QUrl.ParsingMode.StrictMode)
            if not self._web_source(url):
                continue
            cursor = document.find(source.url, end, document.FindFlag.FindBackward | document.FindFlag.FindCaseSensitively)
            if cursor.isNull() or cursor.block().text() != source.url:
                continue
            end = cursor.selectionStart()
            fmt = QTextCharFormat()
            fmt.setAnchor(True)
            fmt.setAnchorHref(source.url)
            fmt.setForeground(QApplication.palette().color(QPalette.ColorRole.Link))
            fmt.setToolTip(escape(source.url))
            fmt.setFontUnderline(True)
            cursor.mergeCharFormat(fmt)
            # A previously saved answer may use the other interface language.
            for marker in (f"[来源 {index}]", f"[Source {index}]"):
                cursor = document.find(marker)
                while not cursor.isNull() and cursor.selectionStart() < end:
                    cursor.mergeCharFormat(fmt)
                    cursor = document.find(marker, cursor.selectionEnd())
