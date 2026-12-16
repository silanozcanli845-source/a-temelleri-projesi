"""
Sorumlu: ESMA (feature/terminal)
Desteklenen komut kümesi: help, show devices, show interfaces, show ip interface brief,
enable, configure terminal, hostname, interface, ip address, no shutdown, shutdown, ping, exit.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class CommandResult:
    success: bool
    output: str
    prompt: str
    state_changed: bool = False
