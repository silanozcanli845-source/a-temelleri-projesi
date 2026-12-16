# GitHub Ekip Çalışma Kılavuzu (NetSimX)

Bu dosya, **Azra**, **Esma** ve **Rojin**'in kendi görevlerini projeye çakışmasız şekilde ekleyebilmesi için hazırlanmıştır.

## 1. İlk Kurulum ve Kendi Branch'ini Oluşturma

```bash
git clone <repo-linki>
cd netsimx

# Kendi branch'inizi oluşturup geçin:
# Azra için:  git checkout -b feature/network-core
# Esma için:  git checkout -b feature/terminal
# Rojin için: git checkout -b feature/assistant
```

## 2. Kim Hangi Dosyaları Dolduracak?

Kod içinde `# TODO (Azra):`, `# TODO (Esma):` ve `# TODO (Rojin):` etiketleriyle tam olarak hangi fonksiyonların doldurulacağı işaretlenmiştir. **Fonksiyon isimlerini ve dönüş tiplerini değiştirmeyin** — arayüz (`app/`) doğrudan bu imzaları çağırır.

* **Azra (`simulation/` ve `core/`):**
  * `simulation/addressing.py` → IPv4/subnet doğrulama ve aynı alt ağ hesabı
  * `simulation/topology.py` → NetworkX grafiği ve yol bulma
  * `simulation/routing.py` → Router üzerinden farklı alt ağ yönlendirmesi
  * `simulation/connectivity.py` → `run_ping(project, source_device_id, destination_ip) -> PingResult`
* **Esma (`terminal/`):**
  * `terminal/parser.py` → Komut metnini güvenli parçalama
  * `terminal/commands.py` → `help`, `show`, `enable`, `configure terminal`, `hostname`, `interface`, `ip address`, `shutdown`, `no shutdown`, `ping`, `exit`
  * `terminal/terminal_service.py` → `execute_command(device_id, command_text) -> CommandResult`
* **Rojin (`automation/` ve `assistant/`):**
  * `automation/ip_allocator.py` → Havuzdan boş IP bulma
  * `automation/auto_configurator.py` → `auto_configure_device(project, device_id, pool_id) -> ConfigResult`
  * `assistant/rules.py` → IP çakışması, subnet uyumsuzluğu, kapalı arayüz, yol yok, eksik gateway kuralları
  * `assistant/analyzer.py` → `analyze_network(project) -> list[AssistantFinding]`

## 3. Değişiklikleri GitHub'a Gönderme (Pull Request)

```bash
git status
git add .
git commit -m "feat(terminal): show ve ip address komutlari eklendi"
git push -u origin <kendi-branch-adin>
```

Ardından GitHub üzerinden `main` dalına **Pull Request (PR)** açın; Şilan veya başka bir ekip üyesi kontrol edip onayladıktan sonra birleştirilecektir.
