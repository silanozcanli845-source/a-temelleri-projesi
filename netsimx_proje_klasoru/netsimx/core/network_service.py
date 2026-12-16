from __future__ import annotations
from dataclasses import dataclass
from core.device import Device, VALID_DEVICE_TYPES
from core.connection import Connection
from core.network_project import NetworkProject
from simulation.addressing import validate_ipv4_and_mask
from simulation.connectivity import run_ping as _sim_run_ping, PingResult
from automation.auto_configurator import auto_configure_device, ConfigResult
from assistant.analyzer import analyze_network as _analyze_network
from assistant.recommendations import AssistantFinding


@dataclass
class ServiceResult:
    success: bool
    message: str


class NetworkService:
    """
    Tüm ekip modüllerinin (Şilan: UI/Storage, Azra: Core/Sim, Esma: Terminal, Rojin: Auto/Assistant)
    birbiriyle konuştuğu ortak servis sözleşmesi.
    """

    def __init__(self, project: NetworkProject | None = None) -> None:
        self.project = project or NetworkProject()

    def new_project(self, name: str = "Yeni NetSimX Projesi") -> NetworkProject:
        self.project = NetworkProject(project_name=name)
        return self.project

    def _next_default_name(self, device_type: str) -> str:
        index = 1
        existing = {d.name.lower() for d in self.project.devices.values()}
        while f"{device_type}{index}".lower() in existing:
            index += 1
        return f"{device_type}{index}"

    def add_device(
        self,
        device_type: str,
        name: str | None = None,
        x: float = 120.0,
        y: float = 120.0,
    ) -> Device:
        if device_type not in VALID_DEVICE_TYPES:
            raise ValueError(f"Desteklenmeyen cihaz türü: {device_type}")
        final_name = (name or "").strip() or self._next_default_name(device_type)
        dev = Device(
            name=final_name,
            device_type=device_type,
            configuration={"default_gateway": None, "x": x, "y": y},
        )
        self.project.devices[dev.id] = dev
        return dev

    def remove_device(self, device_id: str) -> bool:
        if device_id not in self.project.devices:
            return False
        to_delete = [
            cid for cid, conn in self.project.connections.items()
            if conn.involves_device(device_id)
        ]
        for cid in to_delete:
            del self.project.connections[cid]
        del self.project.devices[device_id]
        return True

    def rename_device(self, device_id: str, new_name: str) -> ServiceResult:
        dev = self.project.get_device(device_id)
        if not dev:
            return ServiceResult(False, "Cihaz bulunamadı.")
        cleaned = new_name.strip()
        if not cleaned:
            return ServiceResult(False, "Cihaz adı boş olamaz.")
        dev.name = cleaned
        return ServiceResult(True, f"Cihaz adı '{cleaned}' olarak güncellendi.")

    def connect_devices(
        self,
        device_a_id: str,
        interface_a_id: str,
        device_b_id: str,
        interface_b_id: str,
    ) -> Connection:
        if device_a_id == device_b_id:
            raise ValueError("Bir cihaz kendi kendisine bağlanamaz.")

        dev_a = self.project.get_device(device_a_id)
        dev_b = self.project.get_device(device_b_id)
        if not dev_a or not dev_b:
            raise ValueError("Bağlanacak cihazlardan biri bulunamadı.")

        iface_a = dev_a.get_interface_by_id(interface_a_id)
        iface_b = dev_b.get_interface_by_id(interface_b_id)
        if not iface_a or not iface_b:
            raise ValueError("Seçilen arayüzlerden biri bulunamadı.")

        if self.project.get_interface_connection(device_a_id, interface_a_id):
            raise ValueError(f"{dev_a.name} üzerindeki {iface_a.name} portu zaten dolu.")
        if self.project.get_interface_connection(device_b_id, interface_b_id):
            raise ValueError(f"{dev_b.name} üzerindeki {iface_b.name} portu zaten dolu.")

        conn = Connection(
            device_a_id=device_a_id,
            interface_a_id=interface_a_id,
            device_b_id=device_b_id,
            interface_b_id=interface_b_id,
            status="up",
        )
        self.project.connections[conn.id] = conn
        return conn

    def remove_connection(self, connection_id: str) -> bool:
        if connection_id not in self.project.connections:
            return False
        del self.project.connections[connection_id]
        return True

    def get_first_free_interface(self, device_id: str):
        dev = self.project.get_device(device_id)
        if not dev:
            return None
        for iface in dev.interfaces:
            if not self.project.get_interface_connection(device_id, iface.id):
                return iface
        return None

    def assign_ip(self, device_id: str, interface_id: str, ip: str, mask: str) -> ServiceResult:
        dev = self.project.get_device(device_id)
        if not dev:
            return ServiceResult(False, "Cihaz bulunamadı.")
        iface = dev.get_interface_by_id(interface_id)
        if not iface:
            return ServiceResult(False, "Arayüz bulunamadı.")

        val = validate_ipv4_and_mask(ip, mask)
        if not val.valid:
            return ServiceResult(False, val.message)

        iface.ip_address = ip.strip()
        iface.subnet_mask = mask.strip()
        return ServiceResult(True, f"{dev.name} ({iface.name}) → {iface.ip_address}/{iface.subnet_mask} atandı.")

    def set_interface_state(self, device_id: str, interface_id: str, is_up: bool) -> ServiceResult:
        dev = self.project.get_device(device_id)
        if not dev:
            return ServiceResult(False, "Cihaz bulunamadı.")
        iface = dev.get_interface_by_id(interface_id)
        if not iface:
            return ServiceResult(False, "Arayüz bulunamadı.")
        iface.is_up = is_up
        state_text = "aktif (up)" if is_up else "kapalı (shutdown)"
        return ServiceResult(True, f"{dev.name} ({iface.name}) durumu: {state_text}.")

    def set_default_gateway(self, device_id: str, gateway: str | None) -> ServiceResult:
        dev = self.project.get_device(device_id)
        if not dev:
            return ServiceResult(False, "Cihaz bulunamadı.")
        if not gateway or not gateway.strip():
            dev.default_gateway = None
            return ServiceResult(True, f"{dev.name} varsayılan ağ geçidi temizlendi.")
        val = validate_ipv4_and_mask(gateway.strip(), "255.255.255.0")
        if not val.valid and "Geçersiz IPv4" in val.message:
            return ServiceResult(False, val.message)
        dev.default_gateway = gateway.strip()
        return ServiceResult(True, f"{dev.name} varsayılan ağ geçidi: {dev.default_gateway}")

    def run_ping(self, source_device_id: str, destination_ip: str) -> PingResult:
        return _sim_run_ping(self.project, source_device_id, destination_ip)

    def auto_configure(self, device_id: str, pool_id: str = "default_lan") -> ConfigResult:
        return auto_configure_device(self.project, device_id, pool_id)

    def analyze_network(self) -> list[AssistantFinding]:
        return _analyze_network(self.project)
