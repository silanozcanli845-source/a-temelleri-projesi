from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from core.device import Device
from core.connection import Connection


def default_ip_pools() -> dict[str, dict[str, Any]]:
    return {
        "default_lan": {
            "id": "default_lan",
            "name": "Varsayılan LAN (192.168.10.0/24)",
            "cidr": "192.168.10.0/24",
            "gateway": "192.168.10.1",
        },
        "secondary_lan": {
            "id": "secondary_lan",
            "name": "İkinci Alt Ağ (192.168.20.0/24)",
            "cidr": "192.168.20.0/24",
            "gateway": "192.168.20.1",
        },
    }


@dataclass
class NetworkProject:
    """Ortak Veri Modeli: Tüm cihazları, bağlantıları ve IP havuzlarını tutar."""
    project_name: str = "Yeni NetSimX Projesi"
    devices: dict[str, Device] = field(default_factory=dict)
    connections: dict[str, Connection] = field(default_factory=dict)
    ip_pools: dict[str, dict[str, Any]] = field(default_factory=default_ip_pools)
    settings: dict[str, Any] = field(default_factory=lambda: {"auto_analyze": True})

    def get_device(self, device_id: str) -> Device | None:
        return self.devices.get(device_id)

    def get_device_by_name(self, name: str) -> Device | None:
        target = name.strip().lower()
        for dev in self.devices.values():
            if dev.name.lower() == target:
                return dev
        return None

    def get_interface_connection(self, device_id: str, interface_id: str) -> Connection | None:
        for conn in self.connections.values():
            if conn.involves_interface(device_id, interface_id):
                return conn
        return None

    def to_dict(self) -> dict:
        return {
            "project_name": self.project_name,
            "devices": [dev.to_dict() for dev in self.devices.values()],
            "connections": [conn.to_dict() for conn in self.connections.values()],
            "ip_pools": self.ip_pools,
            "settings": self.settings,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "NetworkProject":
        project = cls(
            project_name=data.get("project_name", "NetSimX Projesi"),
            ip_pools=data.get("ip_pools", default_ip_pools()),
            settings=data.get("settings", {"auto_analyze": True}),
        )
        for d in data.get("devices", []):
            dev = Device.from_dict(d)
            project.devices[dev.id] = dev
        for c in data.get("connections", []):
            conn = Connection.from_dict(c)
            project.connections[conn.id] = conn
        return project
