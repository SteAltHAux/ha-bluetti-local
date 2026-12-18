# BLUETTI Local Wi-Fi — Community Fork (`EL30V2` / `PR30V2` + Optional Cloud Bridge)

[🇺🇦 Українська](#-українська) · [🇬🇧 English](#-english) · [🇮🇹 Italiano](#-italiano)

Unofficial community fork of [citroale90/ha-bluetti-local](https://github.com](https://github.com/citroale90/ha-bluetti-local) (based on **v0.4.2**).

---

## 🇺🇦 Українська

Неофіційний форк інтеграції **BLUETTI Local Wi-Fi** для Home Assistant (на базі версії **0.4.2** від `citroale90`).

### Що додано в цьому форку:
1. **Підтримка двох моделей (`EL30V2` та `PR30V2`)**: автоматичне розпізнавання моделі станції за MQTT-топіками/прелюдією та оновлення моделі в реєстрі пристроїв Home Assistant на льоту.
2. **Опціональний прозорий хмарний MITM-міст (`cloud_proxy`)**: за замовчуванням **вимкнений** (`false`), щоб зберегти 100% локальний режим *read-only*. Якщо ввімкнути опцію в налаштуваннях інтеграції, трафік паралельно проксується на хмарний брокер BLUETTI (`BROKER_ROUTING_ADDRESS:18760`) з локальним резервуванням (fallback) — це дозволяє одночасно користуватися офіційним мобільним додатком BLUETTI та локальною телеметрією Home Assistant.
3. **Сенсор зовнішніх хмарних запитів (`last_cloud_external_request`)**: діагностичний сенсор часової мітки вхідних хмарних команд (`PUBLISH`).

### Встановлення через HACS:
1. У HACS відкрийте меню **Користувацькі репозиторії (Custom repositories)**.
2. Додайте посилання `https://github.com/SteAltHAux/ha-bluetti-local` і виберіть категорію **Інтеграція (Integration)**.
3. Завантажте **BLUETTI Local Wi-Fi**, перезапустіть Home Assistant та налаштуйте інтеграцію.

> **УВАГА — ВИКОРИСТОВУЙТЕ НА ВЛАСНИЙ РИЗИК (USE AT YOUR OWN RISK):**
> При увімкненні опції `cloud_proxy` зовнішні команди з офіційного додатку BLUETTI (перемикання виходів AC/DC, зміна параметрів або оновлення прошивки) більше не блокуються. Автор форку **не несе жодної відповідальності** за можливе пошкодження обладнання, вихід пристрою з ладу, втрату гарантії чи блокування облікового запису.

📖 **Повна оригінальна документація:** [Українською (`README.uk.md`)](README.uk.md) · [English (`README.en.md`)](README.en.md) · [Italiano (`README.it.md`)](README.it.md)

---

## 🇬🇧 English

Unofficial community fork of **BLUETTI Local Wi-Fi** for Home Assistant (based on **v0.4.2** by `citroale90`).

### Key Additions in This Fork:
1. **Multi-Model Support (`EL30V2` & `PR30V2`)**: automatic model detection from MQTT topics/prelude with live Home Assistant device registry updates.
2. **Optional Transparent Cloud MITM Bridge (`cloud_proxy`)**: **disabled (`false`) by default** to preserve upstream read-only local-first behavior. When enabled in integration options, traffic is proxied to the BLUETTI cloud broker (`BROKER_ROUTING_ADDRESS:18760`) with thread-safe forwarding and automatic local fallback, allowing simultaneous Home Assistant monitoring and official mobile app access.
3. **External Cloud Request Sensor (`last_cloud_external_request`)**: diagnostic timestamp sensor tracking incoming cloud `PUBLISH` commands.

### Installation via HACS:
1. Open HACS and go to **Custom repositories**.
2. Add `https://github.com/SteAltHAux/ha-bluetti-local` with category **Integration**.
3. Download **BLUETTI Local Wi-Fi**, restart Home Assistant, and configure the integration.

> **DISCLAIMER — USE AT YOUR OWN RISK:**
> When `cloud_proxy` is enabled, external commands from the official BLUETTI mobile app (such as AC/DC switching, settings changes, or OTA firmware updates) are no longer blocked. The author of this fork assumes **no responsibility or liability** for any hardware damage, bricked devices, warranty voiding, or account issues resulting from the use of this software.

📖 **Full Upstream Documentation:** [English (`README.en.md`)](README.en.md) · [Українська (`README.uk.md`)](README.uk.md) · [Italiano (`README.it.md`)](README.it.md)

---

## 🇮🇹 Italiano

Fork non ufficiale della community di **BLUETTI Local Wi-Fi** per Home Assistant (basato sulla **v0.4.2** di `citroale90`).

### Novità principali di questo fork:
1. **Supporto multi-modello (`EL30V2` e `PR30V2`)**: rilevamento automatico del modello dai topic/preludio MQTT con aggiornamento immediato nel registro dispositivi di Home Assistant.
2. **Bridge MITM cloud trasparente opzionale (`cloud_proxy`)**: **disattivato (`false`) per impostazione predefinita** per mantenere il comportamento originale in sola lettura. Se attivato nelle opzioni dell'integrazione, il traffico viene inoltrato al broker cloud BLUETTI (`BROKER_ROUTING_ADDRESS:18760`) con fallback locale automatico, consentendo sia il monitoraggio locale in Home Assistant sia l'uso dell'app ufficiale BLUETTI.
3. **Sensore richieste cloud esterne (`last_cloud_external_request`)**: sensore diagnostico con timestamp delle richieste `PUBLISH` provenienti dal cloud.

### Installazione tramite HACS:
1. In HACS apri **Repository personalizzati**.
2. Inserisci `https://github.com/SteAltHAux/ha-bluetti-local` e scegli la categoria **Integrazione**.
3. Scarica **BLUETTI Local Wi-Fi**, riavvia Home Assistant e configura l'integrazione.

> **AVVERTENZA — USA A TUO RISCHIO (USE AT YOUR OWN RISK):**
> Quando `cloud_proxy` è attivo, i comandi esterni provenienti dall'app ufficiale BLUETTI (commutazione uscite AC/DC, modifica parametri o aggiornamenti firmware) non vengono più bloccati. L'autore di questo fork declina **ogni responsabilità** per eventuali danni hardware, blocco del dispositivo, decadenza della garanzia o problemi con l'account.

📖 **Documentazione originale completa:** [Italiano (`README.it.md`)](README.it.md) · [English (`README.en.md`)](README.en.md) · [Українська (`README.uk.md`)](README.uk.md)
