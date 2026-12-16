"""
Sorumlu: ŞİLAN (feature/ui)
Ana pencere, cihaz ekleme/silme, cihaz özellik paneli ve JSON kaydet/aç testleri.
"""
import os
import tempfile
import unittest
from pathlib import Path

from core.network_service import NetworkService
from storage.project_io import save_project, load_project

try:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from app.main_window import MainWindow
    HAS_PYSIDE6 = True
except ImportError:
    HAS_PYSIDE6 = False


class TestJsonSaveAndLoad(unittest.TestCase):
    """FR-13 & Test 6: Topolojinin JSON olarak kaydedilip geri yüklenmesi."""

    def test_save_and_load_preserves_devices_connections_and_ip(self):
        svc = NetworkService()
        pc1 = svc.add_device("PC", "PC1", x=150, y=220)
        sw1 = svc.add_device("Switch", "Switch1", x=350, y=220)
        svc.connect_devices(pc1.id, pc1.interfaces[0].id, sw1.id, sw1.interfaces[0].id)
        svc.assign_ip(pc1.id, pc1.interfaces[0].id, "192.168.10.2", "255.255.255.0")
        svc.set_default_gateway(pc1.id, "192.168.10.1")

        with tempfile.TemporaryDirectory() as tmp:
            file_path = Path(tmp) / "topoloji.json"
            save_project(svc.project, file_path)
            loaded = load_project(file_path)

            self.assertEqual(len(loaded.devices), 2)
            self.assertEqual(len(loaded.connections), 1)
            loaded_pc = loaded.get_device(pc1.id)
            self.assertIsNotNone(loaded_pc)
            self.assertEqual(loaded_pc.name, "PC1")
            self.assertEqual(loaded_pc.interfaces[0].ip_address, "192.168.10.2")
            self.assertEqual(loaded_pc.default_gateway, "192.168.10.1")
            self.assertEqual(loaded_pc.configuration["x"], 150)

    def test_load_missing_file_raises_error(self):
        with self.assertRaises(FileNotFoundError):
            load_project("olmayan_dosya_12345.json")

    def test_load_invalid_json_structure_raises_value_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_path = Path(tmp) / "bozuk.json"
            bad_path.write_text('{"sadece_baslik": "eksik"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_project(bad_path)


class TestDeviceAddDeleteAndPropertiesLogic(unittest.TestCase):
    """Arayüz olaylarının arkasındaki cihaz ekleme, silme ve özellik güncelleme akışları."""

    def test_add_rename_and_delete_device(self):
        svc = NetworkService()
        pc1 = svc.add_device("PC")
        r1 = svc.add_device("Router")
        svc.connect_devices(pc1.id, pc1.interfaces[0].id, r1.id, r1.interfaces[0].id)

        self.assertEqual(len(svc.project.devices), 2)
        self.assertEqual(len(svc.project.connections), 1)

        rename_res = svc.rename_device(pc1.id, "OgrenciPC")
        self.assertTrue(rename_res.success)
        self.assertEqual(svc.project.get_device(pc1.id).name, "OgrenciPC")

        # Cihaz silinince ona bağlı kablo da silinmeli
        self.assertTrue(svc.remove_device(pc1.id))
        self.assertEqual(len(svc.project.devices), 1)
        self.assertEqual(len(svc.project.connections), 0)


@unittest.skipUnless(HAS_PYSIDE6, "PySide6 kurulu değil; GUI widget testleri atlandı.")
class TestMainWindowUI(unittest.TestCase):
    """PySide6 Ana Pencere, Topoloji Alanı, Özellik Paneli ve JSON Kaydet/Aç GUI testleri."""

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.win = MainWindow()

    def tearDown(self):
        self.win.close()

    def test_window_title_and_panels_exist(self):
        self.assertIn("NetSimX", self.win.windowTitle())
        self.assertIsNotNone(self.win.workspace)
        self.assertIsNotNone(self.win.properties_panel)
        self.assertIsNotNone(self.win.terminal_panel)
        self.assertIsNotNone(self.win.assistant_panel)

    def test_add_and_delete_device_via_window(self):
        dev = self.win.add_device_action("PC")
        self.assertEqual(len(self.win.service.project.devices), 1)
        self.assertEqual(self.win.selected_device_id, dev.id)
        self.assertEqual(self.win.properties_panel.name_input.text(), dev.name)

        self.assertTrue(self.win.delete_selected_device())
        self.assertEqual(len(self.win.service.project.devices), 0)
        self.assertIsNone(self.win.selected_device_id)

    def test_properties_panel_updates_ip_and_name(self):
        dev = self.win.add_device_action("Server")
        self.win.properties_panel.name_input.setText("WebSunucu")
        self.win.properties_panel.gw_input.setText("192.168.10.1")
        self.win.properties_panel._save_general()

        self.win.properties_panel.ip_input.setText("192.168.10.50")
        self.win.properties_panel.mask_input.setText("255.255.255.0")
        self.win.properties_panel._save_interface()

        updated = self.win.service.project.get_device(dev.id)
        self.assertEqual(updated.name, "WebSunucu")
        self.assertEqual(updated.default_gateway, "192.168.10.1")
        self.assertEqual(updated.interfaces[0].ip_address, "192.168.10.50")

    def test_save_and_reload_project_from_main_window(self):
        dev = self.win.add_device_action("Router")
        with tempfile.TemporaryDirectory() as tmp:
            p = str(Path(tmp) / "ui_test.json")
            self.win.save_project_to_path(p)
            self.win.new_project()
            self.assertEqual(len(self.win.service.project.devices), 0)

            self.win.load_project_from_path(p)
            self.assertEqual(len(self.win.service.project.devices), 1)
            self.assertIn(dev.id, self.win.service.project.devices)


if __name__ == "__main__":
    unittest.main()
