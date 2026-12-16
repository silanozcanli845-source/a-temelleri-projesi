"""
Sorumlu: ROJİN (feature/assistant)
Yeni veya seçili uç cihaza (PC/Server) otomatik IP yapılandırması uygular.
"""
from __future__ import annotations
from dataclasses import dataclass
from core.network_project import NetworkProject


@dataclass
class ConfigResult:
    success: bool
    message: str
    assigned_ip: str | None = None
    subnet_mask: str | None = None
    gateway: str | None = None


def auto_configure_device(project: NetworkProject, device_id: str, pool_id: str = "default_lan") -> ConfigResult:
    """
    Entegrasyon Sözleşmesi: auto_configure_device(project, device_id, pool_id) -> ConfigResult

    TODO (Rojin):
    - Yalnızca PC ve Server için izin verin; Router/Switch için açıklayıcı hata dönün.
    - automation/ip_allocator.py ile boş IP alıp cihazın arayüzüne atayın ve is_up=True yapın.
    """
    dev = project.get_device(device_id)
    if not dev:
        return ConfigResult(False, "Cihaz bulunamadı.")
    return ConfigResult(
        False,
        f"[Mock - Rojin] {dev.name} için otomatik IP yapılandırması Rojin'in modülü eklendiğinde aktif olacaktır.",
    )
