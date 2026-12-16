"""
Sorumlu: AZRA (feature/network-core)
Bu dosya IPv4 adres doğrulama ve alt ağ (subnet) hesaplamaları içindir.
Şu an arayüzün sorunsuz çalışması için temel doğrulama aktiftir.
"""
from __future__ import annotations
import ipaddress
from dataclasses import dataclass


@dataclass
class ValidationResult:
    valid: bool
    message: str


def validate_ipv4_and_mask(ip: str, mask: str) -> ValidationResult:
    """IPv4 adresi ve subnet maskesinin geçerliliğini kontrol eder."""
    # TODO (Azra): Gerekirse özel sınıf/CIDR kuralları ve ek kontrolleri genişletin.
    try:
        ip_obj = ipaddress.IPv4Address(ip.strip())
    except ValueError:
        return ValidationResult(False, f"Geçersiz IPv4 adresi: '{ip}'")

    try:
        iface = ipaddress.IPv4Interface(f"{ip.strip()}/{mask.strip()}")
    except ValueError:
        return ValidationResult(False, f"Geçersiz subnet maskesi: '{mask}'")

    net = iface.network
    if net.prefixlen < 31 and ip_obj in (net.network_address, net.broadcast_address):
        return ValidationResult(False, f"{ip} ağ veya broadcast adresidir, cihaza atanamaz.")
    return ValidationResult(True, "Geçerli IPv4 yapılandırması.")


def are_in_same_subnet(ip1: str, mask1: str, ip2: str, mask2: str) -> bool:
    """İki cihazın aynı alt ağda olup olmadığını hesaplar."""
    # TODO (Azra): Alt ağ karşılaştırma testlerini (tests/test_addressing.py) doğrulayın.
    try:
        n1 = ipaddress.IPv4Interface(f"{ip1.strip()}/{mask1.strip()}").network
        n2 = ipaddress.IPv4Interface(f"{ip2.strip()}/{mask2.strip()}").network
        return n1 == n2
    except ValueError:
        return False
