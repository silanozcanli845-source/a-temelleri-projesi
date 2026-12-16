"""
Sorumlu: ROJİN (feature/assistant)
Arayüzdeki AssistantPanel bu fonksiyonu çağırır.
"""
from __future__ import annotations
from core.network_project import NetworkProject
from assistant.recommendations import AssistantFinding
from assistant.rules import run_all_rules


def analyze_network(project: NetworkProject) -> list[AssistantFinding]:
    """
    Entegrasyon Sözleşmesi: analyze_network(project) -> list[AssistantFinding]
    TODO (Rojin): Kuralları çalıştırıp önem derecesine göre sıralayarak döndürün.
    """
    findings = run_all_rules(project)
    if not findings and project.devices:
        return [
            AssistantFinding(
                severity="Düşük",
                code="ASSISTANT_READY",
                affected_devices=[],
                explanation="[Mock - Rojin] Akıllı Ağ Asistanı arayüze bağlı. Rojin kuralları (assistant/rules.py) eklediğinde gerçek hata analizleri burada listelenecektir.",
                suggested_fix="assistant/rules.py dosyasına 5 analiz kuralını ekleyin.",
            )
        ]
    return findings
