
> **Fork andreac0sta — Concept2 Model C con ESP32-C3 SuperMini**
>
> Obiettivo: sostituire il monitor (PM) del Concept2 Model C con uno smartphone per atleta, collegato via Bluetooth a un ESP32-C3 SuperMini.
>
> | Cosa | Dove |
> |---|---|
> | Branch di lavoro firmware | `restart` (base: ESPRowingMonitor 7.2.0 di Abasz) |
> | Environment PlatformIO | `concept2modelC-esp32c3-super-mini` (sensore su GPIO3, porta `/dev/ttyACM0`) |
> | Profilo rower | [`src/profiles/concept2modelC.rower-profile.h`](src/profiles/concept2modelC.rower-profile.h) (2 impulsi/giro) |
> | WebGUI con display stile Concept2 PM | <https://andreac0sta.github.io/ESPRowingMonitor-WebGUI/> — repo `andreac0sta/ESPRowingMonitor-WebGUI`, branch `nuovo-layout` |
> | Guida per chi collauda | [`docs/guida-collaudo1.3.pdf`](docs/guida-collaudo1.3.pdf) (sorgente [`docs/guida-collaudo.md`](docs/guida-collaudo.md)) |
>
> Modifiche rispetto all'originale:
> - fix crash Bluetooth su ESP32-C3 (`lroundl` ricorsivo di newlib → `std::lround`);
> - log diagnostico del drag factor (`LOG_CALIBRATION`), impostazioni modificabili dalla WebGUI, registrazione dei tempi tra impulsi via Bluetooth;
> - controllo del MAC prima del flash tolto per il C3 (da ripristinare).
>
> Stato (29/12/2026): prime prove sull'ergometro vero (13–17/12 e 29/12). Calcolo di drag, potenza e distanza funzionante quando il numero di impulsi/giro impostato è uguale ai magneti reali (2) e il drag è corretto. Problema aperto: dopo un cambio del damper il drag diventa sbagliato e non si riprende più (vedi sotto). Seconda scheda flashata.
>
> **Task list**
>
> Fatto:
> - [x] Firmware 7.2.0 su ESP32-C3 #1, crash Bluetooth risolto
> - [x] Log diagnostico drag factor e registrazione dei tempi tra impulsi via Bluetooth
> - [x] WebGUI fork con display stile Concept2 PM, pubblicata (7.2.0-lollo.1)
> - [x] Guida di collaudo 1.3 con QR code, prova del cambio damper e aggiornamento del firmware via Bluetooth (OTA)
> - [x] Analisi delle sessioni del 13–17/12
> - [x] WebGUI aggiornata alle modifiche di Abasz (Angular 22, 7.3.x)
> - [x] Permesso `workflow` a `gh`, branch firmware `restart` e `sviluppo-lollo` e WebGUI `master` / `nuovo-layout` su GitHub
> - [x] WebGUI 7.3.1-lollo.1 pubblicata, con drag factor nel display (riga m/colpo divisa in due: `m/stk` | `drag`, `--` se il firmware non ha un drag valido)
>
> Da fare:
> - [ ] Capire le interruzioni Bluetooth da 7 a 163 s (16–17/12): prova con il telefono vicino alla scheda; se servisse, contatore degli invii falliti nel firmware
> - [ ] Chiarire quali sessioni avevano 3 impulsi/giro impostati e tenere l'impostazione uguale ai magneti reali
> - [ ] Verificare la tensione del segnale del sensore alimentato a 5 V su GPIO3 (deve restare ≤ 3,3 V)
> - [ ] Seconda scheda ESP32-C3 (MAC `9c:cc:01:7b:93:30`) flashata il 29/12 con `1ec3451`: verificare avvio, Bluetooth e impulsi a 2 dalla WebGUI
> - [ ] Inserire nella guida il destinatario a cui inviare i file
> - [ ] Calibrare FLYWHEEL_INERTIA e SPROCKET_RADIUS sull'ergometro vero
> - [ ] Ripristinare il controllo MAC prima del flash per i C3 (servono i MAC delle 3 schede)
> - [ ] Valutare un PCB dedicato
>
> Da fare — richieste dal collaudo:
> - [ ] **Pausa automatica dopo 5 s senza remare.** La WebGUI ha già Settings → General → Auto Session "Start on new stroke, pause when speed reaches zero". La velocità però va a zero solo dopo `ROWING_STOPPED_THRESHOLD_PERIOD` = 7 s (profilo): da portare a 5 s e attivare l'opzione come predefinita nel fork.
> - [ ] **Spegnimento/standby dopo 5 minuti di inattività.** Il deep sleep c'è già (`DEEP_SLEEP_TIMEOUT` = 2 min nel profilo scheda C3), ma scatta solo se nessun telefono è connesso. Da rivedere: 5 min senza impulsi anche con il telefono collegato.
> - [ ] **Accensione automatica quando si inizia a remare.** Oggi `WAKEUP_SENSOR_PIN_NUMBER` = `GPIO_NUM_NC`: la scheda non si risveglia dal sensore. Sul C3 GPIO3 può risvegliare dal deep sleep (`gpio_wakeup` già sistemato): da impostare e provare.
> - [ ] **Dopo il QR, collegamento diretto senza scegliere il dispositivo.** Limite di Chrome: la prima volta la finestra di scelta del Bluetooth è obbligatoria. Dalle volte successive la WebGUI può usare `getDevices()` / `watchAdvertisements()` (già presenti in `erg-connection.service.ts`): da verificare se su Android funzionano senza flag di Chrome.
> - [ ] **Ricollegamento automatico all'ultimo telefono quando la scheda si riaccende.** Stesso meccanismo del punto sopra (riconnessione già nel codice della WebGUI): da provare sul telefono e correggere se non va.
> - [ ] **Indicatore della batteria dell'ESP32.** La WebGUI mostra già il livello nella barra in alto. Manca l'hardware: `BATTERY_PIN_NUMBER` = `GPIO_NUM_NC`, serve un partitore di tensione verso un pin ADC. Con alimentatore USB non ha senso: va deciso se la scheda andrà a batteria.
> - [x] **Drag factor visibile.** Aggiunto nel display (7.3.1-lollo.1, 29/12), verificato sul telefono.
> - [x] **Capire perché si perdono letture.** Fatto il 29/12: 55 sessioni del 13–17/12 rigiocate sul PC con il test e2e del firmware (`test/e2e`, profilo `concept2modelC`). Sulle sessioni del 13/12 i numeri coincidono con quelli del telefono, quindi il test è affidabile. Risultati sotto.
>
> - [ ] **Il drag non segue il damper — causa trovata (30/12, simulazione).** Prova del 29/12, confronto con il monitor Concept2: damper 1 drag giusto; damper 5 sbagliato; di nuovo 1 cambia ma resta sbagliato e non si riprende più. Riprodotto con il simulatore software (`test/e2e/sim/`) e il codice vero del firmware (test e2e):
>   - magneti perfetti o asimmetria fino a 2%: il drag segue il damper al primo colpo (90 → 140 → 90);
>   - **asimmetria 2,5–3%** (come sul nostro volano): a damper 1 R² 0,83–0,88 → drag scartato; a damper 5 R² 0,90–0,91 → passa (140); tornati a 1 R² di nuovo sotto 0,90 → **drag bloccato a 140**, potenza 234 W invece di 149;
>   - il drag grezzo resta giusto (88–90) anche quando è scartato: l'asimmetria alterna i tempi corto-lungo e abbassa la R² senza spostare la retta. Con damper basso la retta è più piatta, quindi la R² scende di più;
>   - il filtro dell'errore ciclico del firmware, fatto per l'asimmetria dei magneti, è spento sotto i 3 impulsi a giro (`src/utils/settings.model.h:19`);
>   - quando il drag è scartato il firmware usa l'ultimo valido senza segnalarlo.
>
>   **1 magnete:** con impostazione 1 nessuna asimmetria, R² 1,000, drag e potenza giusti a ogni damper (90 → 139 → 90, 150 W). Con 1 magnete ma impostazione 2: R² 1,000 ma drag doppio (179 invece di 90, 279 invece di 140 → scartato perché > 250) e potenza circa un quarto. È il caso del 16/12 19:30–19:48 (drag 258). L'impostazione deve sempre corrispondere ai magneti.
>
>   Correzioni possibili: (1) magneti esattamente a 180° (asimmetria < 1,5%) oppure un solo magnete con impostazione 1; (2) firmware: per il drag usare il tempo di un giro intero (somma di due impulsi), che annulla l'asimmetria; (3) ripiego: R² minima 0,80 (basta fino a 3%); (4) mostrare nella WebGUI quando il drag è vecchio o scartato e perché. Da provare sul replay prima del flash.
>
>   **Correzione applicata (30/12, firmware 7.2.0-lollo.2):** con 2 impulsi a giro la regressione del ritorno usa la somma di due tempi consecutivi (un giro intero) e il doppio dell'angolo (`src/rower/stroke.service.cpp`). Simulatore: drag giusto a ogni damper fino a 6% di asimmetria (R² 1,00). 55 sessioni reali: drag accettati dal 44% al 78% dei colpi, 27 sessioni passano da distanza 0 a una distanza, valori invariati dove il drag era già accettato. Da verificare: in una sessione (16/12 20:38) i colpi passano da 257 a 249. Proposta inviata ad Abász: <https://github.com/Abasz/ESPRowingMonitor/discussions/50>.
>
>   **Sensore originale:** il Model C ha 3 magneti di fabbrica nel volano (3 impulsi a giro, a 120°); i 2 magneti li abbiamo aggiunti noi. Con 3 impulsi il filtro dell'errore ciclico di Abász è attivo e la correzione a coppie non serve. Da valutare: sensore Hall davanti ai 3 magneti originali, impostazione 3.
>
> Risultati dell'analisi (29/12) e cose da fare:
> - [ ] **Magneti esattamente opposti (180°).** Il drag si calcola nella fase di ritorno: i tempi tra impulsi devono crescere quasi su una retta, e il firmware accetta il drag solo con R² ≥ 0,90. Se i due magneti non sono opposti i tempi si alternano corto-lungo e l'R² crolla. Differenza tra i magneti sotto 2% → R² 0,98–1,00 (13/12, drag accettato); 2–4% → R² 0,87 (16–17/12, drag spesso scartato); sopra 4% → R² 0,52 (16/12, drag sempre scartato, distanza 0). Riposizionare e rifare una sessione di prova.
> - [ ] **Impulsi a giro = 2.** Sessioni del 17/12 con impostazione a 3: il telefono segna distanza 0, rigiocate con 2 danno distanza corretta. Il sensore dà sempre 2 impulsi a giro.
> - [ ] **Sessioni del 16/12 dalle 19:30 alle 19:48:** R² perfetto ma drag grezzo 258, sopra il limite di 250 (`UPPER_DRAG_FACTOR_THRESHOLD`), quindi scartato. Tempi tutti uguali, come con un impulso a giro: montaggio diverso dal solito. Da chiarire.
> - [ ] **Colpi e distanza ereditati dalla sessione precedente** dopo una riconnessione (es. 121 colpi e 1005 m in 80 s): la WebGUI non separa bene le sessioni quando il firmware continua a contare. Da correggere nella WebGUI.
> - [ ] **Interruzioni Bluetooth da 7 a 163 s (16–17/12):** non spiegabili dal test, i dati non sono arrivati al telefono. Vedi la voce sopra sulla prova con il telefono vicino.
> - [ ] Solo come ultima risorsa: abbassare `GOODNESS_OF_FIT_THRESHOLD` da 0,90 a 0,80 (fa passare più drag, anche sbagliati).
>
> **Priorità (30/12):** 1) drag che si blocca dopo un cambio damper: riprodurlo sul PC e correggerlo (sbaglia potenza e distanza); 2) interruzioni Bluetooth: prova con il telefono vicino; 3) sessione nella scheda: utile, non urgente.
>
> **Nota di progetto: scheda "intelligente", telefono solo display** (proposta del 29/12, corretta il 30/12; priorità bassa)
>
> Come funzionano PM5 e sensori di potenza da bici: il calcolo e lo stato dell'allenamento stanno sul dispositivo, il telefono mostra e salva. Il PM5 però ha il suo display: se la radio cade, l'allenamento si vede comunque sul monitor.
>
> Oggi la scheda calcola già la fisica (colpi, distanza, potenza, drag, passo istantaneo) e la manda anche sul profilo standard FTMS "Rower Data" (`base-metrics.service.cpp`), con contatori cumulativi da quando la scheda è accesa. La **sessione** (il singolo allenamento da Start a Stop) la gestisce la WebGUI: allo Start memorizza i contatori di partenza, poi somma le differenze tra un pacchetto e l'altro (`session-manager.service.ts`, `accumulateSessionMetrics`), tiene il cronometro e decide la pausa.
>
> Verificato il 30/12 nel codice: già oggi **metri e colpi non si perdono** durante un'interruzione Bluetooth, perché alla riconnessione la differenza comprende anche il buco. Si perdono: la visualizzazione durante il buco, il lavoro (potenza media) del buco, la pausa automatica durante il buco, tutto l'allenamento se Chrome si chiude, la separazione corretta delle sessioni in alcune riconnessioni (colpi ereditati). La sessione nella scheda risolverebbe questi punti, **non il display fermo durante il buco**: per quello bisogna capire perché il Bluetooth cade.
>
> Proposta, in modulo firmware separato per limitare i conflitti con Abasz:
> 1. Sessione nella scheda: avvio al primo colpo, pausa dopo 5 s senza impulsi, tempo trascorso (senza le pause), totali azzerati a ogni nuova sessione. Nel pacchetto FTMS Rower Data aggiungere i campi standard **Elapsed Time**, **Average Pace**, **Average Power** (oggi mancano).
> 2. Standby dopo 5 min senza impulsi anche col telefono collegato, risveglio dal sensore (GPIO3).
> 3. WebGUI / app Capacitor: mostra i valori ricevuti invece di calcolarli; alla riconnessione riprende dai totali della scheda.
> 4. Solo se serve: riepilogo o storico delle sessioni nella memoria flash della scheda, scaricabile dal telefono.
>
> I tempi tra impulsi restano un flusso diagnostico a parte, per la calibrazione con la scheda collegata al PC. Vantaggi: potenza media e pausa corrette anche con interruzioni, allenamento salvato anche se il telefono si spegne, niente colpi ereditati, comportamento standard, app più semplice, possibili app di terzi FTMS. Costo: firmware più lontano dall'originale, WebGUI da adattare.
>
> **Idea da valutare: collegamento via cavo USB invece del Bluetooth** (29/12). Il C3 ha la USB seriale integrata e il telefono Android può alimentarlo e leggerlo con un cavo OTG da Chrome (WebUSB o Web Serial, da verificare sul telefono). Pro: niente cadute radio, abbinamento o ricollegamento; tutti i tempi tra impulsi arrivano. Contro: iPhone escluso del tutto (iOS non legge seriali USB generiche), telefono non in carica durante l'allenamento, un cavo dal volano al braccio del monitor, formato dati sulla seriale da creare nel firmware e secondo canale da aggiungere nella WebGUI. Proposta: tenerla come seconda opzione accanto al Bluetooth (palestre, calibrazione), dopo una prova di 10 minuti con una pagina di test; prima capire le interruzioni Bluetooth (prova col telefono vicino) .
>
> Come rigiocare una sessione sul PC (serve `g++-14` e CMake ≥ 4):
> ```bash
> cmake -S . -B /tmp/build-e2e -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=g++-14 -DCLANG_TIDY_EXE=/bin/true
> /tmp/build-e2e/test/e2e/build-e2e concept2modelC-esp32c3-super-mini
> /tmp/build-e2e/test/e2e/e2e_test.out sessione.txt   # un tempo tra impulsi (µs) per riga
> ```
>
> Simulatore software del volano (fisica `J·dω/dt = coppia − k·ω²`, damper che cambia, magneti asimmetrici) per generare dati di prova con il drag vero noto:
> ```bash
> python3 test/e2e/sim/simdamper.py volo '{"asym":0.025}' > /tmp/volo.txt   # scenari: volo, pausa, fisso90, fisso140
> python3 test/e2e/sim/runsim.py /tmp/volo.txt          # colpo per colpo: R², drag grezzo, ok/scartato, drag mostrato, watt
> ```
>
> **Aggiornamento firmware via Bluetooth (OTA)** per chi collauda, senza PC: WebGUI → Settings → General → icona "Upload firmware" accanto a FW Version → file `.bin` (procedura nella guida 1.3). Preparare il file:
> ```bash
> ~/.platformio/penv/bin/pio run -e concept2modelC-esp32c3-super-mini
> cp .pio/build/concept2modelC-esp32c3-super-mini/firmware.bin release/ESPRowingMonitor-concept2modelC-esp32c3-<versione>-<AAAAMMGG>.bin
> ```
> `release/` è esclusa da git (`.git/info/exclude`). FW Version mostrata dalla WebGUI = data di compilazione (AAAAMMGG). Le impostazioni salvate nella scheda restano. Non usare il pulsante "Firmware update available": installa il firmware originale di Abasz (per la C3 SuperMini oggi non ce n'è uno, ma potrebbe arrivare).
> Versione attuale: **7.2.0-lollo.2**, FW Version 20261230, sha256 `3762a5beae7ee2e26c4600d3f0717424e4bff41c3f88fee5cad45ca9af8d7f25`.
>
> Il resto di questo file è la documentazione originale di Abasz.

# ESP32 Rowing Monitor

The purpose of this project is to provide professional-grade rowing (and other similar ergometer) analytics to indoor rowing machines, similar to the [Open Rowing Monitor Project](https://github.com/laberning/openrowingmonitor) (ORM), but with a much more affordable ESP32 microcontroller.

> 💡 **New to ESP Rowing Monitor?** Start with the [DeepWiki documentation](https://deepwiki.com/Abasz/ESPRowingMonitor) for an interactive guide to setup, calibration, and troubleshooting. Or explore the [FAQ](docs/faq.md) for quick answers to common questions.

## ⚠️ Breaking Changes (7.0.0)

### Stroke Detection Settings BLE Characteristic (Dec 2025)

The `minimumRecoverySlopeMargin` setting has been **removed** from the firmware. This is a **breaking change** affecting the BLE Settings Service:

- **Stroke Detection Settings Characteristic** payload size changed from **15 bytes to 11 bytes**
- Old GUI clients sending the 15-byte payload will receive an `InvalidParameter` BLE error
- Firmware will **not** accept or parse old-format payloads
- **Required action**: Use the latest version of the [WebGUI](https://abasz.github.io/ESPRowingMonitor-WebGUI/)

See [Custom BLE Services](docs/custom-ble-services.md#settings-service) for the updated byte layout.

### Extended Metrics BLE Characteristic (Dec 2025)

The `dragFactor` field in the Extended Metrics characteristic has been changed from 8-bit (1 byte) to 16-bit (2 bytes, unsigned short, Little Endian):

- **Extended Metrics (UUID: 808a0d51-efae-4f0c-b2e0-48bc180d65c3)** now reports `dragFactor` as a 16-bit unsigned value rather than 8-bit.
- Old clients that read a single byte will misinterpret values or parse the payload incorrectly if the actual value is above 255. If the value stays below 256, compatibility is effectively preserved.

## 📌 Table of Contents

1. [Breaking Changes](#%EF%B8%8F-breaking-changes-700)
2. [Aim of the Project](#-aim-of-the-project)
3. [Key Features](#-key-features)
4. [Installation](#-installation)
5. [Settings](#%EF%B8%8F-settings)
6. [FAQ](#-faq)
7. [Technical Details](#%EF%B8%8F-technical-details)
8. [Backlog](#-backlog)
9. [Attribution](#-attribution)

## 🎯 Aim of the project

This project aims to provide the same accuracy of rowing analytics to indoor ergometers (e.g. rowing, kayak, canoe, SUP etc machines) machines as ORM. However, with a much more affordable, compact, widely available and potentially battery operated ESP32 microcontroller.

The math and algorithm used in ESP Rowing Monitor are based on the approach developed by @JaapvanEkris that improves the stroke detection algorithm of the original ORM.

The choice of the ESP32 over the Raspberry Pi (Rpi) due to its smaller size, its operability completely from battery, its very low cost, and easy accessibility.

There is a lot of information available on the physics and math behind the code in the repos related to ORM. Before using this project I recommend reading the documentation of ORM (specifically the docs provided currently under the [v1beta_updates branch](https://github.com/JaapvanEkris/openrowingmonitor/tree/v1beta_updates)) as this would greatly help with setting up and tuning in the settings of ESP Rowing Monitor.

## 🚀 Key features

_Highlights:_

- Very accurate stroke detection and a wide range of rowing metrics including force curve.
- Advanced cyclic error filtering for cleaner force curves and improved accuracy.
- BLE connectivity supporting multiple devices simultaneously.
- WebGUI for intuitive setup and data visualization.
- OTA firmware updates for seamless usage and detailed logging for replay.
- Calibration helper GUI for visual analysis of sensor data and stroke detection.

### Web interface

An intuitive [WebGUI](https://abasz.github.io/ESPRowingMonitor-WebGUI/) is available that simplifies monitoring, configuration, and firmware updates, accessible directly through a browser. It's an installable Progressive Web App (PWA) that works offline after installation. It connects to ESP Rowing Monitor via bluetooth taking advantage the WebBluetooth stack. For further details please read the [documentation](https://github.com/Abasz/ESPRowingMonitor-WebGUI/).

### Metrics

Currently, ESP Rowing Monitor is capable of calculating the following metrics, similar to ORM:

- _driveDuration_ and _recoveryDuration_
- _average cycle power_
- _distance_
- _stroke rate_
- _handle forces for the drive phase_
- _peak force for the drive phase_
- _drag factor of the flywheel (i.e. resistance level)_
- _speed and pace_

ESP Rowing Monitor may not directly provide certain metrics such as caloric burn, heart rate, VO2max, etc. due to limitations of the device. These metrics require additional sensors or calculations that may not be supported by ESP Rowing Monitor's hardware or software capabilities. Users should refer to the [Limitations](docs/limitation.md#limitations) section for more detailed information on which metrics may not be available directly from ESP Rowing Monitor.

### Connectivity

ESP Rowing Monitor provides a BLE interface to get the data and metrics it measures.

It supports dual BLE connections, allowing simultaneous use of two clients, e.g. a smartwatch and the [WebGUI](https://abasz.github.io/ESPRowingMonitor-WebGUI/) or other compatible apps (like Kinomap, EXR, etc.).

ESP Rowing Monitor supports three standard BLE profiles that allows it to be connected to smart watches and 3rd party apps and smart watches (fully compliant with BLE standards):

1. Cycling Speed and Cadence Sensor profile
2. Power Meter Sensor profile
3. Fitness Machine Rowing profile (currently experimental)

For further details how to set these up devices connected under Cycling Speed and Cadence profile or Power Meter profile please read the [features section](docs/features.md#bluetooth).

In addition to the implemented standard profiles, ESP Rowing Monitor exposes custom BLE services for additional metrics and tooling, fully supported by the official [WebGUI](https://abasz.github.io/ESPRowingMonitor-WebGUI/). These are:

1. Extended Metrics (metrics not included in the base profiles)
2. Handle Forces recorded during the last drive
3. Impulse time logging (logging of delta times for settings calibration)

Please see more details on their specifications and protocols under [Custom BLE Services](docs/custom-ble-services.md).

### Over-the-Air updates

As of version 6, after the initial installation, an over-the-air Bluetooth update protocol is available. The protocol is implemented in the WebGUI so firmware updates can be performed from there.

More details on the specification can be found in the [OTA protocol documentation](docs/custom-ble-services.md#over-the-air-updater)

### SD-Card impulse logging

It is possible to log deltaTimes (i.e. time between impulses) to an SD card (if connected and enabled). DeltaTimes are collected in a `vector` and written to SD card on every stroke (after the drive ends) or 4 seconds (which ever happens earlier). This incremental way of making deltaTimes available is to optimize performance.

## 📥 Installation

Please see the dedicated [installation page](docs/installation.md). Release assets include precompiled firmware, the ESPTool desktop flasher, and the calibration helper desktop GUI.

## ⚙️ Settings

Please see dedicated [settings page](docs/settings.md)

## ❓ FAQ

For common questions, troubleshooting guides, and community-proven solutions, see the [FAQ](docs/faq.md). The FAQ covers:

- Hardware compatibility and sensor selection
- Calibration workflow and flywheel inertia measurement
- Stroke detection tuning
- BLE connectivity and app compatibility
- Troubleshooting common issues

## 🛠️ Technical details

The monitor works by detecting the speed of the rotating flywheel via measuring the time between impulses through a reed or hall sensor on the rowing machine (more on the physics in the [ORM physics documentation](https://github.com/laberning/openrowingmonitor/tree/v1beta/docs/physics_openrowingmonitor.md)).

Please note that, for this monitor to function correctly, you need to measure the rotation speed of the flywheel rather than the handle speed. There are [several discussions](https://github.com/laberning/openrowingmonitor/discussions/95) on this topic under the ORM repos. It is possible that one can make it work but I have not tested such setup. I recommend reading those discussions to better understand the consequences of not measuring the flywheel speed.

### Impulse detection

All the metrics calculated are based on measuring the time between two consecutive impulses. Time is registered via an interrupt that is triggered by the reed/hall sensor connected to the ESP32 MCU. Basically, the ISR gets the current timestamp in microseconds and calculates the delta since the previous interrupt (as well as counts the number of times the ISR is triggered). This information is then fed into the stroke detection algorithm.

One advantage of the ESP32 ISR is that it is real-time (compared to ORM's polling strategy), which in theory would make this solution more accurate. However, testing showed that any deviation of the data produced by ORM and ESP Rowing Monitor is within the margin of error. So there is no real evidence that this added accuracy can be translated into an apparent improvement of the data quality. Actually, due to some noise filtering that ORM has, ORM may be a better choice for certain setups (mostly machines that produce quite some noise).

This project by default uses the same [Theil Sen Quadratic Regression](https://github.com/JaapvanEkris/openrowingmonitor/tree/main/docs/physics_openrowingmonitor.md#a-mathematical-perspective-on-key-metrics) model to determine torque as ORM, which is used as the main stroke detection algorithm.

Nevertheless, for certain machines (based on experience where only 1 or 2 impulses per rotation is present), the user can select the traditional stroke detection algorithm. There are three options in this respect:

1) the more advanced torque based (recommended for machines capable of producing several impulses per rotation),
2) the slope based (that is basically the traditional acceleration and deceleration base method), or
3) use both at the same time

Please note that due to the difference between the Rpi and the ESP32 (including but not limited to the CPU power, flash size, etc.), certain limitations and constraints apply to this project. Please see the [Limitations](docs/limitation.md#limitations) section for further details.

## 📋 Backlog

- Allow changing BLE device and model name dynamically

## 🙏 Attribution

- [Lars Berning](https://github.com/laberning/) - Original ORM implementation
- [Jaap van Ekris](https://github.com/JaapvanEkris) - Lots of help and explanation on the background and inner workings of the upgraded stroke detection algorithm
- [Double-A-92](https://github.com/Double-A-92) - For the Kettler Stroker rower profile
