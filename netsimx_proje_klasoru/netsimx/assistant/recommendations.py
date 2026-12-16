"""
Sorumlu: ROJİN (feature/assistant)
Akıllı Ağ Asistanı bulgu veri modeli.
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class AssistantFinding:
    severity: str  # "Yüksek", "Orta", "Düşük"
    code: str
    affected_devices: list[str] = field(default_factory=list)
    explanation: str = ""
    suggested_fix: str = ""
