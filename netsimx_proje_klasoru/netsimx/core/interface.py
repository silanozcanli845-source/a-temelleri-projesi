from __future__ import annotations
from dataclasses import dataclass, field
import uuid
import random


def _generate_mac() -> str:
    octets = [0x02, random.randint(0, 255), random.randint(0, 255),
              random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)]
    return ":".join(f"{o:02X}" for o in octets)


@dataclass
class NetworkInterface:
    """Ortak Veri Modeli: Bir ağ cihazının tek bir arayüzünü/portunu temsil eder."""
    name: str
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    mac_address: str = field(default_factory=_generate_mac)
    ip_address: str | None = None
    subnet_mask: str | None = None
    is_up: bool = True

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "mac_address": self.mac_address,
            "ip_address": self.ip_address,
            "subnet_mask": self.subnet_mask,
            "is_up": self.is_up,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "NetworkInterface":
        return cls(
            id=data["id"],
            name=data["name"],
            mac_address=data.get("mac_address", _generate_mac()),
            ip_address=data.get("ip_address"),
            subnet_mask=data.get("subnet_mask"),
            is_up=data.get("is_up", True),
        )
