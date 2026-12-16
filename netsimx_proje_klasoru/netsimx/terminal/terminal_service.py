"""
Sorumlu: ESMA (feature/terminal)
Arayüzdeki TerminalPanel doğrudan bu sınıftaki execute_command ve get_prompt metodlarını çağırır.
"""
from __future__ import annotations
from core.network_service import NetworkService
from terminal.parser import parse_command
from terminal.commands import CommandResult


class TerminalService:
    """Entegrasyon Sözleşmesi: execute_command(device_id, command_text) -> CommandResult"""

    def __init__(self, network_service: NetworkService) -> None:
        self.network_service = network_service

    def get_prompt(self, device_id: str) -> str:
        dev = self.network_service.project.get_device(device_id)
        return f"{dev.name}>" if dev else "NetSimX>"

    def execute_command(self, device_id: str, command_text: str) -> CommandResult:
        """
        TODO (Esma):
        1. parse_command(command_text) ile komutu ayrıştırın.
        2. Cihaz bazlı oturum (user / privileged / config / config-if) yönetin.
        3. Komutları self.network_service üzerinden çalıştırın.
        4. Değişiklik olduysa CommandResult(..., state_changed=True) döndürün (arayüz otomatik yenilenir).
        """
        dev = self.network_service.project.get_device(device_id)
        prompt = self.get_prompt(device_id)
        parsed = parse_command(command_text)

        if not dev:
            return CommandResult(False, "Önce bir cihaz seçmelisiniz.", "NetSimX>")

        if parsed.tokens and parsed.tokens[0].lower() == "help":
            return CommandResult(
                True,
                "Planlanan komutlar: help, show devices, show interfaces, show ip interface brief, "
                "enable, configure terminal, hostname, interface, ip address, shutdown, no shutdown, ping, exit.\n"
                "[Mock - Esma] Komut yorumlayıcı Esma tarafından bu modüle eklenecektir.",
                prompt,
            )

        return CommandResult(
            False,
            f"[Mock - Esma] '{parsed.raw}' komutu henüz tanımlanmadı. ('help' yazabilirsiniz)",
            prompt,
        )

    def reset_sessions(self) -> None:
        """Yeni proje açıldığında terminal oturumlarını sıfırlar."""
        pass
