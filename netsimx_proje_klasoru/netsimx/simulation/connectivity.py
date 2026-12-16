"""
Sorumlu: AZRA (feature/network-core)
Sanal ping / erişilebilirlik simülasyonu.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from core.network_project import NetworkProject


@dataclass
class PingResult:
    success: bool
    source_name: str
    destination_ip: str
    message: str
    path_names: list[str] = field(default_factory=list)
    details: list[str] = field(default_factory=list)


def run_ping(project: NetworkProject, source_device_id: str, destination_ip: str) -> PingResult:
    """
    Entegrasyon Sözleşmesi: run_ping(project, source_device_id, destination_ip) -> PingResult

    TODO (Azra):
    - Kaynak cihazın açık ve IP'li arayüzünü kontrol edin.
    - Hedef IP'ye sahip cihazı ve IP çakışmasını kontrol edin.
    - simulation/topology.py ile aktif yol kontrolü yapın.
    - Aynı subnet ise Layer-2, farklı subnet ise simulation/routing.py ile kontrol edin.
    """
    src = project.get_device(source_device_id)
    src_name = src.name if src else "Bilinmeyen"
    return PingResult(
        success=False,
        source_name=src_name,
        destination_ip=destination_ip,
        message=f"[Mock - Azra] {src_name} -> {destination_ip} ping simülasyonu Azra'nın modülü eklendiğinde aktif olacaktır.",
    )
