"""
Sorumlu: AZRA (feature/network-core)
NetworkX kullanarak topoloji grafiğini ve iki cihaz arası yolu hesaplar.
"""
from __future__ import annotations
from core.network_project import NetworkProject


def find_shortest_path(project: NetworkProject, src_id: str, dst_id: str, active_only: bool = True) -> list[str] | None:
    """
    TODO (Azra):
    1. NetworkX grafiği (nx.Graph) oluşturun.
    2. active_only=True ise kapalı (is_up=False) arayüzlü bağlantıları grafiğe eklemeyin.
    3. nx.shortest_path ile kaynak ve hedef arası en kısa cihaz ID listesini döndürün.
    """
    # Geçici Mock: Arayüz testi için doğrudan bağlantı kontrolü
    for conn in project.connections.values():
        if {conn.device_a_id, conn.device_b_id} == {src_id, dst_id}:
            return [src_id, dst_id]
    return None
