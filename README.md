# BLUETTI Local Wi-Fi — Community Fork

[🇺🇦 Українська](#-українська) · [🇬🇧 English](#-english) · [🇮🇹 Italiano](#-italiano)

Unofficial community fork of [`citroale90/ha-bluetti-local`](https://github.com/citroale90/ha-bluetti-local), based on original **v0.5.1**.

---

## 🇺🇦 Українська

Неофіційний форк інтеграції **BLUETTI Local Wi-Fi** для Home Assistant (на базі оригінальної версії **v0.5.1** від `citroale90`).

**Вже прийнятий внесок в оригінальну інтеграцію:**
- [PR #3](https://github.com/citroale90/ha-bluetti-local/pull/3) (починаючи з `v0.5.0`):
  - Підтримка моделі `PR30V2`
  - Базова архітектура хмарного проксі
  - Українська локалізація

### Останні зміни (`0.5.1-fork.1`):
- **Прогресивний Cloud Watchdog**: автоматичне перепідключення до хмарного сервера BLUETTI після обривів за заданою послідовністю пауз у хвилинах (вимкнено за замовчуванням).
- **Швидший та безпечніший хмарний міст**: вимкнено буферизацію пакетів (`TCP_NODELAY`) та додано блокування запису (`write locking`).
- **Сенсор `Cloud Proxy` (діагностика)**: окрема діагностична сутність (вимкнена за замовчуванням), що показує стан проксі, віддалений сервер, пінг у мс та час останньої публікації без засмічення історії БД.
- **Виправлення**: приховано порожні хмарні атрибути до отримання даних (усунуто хибні мітки часу `1970` року).

📖 **Повний список змін:** [`CHANGELOG.md`](CHANGELOG.md)

### Встановлення через HACS:
1. У HACS відкрийте **Користувацькі репозиторії (Custom repositories)**.
2. Додайте `https://github.com/SteAltHAux/ha-bluetti-local` і виберіть категорію **Інтеграція (Integration)**.
3. Завантажте **BLUETTI Local Wi-Fi**, перезапустіть Home Assistant та налаштуйте інтеграцію.

> **УВАГА — ВИКОРИСТОВУЙТЕ НА ВЛАСНИЙ РИЗИК (USE AT YOUR OWN RISK):**
> При увімкненні хмарного проксі зовнішні команди з офіційного застосунку BLUETTI (керування виходами AC/DC, зміна параметрів або оновлення прошивки) більше не блокуються. Автор форку **не несе жодної відповідальності** за можливе пошкодження обладнання, вихід пристрою з ладу, втрату гарантії чи проблеми з обліковим записом.

📚 **Повна оригінальна документація:** [Українською (`README.uk.md`)](README.uk.md) · [English (`README.en.md`)](README.en.md) · [Italiano (`README.it.md`)](README.it.md)

---

## 🇬🇧 English

Unofficial community fork of **BLUETTI Local Wi-Fi** for Home Assistant (based on original **v0.5.1** by `citroale90`).

**Upstream contributions already made:**
- [PR #3](https://github.com/citroale90/ha-bluetti-local/pull/3) (since `v0.5.0`):
  - `PR30V2` model support
  - Base cloud proxy architecture
  - Ukrainian localization

### Latest changes (`0.5.1-fork.1`):
- **Progressive Cloud Watchdog**: automatically reconnects to the BLUETTI cloud server after connection drops using a configurable sequence of delays in minutes (disabled by default).
- **Faster & Safer Cloud Bridge**: disabled packet buffering (`TCP_NODELAY`) and added write locking to prevent socket conflicts.
- **Cloud Proxy Sensor (diagnostic)**: standalone diagnostic entity (disabled by default) showing proxy state, remote server address, server ping (ms), and last cloud publication time without bloating recorder history.
- **Bug Fix**: hides empty cloud attributes until data is received, preventing invalid `1970` timestamps.

📖 **Full changelog:** [`CHANGELOG.md`](CHANGELOG.md)

### Installation via HACS:
1. Open HACS and go to **Custom repositories**.
2. Add `https://github.com/SteAltHAux/ha-bluetti-local` with category **Integration**.
3. Download **BLUETTI Local Wi-Fi**, restart Home Assistant, and configure the integration.

> **DISCLAIMER — USE AT YOUR OWN RISK:**
> When the cloud proxy is enabled, external commands from the official BLUETTI mobile app (such as AC/DC switching, settings changes, or OTA firmware updates) are no longer blocked. The author of this fork assumes **no responsibility or liability** for any hardware damage, bricked devices, warranty voiding, or account issues resulting from the use of this software.

📚 **Full original documentation:** [English (`README.en.md`)](README.en.md) · [Українська (`README.uk.md`)](README.uk.md) · [Italiano (`README.it.md`)](README.it.md)

---

## 🇮🇹 Italiano

Fork non ufficiale della community di **BLUETTI Local Wi-Fi** per Home Assistant (basato sulla versione originale **v0.5.1** di `citroale90`).

**Contributi già integrati nell'originale:**
- [PR #3](https://github.com/citroale90/ha-bluetti-local/pull/3) (dalla `v0.5.0`):
  - Supporto per il modello `PR30V2`
  - Architettura base del proxy cloud
  - Traduzione in ucraino

### Ultime modifiche (`0.5.1-fork.1`):
- **Progressive Cloud Watchdog**: riconnessione automatica al server cloud BLUETTI dopo le disconnessioni tramite una sequenza configurabile di pause in minuti (disattivato per impostazione predefinita).
- **Bridge Cloud più veloce e sicuro**: disattivato il buffering dei pacchetti (`TCP_NODELAY`) e aggiunto il blocco di scrittura (`write locking`).
- **Sensore `Cloud Proxy` (diagnostica)**: entità diagnostica dedicata (disattivata per impostazione predefinita) che mostra stato del proxy, server remoto, ping in ms e ultima pubblicazione cloud senza appesantire lo storico.
- **Correzione bug**: nascosti gli attributi cloud vuoti finché non arrivano dati, evitando timestamp errati del `1970`.

📖 **Cronologia completa delle modifiche:** [`CHANGELOG.md`](CHANGELOG.md)

### Installazione tramite HACS:
1. In HACS apri **Repository personalizzati**.
2. Inserisci `https://github.com/SteAltHAux/ha-bluetti-local` e scegli la categoria **Integrazione**.
3. Scarica **BLUETTI Local Wi-Fi**, riavvia Home Assistant e configura l'integrazione.

> **AVVERTENZA — USA A TUO RISCHIO (USE AT YOUR OWN RISK):**
> Quando il proxy cloud è attivo, i comandi esterni provenienti dall'app ufficiale BLUETTI (commutazione uscite AC/DC, modifica parametri o aggiornamenti firmware) non vengono più bloccati. L'autore di questo fork declina **ogni responsabilità** per eventuali danni hardware, blocco del dispositivo, decadenza della garanzia o problemi con l'account.

📚 **Documentazione originale completa:** [Italiano (`README.it.md`)](README.it.md) · [English (`README.en.md`)](README.en.md) · [Українська (`README.uk.md`)](README.uk.md)
