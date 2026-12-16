"""
Sorumlu: ŞİLAN (feature/ui)
Topoloji projesini JSON biçiminde kaydetme ve tekrar yükleme modülü (FR-13).
"""
from __future__ import annotations
import json
from pathlib import Path
from core.network_project import NetworkProject


REQUIRED_KEYS = ("project_name", "devices", "connections")


def save_project(project: NetworkProject, file_path: str | Path) -> Path:
    """NetworkProject nesnesini UTF-8 JSON dosyası olarak kaydeder."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = project.to_dict()
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def load_project(file_path: str | Path) -> NetworkProject:
    """JSON dosyasını doğrular ve NetworkProject nesnesine dönüştürür."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Proje dosyası bulunamadı: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Geçersiz proje dosyası biçimi: kök yapı JSON nesnesi olmalıdır.")

    for key in REQUIRED_KEYS:
        if key not in data:
            raise ValueError(f"Proje dosyasında zorunlu alan eksik: '{key}'")

    return NetworkProject.from_dict(data)
