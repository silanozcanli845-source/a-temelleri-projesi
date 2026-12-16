"""
Sorumlu: ŞİLAN (feature/ui)
Seçili cihazın genel bilgilerini, arayüz IP/subnet ayarlarını,
otomatik yapılandırma ve hızlı ping aksiyonlarını yöneten özellik paneli.
"""
from __future__ import annotations
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from core.network_service import NetworkService


class PropertiesPanel(QWidget):
    """Cihaz özellik paneli."""

    state_changed = Signal()

    def __init__(self, service: NetworkService) -> None:
        super().__init__()
        self.service = service
        self.current_device_id: str | None = None

        layout = QVBoxLayout(self)

        self.title_label = QLabel("Cihaz Özellikleri (Cihaz Seçilmedi)")
        self.title_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #93C5FD;")
        layout.addWidget(self.title_label)

        # Genel bilgiler
        gen_group = QGroupBox("Genel Bilgiler")
        gen_form = QFormLayout(gen_group)
        self.id_label = QLabel("-")
        self.type_label = QLabel("-")
        self.name_input = QLineEdit()
        self.gw_input = QLineEdit()
        self.gw_input.setPlaceholderText("Örn: 192.168.10.1")

        gen_form.addRow("Cihaz ID:", self.id_label)
        gen_form.addRow("Tür:", self.type_label)
        gen_form.addRow("Cihaz Adı:", self.name_input)
        gen_form.addRow("Ağ Geçidi (GW):", self.gw_input)

        self.save_gen_btn = QPushButton("Genel Ayarları Kaydet")
        self.save_gen_btn.clicked.connect(self._save_general)
        gen_form.addRow(self.save_gen_btn)
        layout.addWidget(gen_group)

        # Arayüz yapılandırması
        iface_group = QGroupBox("Arayüz Yapılandırması")
        iface_form = QFormLayout(iface_group)
        self.iface_combo = QComboBox()
        self.iface_combo.currentIndexChanged.connect(self._load_selected_interface)
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("Örn: 192.168.10.2")
        self.mask_input = QLineEdit()
        self.mask_input.setPlaceholderText("Örn: 255.255.255.0")
        self.up_checkbox = QCheckBox("Arayüz Aktif (no shutdown)")

        iface_form.addRow("Arayüz:", self.iface_combo)
        iface_form.addRow("IPv4 Adresi:", self.ip_input)
        iface_form.addRow("Subnet Mask:", self.mask_input)
        iface_form.addRow(self.up_checkbox)

        self.save_iface_btn = QPushButton("Arayüzü Uygula")
        self.save_iface_btn.clicked.connect(self._save_interface)
        iface_form.addRow(self.save_iface_btn)
        layout.addWidget(iface_group)

        # Otomatik yapılandırma (Rojin'in modülüne bağlı)
        auto_group = QGroupBox("Otomatik Yapılandırma (IP Havuzu)")
        auto_layout = QVBoxLayout(auto_group)
        self.pool_combo = QComboBox()
        self.auto_btn = QPushButton("Otomatik IP Ata")
        self.auto_btn.clicked.connect(self._run_auto_config)
        auto_layout.addWidget(self.pool_combo)
        auto_layout.addWidget(self.auto_btn)
        layout.addWidget(auto_group)

        # Hızlı Ping (Azra'nın modülüne bağlı)
        ping_group = QGroupBox("Hızlı Sanal Ping")
        ping_row = QHBoxLayout(ping_group)
        self.ping_input = QLineEdit()
        self.ping_input.setPlaceholderText("Hedef IP (örn: 192.168.10.3)")
        self.ping_btn = QPushButton("Ping")
        self.ping_btn.clicked.connect(self._run_quick_ping)
        ping_row.addWidget(self.ping_input)
        ping_row.addWidget(self.ping_btn)
        layout.addWidget(ping_group)

        layout.addStretch()
        self._refresh_pools()
        self.set_device(None)

    def _refresh_pools(self) -> None:
        self.pool_combo.clear()
        for pid, pdata in self.service.project.ip_pools.items():
            self.pool_combo.addItem(pdata.get("name", pid), pid)

    def set_device(self, device_id: str | None) -> None:
        self.current_device_id = device_id
        self._refresh_pools()
        dev = self.service.project.get_device(device_id) if device_id else None
        enabled = dev is not None

        for widget in (
            self.name_input, self.gw_input, self.save_gen_btn,
            self.iface_combo, self.ip_input, self.mask_input,
            self.up_checkbox, self.save_iface_btn, self.auto_btn,
            self.ping_input, self.ping_btn,
        ):
            widget.setEnabled(enabled)

        if not dev:
            self.title_label.setText("Cihaz Özellikleri (Cihaz Seçilmedi)")
            self.id_label.setText("-")
            self.type_label.setText("-")
            self.name_input.clear()
            self.gw_input.clear()
            self.iface_combo.clear()
            self.ip_input.clear()
            self.mask_input.clear()
            return

        self.title_label.setText(f"Cihaz Özellikleri — {dev.name}")
        self.id_label.setText(dev.id)
        self.type_label.setText(dev.device_type)
        self.name_input.setText(dev.name)
        self.gw_input.setText(dev.default_gateway or "")

        self.iface_combo.blockSignals(True)
        self.iface_combo.clear()
        for iface in dev.interfaces:
            self.iface_combo.addItem(iface.name, iface.id)
        self.iface_combo.blockSignals(False)
        self._load_selected_interface()

    def _load_selected_interface(self) -> None:
        if not self.current_device_id:
            return
        dev = self.service.project.get_device(self.current_device_id)
        iface_id = self.iface_combo.currentData()
        if not dev or not iface_id:
            return
        iface = dev.get_interface_by_id(iface_id)
        if not iface:
            return
        self.ip_input.setText(iface.ip_address or "")
        self.mask_input.setText(iface.subnet_mask or "255.255.255.0")
        self.up_checkbox.setChecked(iface.is_up)

    def _save_general(self) -> None:
        if not self.current_device_id:
            return
        r1 = self.service.rename_device(self.current_device_id, self.name_input.text())
        r2 = self.service.set_default_gateway(self.current_device_id, self.gw_input.text())
        if not r1.success:
            QMessageBox.warning(self, "Uyarı", r1.message)
        elif not r2.success:
            QMessageBox.warning(self, "Uyarı", r2.message)
        self.state_changed.emit()

    def _save_interface(self) -> None:
        if not self.current_device_id:
            return
        iface_id = self.iface_combo.currentData()
        if not iface_id:
            return

        ip_val = self.ip_input.text().strip()
        mask_val = self.mask_input.text().strip()
        if ip_val:
            res = self.service.assign_ip(self.current_device_id, iface_id, ip_val, mask_val or "255.255.255.0")
            if not res.success:
                QMessageBox.warning(self, "IP Hatası", res.message)
                return

        self.service.set_interface_state(self.current_device_id, iface_id, self.up_checkbox.isChecked())
        self.state_changed.emit()

    def _run_auto_config(self) -> None:
        if not self.current_device_id:
            return
        pool_id = self.pool_combo.currentData() or "default_lan"
        res = self.service.auto_configure(self.current_device_id, pool_id)
        if res.success:
            QMessageBox.information(self, "Otomatik Yapılandırma", res.message)
        else:
            QMessageBox.warning(self, "Otomatik Yapılandırma", res.message)
        self.set_device(self.current_device_id)
        self.state_changed.emit()

    def _run_quick_ping(self) -> None:
        if not self.current_device_id:
            return
        target_ip = self.ping_input.text().strip()
        if not target_ip:
            return
        res = self.service.run_ping(self.current_device_id, target_ip)
        text = res.message
        if res.details:
            text += "\n\n" + "\n".join(res.details)
        if res.success:
            QMessageBox.information(self, "Sanal Ping Başarılı", text)
        else:
            QMessageBox.warning(self, "Sanal Ping Başarısız", text)
