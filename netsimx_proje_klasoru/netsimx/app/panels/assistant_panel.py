"""
Sorumlu: ŞİLAN (feature/ui)
Akıllı Ağ Asistanı panelinin arayüz yerleşimi. Analiz kuralları Rojin'in assistant/ modülüne bağlıdır.
"""
from __future__ import annotations
from PySide6.QtWidgets import (
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtGui import QColor
from core.network_service import NetworkService


SEVERITY_COLORS = {
    "Yüksek": QColor("#FCA5A5"),
    "Orta": QColor("#FDE047"),
    "Düşük": QColor("#93C5FD"),
}


class AssistantPanel(QWidget):
    """Akıllı Ağ Asistanı arayüz paneli."""

    def __init__(self, service: NetworkService) -> None:
        super().__init__()
        self.service = service

        layout = QVBoxLayout(self)

        self.header = QLabel("Akıllı Ağ Asistanı")
        self.header.setStyleSheet("font-weight: bold; font-size: 14px; color: #93C5FD;")
        layout.addWidget(self.header)

        self.analyze_btn = QPushButton("Ağı Şimdi Analiz Et")
        self.analyze_btn.clicked.connect(self.refresh)
        layout.addWidget(self.analyze_btn)

        self.findings_list = QListWidget()
        self.findings_list.setStyleSheet("background-color: #0F172A; color: #F8FAFC;")
        layout.addWidget(self.findings_list)

    def refresh(self) -> None:
        self.findings_list.clear()
        findings = self.service.analyze_network()
        if not findings:
            item = QListWidgetItem("✓ Ağda yapılandırma veya bağlantı hatası tespit edilmedi.")
            item.setForeground(QColor("#86EFAC"))
            self.findings_list.addItem(item)
            return

        for f in findings:
            affected = ", ".join(f.affected_devices) if f.affected_devices else "-"
            text = (
                f"[{f.severity.upper()} | {f.code}] Etkilenen: {affected}\n"
                f"Sorun: {f.explanation}\n"
                f"Öneri: {f.suggested_fix}"
            )
            item = QListWidgetItem(text)
            item.setForeground(SEVERITY_COLORS.get(f.severity, QColor("#E2E8F0")))
            self.findings_list.addItem(item)
