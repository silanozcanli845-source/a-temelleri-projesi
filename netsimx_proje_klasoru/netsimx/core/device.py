from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
import uuid
from core.interface import NetworkInterface


VALID_DEVICE_TYPES = ("PC", "Switch", "Router", "Server")


def default_interfaces_for(device_type: str) -> list[NetworkInterface]:
    """Cihaz türüne göre varsayılan port listesini oluşturur."""
    if device_type in ("PC", "Server"):
        return [NetworkInterface(name="eth0", is_up=True)]
    if device_type == "Router":
        return [
            NetworkInterface(name="Gig0/0", is_up=True),
            NetworkInterface(name="Gig0/1", is_up=True),
            NetworkInterface(name="Gig0/2", is_up=True),
        ]
    if device_type == "Switch":
        return [NetworkInterface(name=f"Fa0/{i}", is_up=True) for i in range(1, 9)]
    return [NetworkInterface(name="eth0", is_up=True)]


@dataclass
class Device:
    """Ortak Veri Modeli: Sanal ağ cihazı (PC, Switch, Router, Server)."""
    name: str
    device_type: str
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    interfaces: list[NetworkInterface] = field(default_factory=list)
    status: str = "active"
    configuration: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.device_type not in VALID_DEVICE_TYPES:
            raise ValueError(f"Geçersiz cihaz türü: {self.device_type}")
        if not self.interfaces:
            self.interfaces = default_interfaces_for(self.device_type)
        self.configuration.setdefault("default_gateway", None)
        self.configuration.setdefault("x", 100.0)
        self.configuration.setdefault("y", 100.0)

    def get_interface_by_id(self, interface_id: str) -> NetworkInterface | None:
        for iface in self.interfaces:
            if iface.id == interface_id:
                return iface
        return None

    def get_interface_by_name(self, name: str) -> NetworkInterface | None:
        target = name.strip().lower()
        for iface in self.interfaces:
            if iface.name.lower() == target:
                return iface
        return None

    @property
    def default_gateway(self) -> str | None:
        return self.configuration.get("default_gateway")

    @default_gateway.setter
    def default_gateway(self, value: str | None) -> None:
        self.configuration["default_gateway"] = value

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "device_type": self.device_type,
            "interfaces": [iface.to_dict() for iface in self.interfaces],
            "status": self.status,
            "configuration": dict(self.configuration),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Device":
        interfaces = [NetworkInterface.from_dict(i) for i in data.get("interfaces", [])]
        return cls(
            id=data["id"],
            name=data["name"],
            device_type=data["device_type"],
            interfaces=interfaces,
            status=data.get("status", "active"),
            configuration=dict(data.get("configuration", {})),
        )
