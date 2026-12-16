# NetSimX — Python Tabanlı Akıllı Ağ Simülasyon ve Yapılandırma Sistemi

**Proje Ekibi:** Şilan • Azra • Esma • Rojin  
**Proje Türü:** Windows Masaüstü Uygulaması (Python + PySide6)

Bu repository, NetSimX projesinin **GitHub ortak çalışma iskeletini** ve **Şilan'ın sorumluluğundaki tüm modüllerin** (Ana Pencere, Topoloji Çalışma Alanı, Cihaz Ekleme/Silme, Cihaz Özellik Paneli, Terminal/Asistan Panel yerleşimi, JSON Kaydet/Aç ve Arayüz Testleri) tamamlanmış sürümünü içerir.

Diğer ekip üyelerinin (Azra, Esma, Rojin) sorumluluğundaki modüller **entegrasyon sözleşmesine uygun çalışan iskelet (mock/stub)** olarak hazırlanmıştır; böylece uygulama ilk günden çalışır durumdadır ve her ekip üyesi kendi klasörüne kodunu eklediğinde ana arayüzle çakışmadan doğrudan entegre olur.

---

## Ekip Görev ve Klasör Dağılımı

| Ekip Üyesi | Branch Adı | Sorumlu Olduğu Dosya / Klasörler | Durum |
| :--- | :--- | :--- | :--- |
| **Şilan** | `feature/ui` | `main.py`, `app/`, `storage/project_io.py`, `tests/test_ui.py` | Tamamlandı |
| **Azra** | `feature/network-core` | `core/`, `simulation/`, `tests/test_addressing.py`, `tests/test_connectivity.py` | İskelet (Mock) Hazır — Geliştirilecek |
| **Esma** | `feature/terminal` | `terminal/`, `tests/test_terminal.py` | İskelet (Mock) Hazır — Geliştirilecek |
| **Rojin** | `feature/assistant` | `automation/`, `assistant/`, `tests/test_automation.py` | İskelet (Mock) Hazır — Geliştirilecek |

> **Önemli:** Çakışma (merge conflict) yaşamamak için her üye yalnızca kendi sorumlu olduğu klasörlerde değişiklik yapmalı, ortak veri modelleri (`core/`) veya servis imzaları (`core/network_service.py`) değişecekse ekipte önceden haberleşmelidir.

---

## Kurulum ve Çalıştırma (Windows)

```bash
# 1. Repoyu klonlayın
git clone <repo-linki>
cd netsimx

# 2. Sanal ortam oluşturun (önerilen)
python -m venv .venv
.venv\Scripts\activate

# 3. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 4. Uygulamayı başlatın
python main.py
```

## Testleri Çalıştırma

```bash
# Tüm testleri çalıştır
python -m unittest discover -s tests -v

# Sadece Şilan'ın arayüz ve JSON kaydet/aç testlerini çalıştır
python -m unittest tests/test_ui.py -v
```
