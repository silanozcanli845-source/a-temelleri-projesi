"""
Sorumlu: ŞİLAN (feature/ui)
NetSimX ana masaüstü penceresi:
- Menü çubuğu (Yeni Proje, JSON Aç, JSON Kaydet)
- Araç çubuğu (PC/Switch/Router/Server ekleme, Bağlantı Kur, Cihaz Sil, Ağı Analiz Et)
- Topoloji çalışma alanı, Cihaz Özellik Paneli, Terminal ve Asistan panellerinin yerleşimi
"""
from __future__ import annotations
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFileDialog,
    QMainWindow,
    QMessageBox,
    QSplitter,
    QTabWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)
from core.network_service import NetworkService
from terminal.terminal_service import TerminalService
from storage.project_io import save_project, load_project
from app.workspace import TopologyWorkspace
from app.panels.properties_panel import PropertiesPanel
from app.panels.terminal_panel import TerminalPanel
from app.panels.assistant_panel import AssistantPanel


DARK_NAVY_STYLE = """
QMainWindow, QWidget {
    background-color: #0B1120;
    color: #E2E8F0;
    font-family: 'Segoe UI';
    font-size: 12px;
}
QToolBar {
    background-color: #1E293B;
    border-bottom: 1px solid #334155;
    spacing: 6px;
    padding: 4px;
}
QPushButton {
    background-color: #1D4ED8;
    color: white;
    border: none;
    border-radius: 5px;
    padding: 6px 10px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #2563EB;
}
QPushButton:disabled {
    background-color: #334155;
    color: #94A3B8;
}
QLineEdit, QComboBox {
    background-color: #1E293B;
    color: #F8FAFC;
    border: 1px solid #334155;
    border-radius: 4px;
    padding: 4px;
}
QGroupBox {
    border: 1px solid #334155;
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
    color: #93C5FD;
}
QTabWidget::pane {
    border: 1px solid #334155;
}
QTabBar::tab {
    background-color: #1E293B;
    color: #CBD5E1;
    padding: 6px 14px;
}
QTabBar::tab:selected {
    background-color: #1D4ED8;
    color: #FFFFFF;
}
"""


class MainWindow(QMainWindow):
    """NetSimX ana masaüstü penceresi."""

    def __init__(self, service: NetworkService | None = None) -> None:
        super().__init__()
        self.setWindowTitle("NetSimX — Akıllı Ağ Simülasyon ve Yapılandırma Sistemi")
        self.resize(1360, 840)
        self.setStyleSheet(DARK_NAVY_STYLE)

        self.service = service or NetworkService()
        self.terminal_service = TerminalService(self.service)
        self.selected_device_id: str | None = None
        self._spawn_counter = 0

        self._build_menus()
        self._build_toolbar()
        self._build_layout()
        self.statusBar().showMessage("NetSimX hazır. Araç çubuğundan cihaz ekleyerek başlayın.")

    def _build_menus(self) -> None:
        file_menu = self.menuBar().addMenu("Dosya")

        self.new_action = QAction("Yeni Proje", self)
        self.new_action.triggered.connect(self.new_project)
        file_menu.addAction(self.new_action)

        self.open_action = QAction("Proje Aç (JSON)...", self)
        self.open_action.triggered.connect(self._open_project_dialog)
        file_menu.addAction(self.open_action)

        self.save_action = QAction("Projeyi Kaydet (JSON)...", self)
        self.save_action.triggered.connect(self._save_project_dialog)
        file_menu.addAction(self.save_action)

    def _build_toolbar(self) -> None:
        tb = QToolBar("Araçlar")
        self.addToolBar(tb)

        self.add_actions: dict[str, QAction] = {}
        for dtype, label in [("PC", "+ PC"), ("Switch", "+ Switch"), ("Router", "+ Router"), ("Server", "+ Server")]:
            act = QAction(label, self)
            act.triggered.connect(lambda checked=False, t=dtype: self.add_device_action(t))
            tb.addAction(act)
            self.add_actions[dtype] = act

        tb.addSeparator()
        self.connect_action = QAction("Bağlantı Kur (Kablo)", self)
        self.connect_action.setCheckable(True)
        self.connect_action.toggled.connect(self._toggle_connect_mode)
        tb.addAction(self.connect_action)

        self.delete_action = QAction("Seçili Cihazı Sil", self)
        self.delete_action.triggered.connect(self.delete_selected_device)
        tb.addAction(self.delete_action)

        tb.addSeparator()
        self.analyze_action = QAction("Ağı Analiz Et", self)
        self.analyze_action.triggered.connect(self.refresh_all)
        tb.addAction(self.analyze_action)

    def _build_layout(self) -> None:
        self.workspace = TopologyWorkspace(self.service)
        self.workspace.device_selected.connect(self._on_device_selected)
        self.workspace.connect_pair_chosen.connect(self._on_connect_pair)

        self.properties_panel = PropertiesPanel(self.service)
        self.properties_panel.state_changed.connect(self.refresh_all)

        self.terminal_panel = TerminalPanel(self.terminal_service)
        self.terminal_panel.state_changed.connect(self.refresh_all)

        self.assistant_panel = AssistantPanel(self.service)

        bottom_tabs = QTabWidget()
        bottom_tabs.addTab(self.terminal_panel, "Özel Terminal (CLI)")
        bottom_tabs.addTab(self.assistant_panel, "Akıllı Ağ Asistanı")

        left_splitter = QSplitter(Qt.Orientation.Vertical)
        left_splitter.addWidget(self.workspace)
        left_splitter.addWidget(bottom_tabs)
        left_splitter.setSizes([520, 260])

        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.addWidget(left_splitter)
        main_splitter.addWidget(self.properties_panel)
        main_splitter.setSizes([980, 340])

        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.addWidget(main_splitter)
        self.setCentralWidget(container)

    def add_device_action(self, device_type: str):
        x = 120 + (self._spawn_counter % 5) * 160
        y = 100 + (self._spawn_counter // 5) * 130
        self._spawn_counter += 1
        dev = self.service.add_device(device_type, x=x, y=y)
        self.selected_device_id = dev.id
        self.refresh_all()
        self.statusBar().showMessage(f"{dev.name} ({dev.device_type}) topolojiye eklendi.")
        return dev

    def _toggle_connect_mode(self, checked: bool) -> None:
        self.workspace.set_connect_mode(checked)
        if checked:
            self.statusBar().showMessage("Bağlantı modu aktif: Bağlamak istediğiniz iki cihaza sırayla tıklayın.")
        else:
            self.statusBar().showMessage("Bağlantı modu kapatıldı.")

    def _on_connect_pair(self, dev_a_id: str, dev_b_id: str) -> None:
        iface_a = self.service.get_first_free_interface(dev_a_id)
        iface_b = self.service.get_first_free_interface(dev_b_id)
        if not iface_a or not iface_b:
            QMessageBox.warning(self, "Bağlantı Hatası", "Seçilen cihazlardan birinde boş port kalmadı.")
            return
        try:
            self.service.connect_devices(dev_a_id, iface_a.id, dev_b_id, iface_b.id)
            dev_a = self.service.project.get_device(dev_a_id)
            dev_b = self.service.project.get_device(dev_b_id)
            self.statusBar().showMessage(
                f"Bağlantı kuruldu: {dev_a.name} ({iface_a.name}) ↔ {dev_b.name} ({iface_b.name})"
            )
        except ValueError as exc:
            QMessageBox.warning(self, "Bağlantı Hatası", str(exc))
        self.connect_action.setChecked(False)
        self.refresh_all()

    def _on_device_selected(self, device_id: str) -> None:
        self.selected_device_id = device_id
        self.properties_panel.set_device(device_id)
        self.terminal_panel.set_device(device_id)

    def delete_selected_device(self) -> bool:
        if not self.selected_device_id:
            return False
        removed = self.service.remove_device(self.selected_device_id)
        self.selected_device_id = None
        self.refresh_all()
        self.statusBar().showMessage("Seçili cihaz ve bağlantıları silindi.")
        return removed

    def refresh_all(self) -> None:
        self.workspace.refresh()
        self.properties_panel.set_device(self.selected_device_id)
        self.terminal_panel.set_device(self.selected_device_id)
        self.assistant_panel.refresh()

    def new_project(self) -> None:
        self.service.new_project()
        self.terminal_service.reset_sessions()
        self.selected_device_id = None
        self._spawn_counter = 0
        self.refresh_all()
        self.statusBar().showMessage("Yeni boş proje oluşturuldu.")

    def save_project_to_path(self, path: str) -> None:
        save_project(self.service.project, path)
        self.statusBar().showMessage(f"Proje kaydedildi: {path}")

    def load_project_from_path(self, path: str) -> None:
        loaded = load_project(path)
        self.service.project = loaded
        self.terminal_service.reset_sessions()
        self.selected_device_id = None
        self.refresh_all()
        self.statusBar().showMessage(f"Proje yüklendi: {path}")

    def _save_project_dialog(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Projeyi Kaydet", "netsimx_proje.json", "JSON Dosyası (*.json)")
        if not path:
            return
        self.save_project_to_path(path)

    def _open_project_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Proje Aç", "", "JSON Dosyası (*.json)")
        if not path:
            return
        try:
            self.load_project_from_path(path)
        except Exception as exc:
            QMessageBox.critical(self, "Yükleme Hatası", f"Proje dosyası okunamadı:\n{exc}")
