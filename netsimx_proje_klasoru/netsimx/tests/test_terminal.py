"""Sorumlu: ESMA — Terminal komut ayrıştırma ve güvenlik testleri (Test 5)."""
import unittest
from core.network_service import NetworkService
from terminal.terminal_service import TerminalService


class TestTerminal(unittest.TestCase):
    def test_help_command_does_not_crash(self):
        svc = NetworkService()
        r1 = svc.add_device("Router", "Router1")
        term = TerminalService(svc)
        res = term.execute_command(r1.id, "help")
        self.assertTrue(res.success)


if __name__ == "__main__":
    unittest.main()
