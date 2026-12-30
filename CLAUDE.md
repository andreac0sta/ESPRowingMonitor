# Progetto Remoergometro BLE — CLAUDE.md

## Obiettivo
Sostituire centralina (PM) remoergometro Concept2 Model C con smartphone per atleta.
Ogni atleta connette sensore a proprio smartphone via BLE, visualizza dati allenamento.

## Architettura

```
Sensore Concept2 Model C
        ↓
ESP32-C3 SuperMini — firmware ESPRowingMonitor (branch restart)
        ↓ BLE
Smartphone atleta — WebGUI fork (Chrome Android)
```

## Hardware

### ESP32-C3 SuperMini (scheda attuale)
- Board PlatformIO: `nologo_esp32c3_super_mini`, profilo `src/profiles/esp32c3-super-mini.board-profile.h`
- Sensore su **GPIO3** (`INPUT_PULLUP`, interrupt FALLING). GPIO **non** tollerante 5V.
- Collegamento collaudo: 5V = alimentazione sensore, G = massa, 3 = segnale.
  ⚠️ Da verificare: tensione segnale con sensore alimentato a 5V (deve restare ≤3.3V).
- Serial via USB CDC (`/dev/ttyACM0`)
- 3 schede uguali, 2 in uso. MAC noto: `9c:cc:01:99:d8:90`
- Fix deep sleep C3: `gpio_wakeup` al posto di `ext0`/`ext1`

### Sensore Concept2 Model C (originale)
- Bobina passiva 2 fili, ~105Ω, segnale AC ~0.5V a regime
- Model A/B/C: **3 magneti di fabbrica** nel volano (120°) → 3 impulsi/giro (fonte: c2forum, OpenRowingMonitor). Model D/E: anello a 12 poli. Con 3 impulsi il filtro errore ciclico di Abasz è attivo.
- Nostro montaggio attuale: sensore Hall (5V, G, GPIO3) su **2 magneti aggiunti** da noi → impostazione 2. Asimmetria 2–4% → drag scartato: corretto con regressione a coppie (vedi README).
- Ipotesi condizionamento se serve: AC coupling 100nF + comparatore LM393 (soglia ~0.15-0.20V, trimmer 10kΩ, pull-up 10kΩ), zener 3.3V su ingresso

### ESP32 DevKit V1 (legacy, usata con simulatore)
- Env `concept2modelC-devkit-v1`, sensore GPIO13, porta `/dev/ttyUSB0`

## Firmware: ESPRowingMonitor

- Repo: `~/git/ESPRowingMonitor`, origin = fork `andreac0sta/ESPRowingMonitor`, upstream Abasz. Versione 7.2.0.
- Branch di lavoro: `restart`. Tenere diff vs `master` minimo (serve per confronti con upstream).

### Environment C3
```ini
[env:concept2modelC-esp32c3-super-mini]
extends = esp32c3-super-mini-board
upload_port = /dev/ttyACM0
build_flags =
	${env.build_flags}
	${esp32c3-super-mini-board.build_flags}
	'-D ROWER_PROFILE="profiles/concept2modelC.rower-profile.h"'
	-D ENABLE_RUNTIME_SETTINGS=true
	-D LOG_CALIBRATION=true
	-D ENABLE_BLUETOOTH_DELTA_TIME_LOGGING=true
```
- `ENABLE_RUNTIME_SETTINGS`: parametri modificabili da WebGUI (Settings → Rowing), salvati in EEPROM, sovrascrivono profilo.
- `LOG_CALIBRATION`: log seriale `recoveryEnd: dur=… pts=… R2=… slope=… rawDrag=…` per diagnosi drag factor.
- `ENABLE_BLUETOOTH_DELTA_TIME_LOGGING`: WebGUI General → Delta Times: Bluetooth; export dal Logbook (JSON → `session.json` + `deltaTimes.json`).
- Script `check_mac_concept2.py` (protezione contro flash su scheda sbagliata) **tolto dall'env C3**: faceva sparire la porta. Da ripristinare con MAC delle 3 schede.

### Upload / monitor (li lancia l'utente)
```bash
~/.platformio/penv/bin/pio run -e concept2modelC-esp32c3-super-mini --target upload
~/.platformio/penv/bin/pio device monitor --port /dev/ttyACM0 --baud 115200
```

### Profilo `src/profiles/concept2modelC.rower-profile.h`
```cpp
#define IMPULSES_PER_REVOLUTION 2
#define FLYWHEEL_INERTIA 0.1001  // kg·m² — da calibrare con ergometro reale
#define SPROCKET_RADIUS 1.4      // cm   — da verificare con ergometro reale
#define CONCEPT_2_MAGIC_NUMBER 2.8
#define ROTATION_DEBOUNCE_TIME_MIN 10
#define ROWING_STOPPED_THRESHOLD_PERIOD 7'000
#define GOODNESS_OF_FIT_THRESHOLD 0.90
#define MAX_DRAG_FACTOR_RECOVERY_PERIOD 6'000
#define LOWER_DRAG_FACTOR_THRESHOLD 75
#define UPPER_DRAG_FACTOR_THRESHOLD 250
#define DRAG_COEFFICIENTS_ARRAY_LENGTH 1
#define MINIMUM_POWERED_TORQUE 0
#define MINIMUM_DRAG_TORQUE 0.07
#define STROKE_DETECTION_TYPE STROKE_DETECTION_TORQUE
#define MINIMUM_RECOVERY_TIME 800
#define MINIMUM_DRIVE_TIME 400
#define IMPULSE_DATA_ARRAY_LENGTH 6
#define DRIVE_HANDLE_FORCES_MAX_CAPACITY 30
```
Impulsi/giro anche modificabili da WebGUI (runtime settings). Per collaudo: 2.

### Threshold drag factor
Firmware divide `LOWER/UPPER_DRAG_FACTOR_THRESHOLD` per 1e6 (`settings.model.h`). 75/250 → k ∈ [75e-6, 250e-6] N·m·s², range tipico Concept2.
Drag nullo → prima leggere `rawDrag` e `R2` nel log `recoveryEnd`, poi eventualmente toccare soglie.

### Note ESP32-C3 (RISC-V)
- **Niente `long double`** (es. `1e6L`, `std::lroundl`): `lroundl` di newlib ricorsivo → stack overflow in `notifyClients`. Usare `1e6` / `std::lround`.
- Non aumentare stack BLE a tentativi: causa era `lroundl`.
- ArduinoLog 1.2.1: no `%.2f`. Usare `%D`/`%F` o `snprintf`.

## WebGUI (fork)

- Repo: `~/git/ESPRowingMonitor-WebGUI`, origin = `andreac0sta/ESPRowingMonitor-WebGUI` (https), upstream = Abasz.
- Branch `nuovo-layout`: prima pagina stile display Concept2 PM (`src/app/dashboard/concept2-display/`): tempo, colpi/min, passo /500m, distanza, passo medio, m/colpo, proiezione 30'. Versione `7.2.0-lollo.N`.
- `master` = copia di upstream. Modifiche UI solo nel branch, toccando file originali il meno possibile.
- URL pubblicato: https://andreac0sta.github.io/ESPRowingMonitor-WebGUI/
- Deploy (GitHub Pages, env `github-pages` ammette `master` + `nuovo-layout`):
```bash
gh workflow run deploy-gui.yml -R andreac0sta/ESPRowingMonitor-WebGUI --ref nuovo-layout
```
- Push: SSH non configurato. Usare:
```bash
git -c credential.helper= -c credential.helper='!gh auth git-credential' push
```
- Test: vitest in browser (`npx playwright install chromium` se serve). Lint: eslint + prettier.
- Android Chrome OK; iPhone Safari no (no Web Bluetooth).
- Bug noto: modale Settings dopo Save non si chiude (scheda si riavvia) → Save, attendere 5 s, Cancel.

## Guida collaudo

- Sorgente `docs/guida-collaudo.md` + `guida-collaudo.css`, PDF versionato `docs/guida-collaudo<versione>.pdf` (es. `guida-collaudo1.3.pdf`). Versione anche nel frontmatter del md.
- Contiene QR code `docs/imgs/qrcode-webgui.png` → URL WebGUI fork.
- Rigenerare PDF (da `docs/`, aggiornare nome versione):
```bash
pandoc guida-collaudo.md -s --metadata lang=it -c guida-collaudo.css --embed-resources -o /tmp/guida.html && wkhtmltopdf --quiet --enable-local-file-access --encoding utf-8 -s A4 -T 15mm -B 15mm -L 15mm -R 15mm /tmp/guida.html guida-collaudo1.3.pdf
```
- Manca: destinatario a cui inviare i file.

## Simulatore e analisi (DevKit V1)

- Simulatore: `~/git/simulatoreremoergometro/`, board `esp32doit-devkit-v1`, porta `/dev/ttyUSB1`. GPIO18 → GPIO13 monitor, GND comune.
```bash
~/.platformio/penv/bin/pio run -e esp32doit-devkit-v1 --target upload --upload-port /dev/ttyUSB1
```
- Fisica volano: drive (33%, ~1s) accelerazione ~13→22Hz; recovery (67%, ~2s) `1/ω' = 1/ω + (k/J)·dt`, `J=0.1001`, `k_drag=150e-6`.
- Seriale 115200: `timestamp_sec,period_us,freq_hz,phase` (phase `D`/`R`).
- remo-analyzer `~/git/remo-analyzer/`: `python3 acquire.py --duration 30`, `python3 plot.py [--save]`. CSV in `data/YYYYMMDD_HHMMSS.csv` (3 colonne legacy ancora compatibili).
- Ruota di prova con magneti: rotazione troppo regolare → R² < 0.90, drag nullo. Normale, non bug firmware.
- Simulatore software `test/e2e/sim/` (`simdamper.py` genera delta time con damper variabile e magneti asimmetrici, `runsim.py` riassume il replay e2e colpo per colpo). Vedi README.

## Stato

### ✅ Fatto
- Firmware 7.2.0 su C3 #1, BLE stabile (fix `lroundl`), diagnostica drag, delta time via Bluetooth
- WebGUI fork con layout Concept2, pubblicata
- Guida collaudo 1.3 con QR, prova damper e aggiornamento OTA

### ⏳ Da fare
1. Flash C3 #2, impulsi a 2 da WebGUI
2. Verificare tensione segnale sensore (5V → GPIO3)
3. Collaudo su ergometro reale, analisi `deltaTimes.json`
4. Calibrare FLYWHEEL_INERTIA, SPROCKET_RADIUS, IMPULSES_PER_REVOLUTION
5. Ripristinare check MAC per C3
6. Valutare PCB dedicato

### Sviluppi futuri
- App nativa iOS
- Multi-atleta, dashboard coach, storico sessioni

## Logica calcolo potenza
Firmware misura **tempo tra impulsi consecutivi** (interrupt GPIO), non forma d'onda.
1. **Recovery**: regressione OLS su delta-time → slope → drag factor k (accettato se R² ≥ soglia e k in range)
2. **Drive**: potenza = k × (ω_medio)³. Potenza e distanza dipendono da k: drag nullo → watt e m/colpo a 0.

## Perché non jack audio / sensore bici
- Jack: filtri AGC distruggono segnale, 0.5V troppo basso, jack assente su molti telefoni
- Sensore bici BLE: progettato per 2-3Hz, volano a 20Hz

## Riferimenti
- ESPRowingMonitor: https://github.com/Abasz/ESPRowingMonitor
- WebGUI upstream: https://github.com/Abasz/ESPRowingMonitor-WebGUI
- OpenRowingMonitor: https://github.com/JaapvanEkris/openrowingmonitor
- Physics doc: https://github.com/laberning/openrowingmonitor/blob/main/docs/physics_openrowingmonitor.md
- Sensore Model C/D: https://dibi-online.com/store/accessori-concept2/101-sensore-modello-d-e.html
- Forum Concept2: https://www.c2forum.com
