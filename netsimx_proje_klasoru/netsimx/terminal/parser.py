"""
Sorumlu: ESMA (feature/terminal)
Kullanıcı terminal girdisini güvenli biçimde parçalara ayırır (os.system / eval YASAK).
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ParsedCommand:
    raw: str
    tokens: list[str]


def parse_command(command_text: str) -> ParsedCommand:
    """TODO (Esma): Gerekirse tırnak içi parametreler için shlex.split ekleyin."""
    cleaned = command_text.strip()
    return ParsedCommand(raw=cleaned, tokens=cleaned.split() if cleaned else [])
