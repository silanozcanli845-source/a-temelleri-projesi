"""
Sorumlu: ŞİLAN (feature/ui)
Terminal panelinin arayüz yerleşimi. Komut işleme mantığı Esma'nın TerminalService sınıfına bağlıdır.
"""
from __future__ import annotations
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from terminal.terminal_service import TerminalService


class TerminalPanel(QWidget):
    """Özel terminal arayüz paneli."""

    state_changed = Signal()

    def __init__(self, terminal_service: TerminalService) -> None:
        super().__init__()
        self.terminal_service = terminal_service
        self.current_device_id: str | None = None

        layout = QVBoxLayout(self)

        self.header = QLabel("NetSimX Terminal (Cihaz Seçilmedi)")
        self.header.setStyleSheet("font-weight: bold; color: #93C5FD;")
        layout.addWidget(self.header)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        self.output.setStyleSheet("background-color: #020617; color: #E2E8F0; border: 1px solid #1E293B;")
        self.output.appendPlainText("NetSimX Sanal Terminal hazır. Komut listesi için 'help' yazın.")
        layout.addWidget(self.output)

        input_row = QHBoxLayout()
        self.prompt_label = QLabel("NetSimX>")
        self.prompt_label.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        self.prompt_label.setStyleSheet("color: #38BDF8;")

        self.cmd_input = QLineEdit()
        self.cmd_input.setFont(QFont("Consolas", 10))
        self.cmd_input.setPlaceholderText("Komut girin (örn: help)")
        self.cmd_input.returnPressed.connect(self._execute)

        self.run_btn = QPushButton("Çalıştır")
        self.run_btn.clicked.connect(self._execute)

        input_row.addWidget(self.prompt_label)
        input_row.addWidget(self.cmd_input)
        input_row.addWidget(self.run_btn)
        layout.addLayout(input_row)

    def set_device(self, device_id: str | None) -> None:
        self.current_device_id = device_id
        if not device_id:
            self.header.setText("NetSimX Terminal (Cihaz Seçilmedi)")
            self.prompt_label.setText("NetSimX>")
            return
        dev = self.terminal_service.network_service.project.get_device(device_id)
        if dev:
            self.header.setText(f"NetSimX Terminal — {dev.name} ({dev.device_type})")
            self.prompt_label.setText(self.terminal_service.get_prompt(device_id))

    def _execute(self) -> None:
        cmd = self.cmd_input.text().strip()
        if not cmd:
            return
        if not self.current_device_id:
            self.output.appendPlainText("Uyarı: Önce topoloji alanından bir cihaz seçin.")
            self.cmd_input.clear()
            return

        current_prompt = self.terminal_service.get_prompt(self.current_device_id)
        self.output.appendPlainText(f"{current_prompt} {cmd}")
        res = self.terminal_service.execute_command(self.current_device_id, cmd)
        if res.output:
            self.output.appendPlainText(res.output)
        self.prompt_label.setText(res.prompt)
        self.cmd_input.clear()

        if res.state_changed:
            self.state_changed.emit()
