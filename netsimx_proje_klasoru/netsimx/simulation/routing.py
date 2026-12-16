"""
Sorumlu: AZRA (feature/network-core)
Farklı alt ağlar arasında Router üzerinden temel yönlendirme kontrolü.
"""
from __future__ import annotations
from dataclasses import dataclass
from core.network_project import NetworkProject


@dataclass
class RouteCheckResult:
    routable: bool
    path_device_ids: list[str]
    reason: str


def check_routed_path(project: NetworkProject, src_device_id: str, dst_device_id: str) -> RouteCheckResult:
    """
    TODO (Azra):
    Farklı alt ağdaki iki cihaz için varsayılan ağ geçidi (default gateway)
    ve aradaki Router arayüzlerinin uygunluğunu kontrol edin.
    """
    return RouteCheckResult(
        routable=False,
        path_device_ids=[],
        reason="[Mock - Azra] Yönlendirme motoru henüz bağlanmadı.",
    )
