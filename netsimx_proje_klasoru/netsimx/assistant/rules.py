"""
Sorumlu: ROJİN (feature/assistant)
Kural 1: IP Çakışması
Kural 2: Subnet Uyumsuzluğu
Kural 3: Kapalı Arayüz (shutdown)
Kural 4: Fiziksel/Sanal Bağlantı Yok
Kural 5: Eksik/Hatalı Varsayılan Ağ Geçidi
"""
from __future__ import annotations
from core.network_project import NetworkProject
from assistant.recommendations import AssistantFinding


def run_all_rules(project: NetworkProject) -> list[AssistantFinding]:
    """TODO (Rojin): 5 analiz kuralını ayrı fonksiyonlar olarak yazıp sonuçları burada toplayın."""
    return []
