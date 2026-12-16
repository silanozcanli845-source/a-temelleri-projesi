from __future__ import annotations
from dataclasses import dataclass, field
import uuid


@dataclass
class Connection:
    """Ortak Veri Modeli: İki cihazın belirli portları arasındaki sanal bağlantı."""
    device_a_id: str
    interface_a_id: str
    device_b_id: str
    interface_b_id: str
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: str = "up"

    def involves_device(self, device_id: str) -> bool:
        return self.device_a_id == device_id or self.device_b_id == device_id

    def involves_interface(self, device_id: str, interface_id: str) -> bool:
        return (
            (self.device_a_id == device_id and self.interface_a_id == interface_id)
            or (self.device_b_id == device_id and self.interface_b_id == interface_id)
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "device_a_id": self.device_a_id,
            "interface_a_id": self.interface_a_id,
            "device_b_id": self.device_b_id,
            "interface_b_id": self.interface_b_id,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Connection":
        return cls(
            id=data["id"],
            device_a_id=data["device_a_id"],
            interface_a_id=data["interface_a_id"],
            device_b_id=data["device_b_id"],
            interface_b_id=data["interface_b_id"],
            status=data.get("status", "up"),
        )
