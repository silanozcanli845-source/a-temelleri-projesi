"""
Sorumlu: ROJİN (feature/assistant)
IP havuzu yönetimi ve çakışmayan ilk boş IPv4 adresini bulma.
"""
from __future__ import annotations
from core.network_project import NetworkProject


def allocate_next_free_ip(project: NetworkProject, pool_id: str) -> tuple[str | None, str | None, str | None, str]:
    """
    TODO (Rojin):
    1. project.ip_pools[pool_id] havuzunu okuyun.
    2. Ağ adresi, broadcast, gateway ve projede kullanılmış IP'leri hariç tutun.
    3. İlk boş (ip, mask, gateway, mesaj) dörtlüsünü döndürün.
    """
    return None, None, None, "[Mock - Rojin] IP havuzu dağıtıcısı henüz bağlanmadı."
