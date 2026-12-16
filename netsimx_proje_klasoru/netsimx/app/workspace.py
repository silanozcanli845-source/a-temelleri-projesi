"""
Sorumlu: ŞİLAN (feature/ui)
Topoloji çalışma alanı: sürüklenebilir cihaz kutuları, bağlantı çizgileri,
seçim ve kablo bağlama etkileşimleri.
"""
from __future__ import annotations
from PySide6.QtCore import Qt, Signal, QPointF
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QGraphicsView,
)
from core.device import Device
from core.network_service import NetworkService


DEVICE_COLORS = {
    "PC": "#2563EB",
    "Server": "#0F766E",
    "Switch": "#1D4ED8",
    "Router": "#1E3A8A",
}

DEVICE_BADGES = {
    "PC": "PC",
    "Server": "SRV",
    "Switch": "SW",
    "Router": "RTR",
}


class DeviceNodeItem(QGraphicsRectItem):
    """Topoloji çalışma alanında sürüklenebilir cihaz kutusu."""

    def __init__(self, device: Device, workspace: "TopologyWorkspace") -> None:
        super().__init__(0, 0, 118, 72)
        self.device_id = device.id
        self.workspace = workspace

        self.setPos(
            float(device.configuration.get("x", 100.0)),
            float(device.configuration.get("y", 100.0)),
        )
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setZValue(2)

        color = QColor(DEVICE_COLORS.get(device.device_type, "#1E40AF"))
        self.setBrush(QBrush(color))
        self.setPen(QPen(QColor("#E2E8F0"), 2))

        self.badge_text = QGraphicsSimpleTextItem(DEVICE_BADGES.get(device.device_type, "DEV"), self)
        self.badge_text.setBrush(QBrush(QColor("#BFDBFE")))
        self.badge_text.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        self.badge_text.setPos(8, 6)

        self.name_text = QGraphicsSimpleTextItem(device.name, self)
        self.name_text.setBrush(QBrush(QColor("#FFFFFF")))
        self.name_text.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.name_text.setPos(8, 23)

        first_ip = next((i.ip_address for i in device.interfaces if i.ip_address), "IP atanmadı")
        self.ip_text = QGraphicsSimpleTextItem(first_ip, self)
        self.ip_text.setBrush(QBrush(QColor("#DBEAFE")))
        self.ip_text.setFont(QFont("Consolas", 8))
        self.ip_text.setPos(8, 46)

    def center_point(self) -> QPointF:
        return self.pos() + QPointF(self.rect().width() / 2, self.rect().height() / 2)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self.workspace.on_node_moved(self.device_id, self.pos().x(), self.pos().y())
        return super().itemChange(change, value)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self.workspace.on_node_clicked(self.device_id)


class TopologyWorkspace(QGraphicsView):
    """Ağ cihazlarının ve bağlantılarının çizildiği etkileşimli çalışma alanı."""

    device_selected = Signal(str)
    connect_pair_chosen = Signal(str, str)

    def __init__(self, service: NetworkService) -> None:
        super().__init__()
        self.service = service
        self.scene = QGraphicsScene(self)
        self.scene.setSceneRect(0, 0, 1400, 900)
        self.setScene(self.scene)

        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setBackgroundBrush(QBrush(QColor("#0F172A")))
        self.setDragMode(QGraphicsView.DragMode.NoDrag)

        self._node_items: dict[str, DeviceNodeItem] = {}
        self._link_items: list[tuple[str, QGraphicsLineItem]] = []
        self._connect_mode: bool = False
        self._pending_connect_device_id: str | None = None

    def set_connect_mode(self, enabled: bool) -> None:
        self._connect_mode = enabled
        self._pending_connect_device_id = None
        self.setCursor(Qt.CursorShape.CrossCursor if enabled else Qt.CursorShape.ArrowCursor)

    def refresh(self) -> None:
        self.scene.clear()
        self._node_items.clear()
        self._link_items.clear()

        for dev in self.service.project.devices.values():
            node = DeviceNodeItem(dev, self)
            self.scene.addItem(node)
            self._node_items[dev.id] = node

        self._redraw_links()

    def _redraw_links(self) -> None:
        for _, line in self._link_items:
            if line.scene() == self.scene:
                self.scene.removeItem(line)
        self._link_items.clear()

        for conn_id, conn in self.service.project.connections.items():
            node_a = self._node_items.get(conn.device_a_id)
            node_b = self._node_items.get(conn.device_b_id)
            if not node_a or not node_b:
                continue

            dev_a = self.service.project.get_device(conn.device_a_id)
            dev_b = self.service.project.get_device(conn.device_b_id)
            iface_a = dev_a.get_interface_by_id(conn.interface_a_id) if dev_a else None
            iface_b = dev_b.get_interface_by_id(conn.interface_b_id) if dev_b else None

            is_active = bool(conn.status == "up" and iface_a and iface_b and iface_a.is_up and iface_b.is_up)
            pen = QPen(QColor("#22C55E") if is_active else QColor("#EF4444"), 3)
            if not is_active:
                pen.setStyle(Qt.PenStyle.DashLine)

            p1 = node_a.center_point()
            p2 = node_b.center_point()
            line = self.scene.addLine(p1.x(), p1.y(), p2.x(), p2.y(), pen)
            line.setZValue(1)
            self._link_items.append((conn_id, line))

    def on_node_moved(self, device_id: str, x: float, y: float) -> None:
        dev = self.service.project.get_device(device_id)
        if dev:
            dev.configuration["x"] = round(x, 1)
            dev.configuration["y"] = round(y, 1)
        self._redraw_links()

    def on_node_clicked(self, device_id: str) -> None:
        if self._connect_mode:
            if self._pending_connect_device_id is None:
                self._pending_connect_device_id = device_id
            elif self._pending_connect_device_id != device_id:
                first = self._pending_connect_device_id
                self._pending_connect_device_id = None
                self.connect_pair_chosen.emit(first, device_id)
        self.device_selected.emit(device_id)
