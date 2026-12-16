"""Sorumlu: AZRA — IPv4 ve subnet birim testleri."""
import unittest
from simulation.addressing import validate_ipv4_and_mask, are_in_same_subnet


class TestAddressing(unittest.TestCase):
    def test_valid_ipv4(self):
        self.assertTrue(validate_ipv4_and_mask("192.168.10.2", "255.255.255.0").valid)

    def test_same_subnet(self):
        self.assertTrue(are_in_same_subnet("192.168.10.2", "255.255.255.0", "192.168.10.5", "255.255.255.0"))


if __name__ == "__main__":
    unittest.main()
