"""Asynchronous local model selector shared by ASC's planning views."""
import json
from PySide6.QtCore import QUrl, QTimer, Signal, Slot
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkProxy, QNetworkRequest
from PySide6.QtWidgets import QComboBox

from local_models import choose, inventory_url, parse_inventory


class ModelPicker(QComboBox):
    status = Signal(str)

    def __init__(self, panel):
        super().__init__(panel)
        self.panel = panel
        self.preferred = ''
        self.pending = {}
        self.network = QNetworkAccessManager(self)
        self.network.setProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
        self.network.finished.connect(self.received)
        self.setMinimumContentsLength(14)
        self.setMaximumWidth(330)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setPlaceholderText('Ollama / LM Studio')
        self.currentTextChanged.connect(self.remember)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(15000)
        QTimer.singleShot(0, self.refresh)

    def remember(self, name):
        if name:
            self.preferred = name
        self.setToolTip(name)

    def restore(self, name):
        if isinstance(name, str) and name:
            self.preferred = name
            if self.findText(name) >= 0:
                self.setCurrentText(name)

    def selected(self):
        return self.currentText() or self.preferred

    def locked(self):
        return self.panel.busy() or self.panel.executing or self.view().isVisible()

    @Slot()
    def refresh(self):
        if self.pending or self.locked():
            return
        self.models, self.online = [], []
        for provider in ('ollama', 'lmstudio'):
            request = QNetworkRequest(QUrl(inventory_url(provider)))
            request.setTransferTimeout(3000)
            request.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute,
                                 QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
            self.pending[self.network.get(request)] = provider

    def received(self, reply):
        provider = self.pending.pop(reply, None)
        try:
            if provider and reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute) == 200:
                self.models.extend(parse_inventory(provider, json.loads(bytes(reply.readAll()))))
                self.online.append(provider)
        except (ValueError, TypeError):
            pass
        finally:
            reply.deleteLater()
        if not self.pending:
            self.apply_inventory(self.models, self.online)

    def showPopup(self):
        # Keep an open menu stable. When empty, a click requests an immediate retry.
        if not self.count():
            self.refresh()
            return
        super().showPopup()

    @Slot(list, list)
    def apply_inventory(self, models, online):
        if self.locked():
            return
        names = sorted({entry['name'] for entry in models}, key=str.casefold)
        selected = choose(models, self.preferred or self.currentText())
        if names != [self.itemText(i) for i in range(self.count())] or selected != self.currentText():
            previous = self.blockSignals(True)
            try:
                self.clear()
                self.addItems(names)
                self.setCurrentIndex(self.findText(selected) if selected else -1)
                self.setToolTip(selected)
            finally:
                self.blockSignals(previous)
        if names:
            self.status.emit('● 本地模型可用')
        elif online:
            self.status.emit('未发现对话模型，请先安装')
        else:
            self.status.emit('请启动 Ollama 或 LM Studio 本地服务')
