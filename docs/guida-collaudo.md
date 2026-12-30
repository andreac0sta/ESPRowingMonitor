---
title: "Guida al collaudo — Monitor BLE per Concept2 Model C"
subtitle: "Versione guida 1.3 · Firmware 7.2.0-lollo.2 (FW Version 20261230) · WebGUI 7.3.1-lollo.1"
---

# A cosa serve questa guida

Il sensore del remoergometro è collegato a una piccola scheda (ESP32) che invia i dati della remata allo smartphone via Bluetooth. I dati si vedono in una pagina web, la **WebGUI**.

Durante il collaudo ti chiediamo di:

- collegare il sensore alla scheda;
- controllare un'impostazione (impulsi per giro);
- attivare la registrazione dei dati grezzi;
- eseguire 4 prove di remata;
- inviarci i file registrati.

A parte il collegamento del sensore non serve nessun computer: basta lo smartphone.

## Cosa serve

- Smartphone **Android** con **Google Chrome** (l'iPhone non è supportato).
- Bluetooth attivo. Se Android lo chiede, attiva anche la **Posizione**: serve per la ricerca dei dispositivi Bluetooth.
- La scheda ESP32 alimentata (cavo USB collegato all'alimentatore).
- Pagina della WebGUI: **https://andreac0sta.github.io/ESPRowingMonitor-WebGUI/**  
  Inquadra il QR code con la fotocamera del telefono e apri il link in **Chrome**. Così non devi scrivere l'indirizzo.

![Inquadra per aprire la WebGUI](imgs/qrcode-webgui.png){ width=25% }

> **Consiglio:** durante le prove tieni lo schermo acceso e Chrome in primo piano. Se il telefono va in standby o passi a un'altra app, la connessione Bluetooth si può interrompere.

## Collegare il sensore

La scheda è una **ESP32-C3 SuperMini**. Il sensore va collegato con 3 fili ai piedini della fila con le scritte **5V · G · 3.3 · 4 · 3 · 2 · 1 · 0**.

| Piedino scheda | Scritta sulla scheda | Filo del sensore | Colore nella foto |
|---|---|---|---|
| Alimentazione 5 V | **5V** | alimentazione (+) | marrone |
| Massa | **G** | massa (−, GND) | grigio |
| Ingresso sensore (GPIO3) | **3** | segnale | verde |

Gli altri piedini restano liberi. Attenzione a non usare il piedino **3.3** al posto del **3**: sono vicini e si confondono facilmente.

![Collegamento del sensore: marrone su 5V, grigio su G, verde su 3 (vista dal retro della scheda)](imgs/collaudo-collegamento-sensore.jpg){ width=32% }

> **Collega i fili con la scheda spenta** (cavo USB staccato), poi ricollega l'USB all'alimentatore.

## Collegarsi alla scheda

1. Apri la WebGUI in Chrome.
2. In alto a destra tocca l'icona **Bluetooth** ("Connect ESPRM").
3. Nell'elenco scegli il dispositivo **Concept2** e conferma con il pulsante in basso (**Accoppia** o **Associa**, dipende dalla versione di Chrome).
4. Quando l'icona smette di lampeggiare, la scheda è collegata.

## Dove leggere il drag factor

Nella WebGUI il drag factor è nella **quinta riga** del display, a destra, con la scritta **drag** (a sinistra ci sono i metri per colpo, **m/stk**). Finché la scheda non ha calcolato un valore valido compare **--**.

# Aggiornare il firmware della scheda

Quando ti mandiamo una nuova versione del programma della scheda (un file che finisce con **.bin**, per esempio `ESPRowingMonitor-concept2modelC-esp32c3-7.2.0-lollo.2-20261230.bin`), puoi installarla dal telefono via Bluetooth, senza computer.

**Prima di iniziare:**

- salva il file `.bin` nel telefono (da WhatsApp, Gmail o Drive: "Salva" / "Scarica", di solito finisce nella cartella **Download**);
- tieni il telefono **vicino alla scheda** (meno di un metro) e lo schermo **acceso** per tutta la durata;
- la scheda deve restare alimentata: non staccare il cavo USB.

**Procedura:**

1. Collegati alla scheda (vedi "Collegarsi alla scheda").
2. Tocca l'icona **ingranaggio** (Settings) e apri la scheda **General**.
3. In fondo alla pagina c'è la riga **FW Version:** con un numero (la data del firmware installato, per esempio `20261218`). Annotalo.
4. Accanto a FW Version tocca l'icona **foglio con la freccia in su** ("Upload firmware").
5. Si apre la scelta dei file di Android: apri **Download** e scegli il file `.bin` ricevuto.
6. Compare la finestra **"Update in progress"** con la barra di avanzamento e il tempo stimato (ETA). **Non cambiare pagina, non chiudere Chrome, non spegnere lo schermo** finché non finisce (alcuni minuti).
7. Alla fine compare **"Update complete — Firmware update was successful, device will restart"**: la scheda si riavvia da sola.
8. Ricollegati con l'icona **Bluetooth** e riapri Settings → General: **FW Version** deve indicare la data del nuovo firmware (per questa versione **20261230**).
9. Controlla in Settings → Rowing → Machine che **Impulses Per Revolution** sia ancora quello giusto (le impostazioni restano salvate, ma è meglio verificare).

> **Se compare un errore** ("Update error", "Abort error") o la connessione cade a metà: la scheda continua a usare il firmware precedente, non si rompe. Ricollegati e ripeti dal punto 2, con il telefono più vicino.
>
> **Attenzione:** se accanto a FW Version compare anche un'altra icona ("Firmware update available"), **non usarla**: installerebbe la versione originale del progetto, senza le nostre modifiche. Usa solo il file che ti mandiamo.

# 1. Impostare gli impulsi per giro

"Impulsi per giro" indica quanti segnali manda il sensore a ogni giro del volano. Se il valore è sbagliato, velocità, potenza e distanza escono sbagliate.

**Valore da impostare per il collaudo: 2**

1. Tocca l'icona **ingranaggio** (Settings) in alto a destra.
2. Apri la scheda **Rowing**.
3. Apri la sezione **Machine**.
4. Sposta il cursore **Impulses Per Revolution** su **2**. Il valore compare tra parentesi: "Impulses Per Revolution (2)".
5. Tocca **Save** e aspetta circa **5 secondi**.
6. Tocca **Cancel** e conferma la chiusura nel messaggio che compare in basso ("Close without saving?").
7. Ricollegati con l'icona **Bluetooth** (vedi "Collegarsi alla scheda").

> **Perché Save e poi Cancel:** dopo il Save la scheda salva il valore e **si riavvia**. La WebGUI dovrebbe ricollegarsi e chiudere la finestra da sola, ma per un malfunzionamento noto non ci riesce e la finestra resta aperta. Il valore però è già salvato: il Cancel chiude solo la finestra e il messaggio "unsaved changes" si può ignorare.

**Per controllare:** dopo esserti ricollegato riapri Settings → Rowing → Machine e verifica che indichi **2**. Il valore viene letto dalla scheda, quindi se è corretto è stato salvato. Chiudi con **Cancel**.

# 2. Attivare la registrazione dei dati

La WebGUI può salvare nel telefono i **tempi tra un impulso e l'altro** (delta time). Sono i dati grezzi del sensore: da questi possiamo ricalcolare tutto in laboratorio e regolare il software.

1. Tocca l'icona **ingranaggio** (Settings).
2. Apri la scheda **General**.
3. Nella sezione **Delta Times:** spunta **Bluetooth**.
4. Lascia **SdCard** non spuntato.
5. Tocca **Save**.

Questa volta la finestra si chiude da sola: la scheda non si riavvia. L'impostazione resta salvata nella scheda anche se la spegni, quindi basta farlo una volta.

> Il campo **Log Level** non serve per il collaudo, lascialo com'è.

## Registrare una sessione

I dati vengono salvati in una **sessione**. Per ogni prova:

- **Prima** di iniziare a remare tocca **Start** (icona ▶, "play").
- **Alla fine** della prova tocca **Stop** (icona ■, "stop").

Ogni coppia Start/Stop crea una sessione separata nel registro (Logbook). Annota l'ora di inizio di ogni prova: ti servirà per riconoscere le sessioni.

# 3. Inviare i dati

1. Tocca l'icona **bandierina a scacchi** (Logbook).
2. Si apre l'elenco delle sessioni con data e ora (**Date**), durata (**Time**), distanza e numero di colpi (**Strokes**).
3. Nella riga della sessione da inviare, colonna **Actions**, tocca l'icona **freccia verso il basso** (download).
4. Scegli **JSON**.
5. Si apre il menu **Condividi** di Android con **due file**:
   - `<data ora> - session.json`: i valori mostrati a schermo (watt, colpi, distanza…);
   - `<data ora> - deltaTimes.json`: i dati grezzi del sensore. **È il file più importante.**
6. Scegli l'app con cui inviarli (WhatsApp, Gmail, Google Drive…) e mandali a: **\_\_\_\_\_\_\_\_\_\_\_\_\_\_** *(da compilare)*.
7. Ripeti per ogni sessione di prova.

> **Se compare solo `session.json`** la registrazione non era attiva: torna al punto 2 e ripeti la prova.
>
> **Se il menu Condividi non compare** i file vengono scaricati nella cartella **Download** del telefono. Li trovi con l'app **File** (o "Gestione file") → **Download**, e da lì puoi condividerli.

**Alternativa (tutte le sessioni in un solo file):** nel Logbook tocca **Export** in basso. Viene creato un unico file `database.json` con tutte le sessioni. Il file può essere grande.

# 4. Piano di collaudo

Fai le 4 prove in quest'ordine, con una sessione (Start → Stop) per ciascuna.

**Il damper.** È la leva sul lato della carcassa del volano, con una scala numerata da 1 a 10. Apre e chiude le prese d'aria del volano:

- numero alto: entra più aria, il volano frena di più e la remata è più "pesante";
- numero basso: remata più leggera.

Il software misura proprio questa frenata (il **drag factor**), quindi cambiando il damper cambiano i valori. Per le prove 1, 2 e 3 mettilo su **5** e **non toccarlo**. Solo nella prova 4 si cambia. Se per qualche motivo usi un'altra posizione, annotala nella scheda in fondo.

## Prova 1 — Connessione e conteggio colpi (1 minuto)

**Cosa fare:** collegati, tocca Start, fai **10 colpi lenti** contandoli ad alta voce, poi tocca Stop.

**Esito atteso:**

- la WebGUI resta collegata per tutta la prova;
- il numero di colpi sale di 1 a ogni colpo e alla fine indica **10** (tolleranza ±1);
- i valori a schermo cambiano mentre remi.

*Se i colpi restano a 0 o salgono a caso, il problema è nel segnale del sensore: fermati e avvisaci.*

## Prova 2 — Remata costante (3 minuti)

**Cosa fare:** Start, poi **3 minuti a ritmo costante e moderato** (circa 20-22 colpi al minuto), poi Stop.

**Esito atteso:**

- la cadenza (colpi/min) mostrata è stabile e vicina a quella reale (±2);
- **drag factor diverso da zero**, con un valore stabile tra un colpo e l'altro;
- watt maggiori di zero e la distanza che aumenta.

*I valori di watt e distanza potrebbero non coincidere con quelli del monitor Concept2 originale: il software non è ancora tarato su questa macchina. Non è un errore, annotali comunque. Se il drag factor resta a zero, annotalo: i dati registrati ci servono comunque.*

## Prova 3 — Cambio di intensità e pausa (circa 3 minuti)

**Cosa fare:** Start, poi:

1. 1 minuto **piano** (circa 18 colpi/min);
2. 1 minuto **forte** (circa 26-28 colpi/min);
3. **30 secondi fermo** con le mani sulla maniglia;
4. 30 secondi di ripresa a ritmo moderato;
5. Stop.

**Esito atteso:**

- nel minuto "forte" watt e cadenza sono chiaramente più alti che nel minuto "piano";
- durante i 30 secondi di pausa i colpi non aumentano;
- alla ripresa i dati ripartono **senza riconnettersi** manualmente.

## Prova 4 — Cambio del damper (circa 4 minuti)

Serve a capire se il drag factor segue i cambi del damper come il monitor Concept2. **Fai tutta la prova in un'unica sessione**: un solo Start all'inizio e un solo Stop alla fine.

**Cosa fare:** damper su **1**, Start, poi a ritmo moderato e costante (circa 20 colpi/min):

1. 1 minuto con damper su **1**;
2. fermati qualche secondo, porta il damper su **5**, 1 minuto di remata;
3. fermati qualche secondo, riporta il damper su **1**, 1 minuto di remata;
4. continua ancora 1 minuto su **1**;
5. Stop.

**Alla fine di ogni minuto** annota nella tabella il drag factor della WebGUI e quello del monitor Concept2.

| Minuto | Damper | Drag WebGUI | Drag Concept2 |
|---|---|---|---|
| 1 | 1 |  |  |
| 2 | 5 |  |  |
| 3 | 1 |  |  |
| 4 | 1 |  |  |

**Esito atteso:**

- con damper 5 il drag factor è più alto che con damper 1, sia nella WebGUI sia sul Concept2;
- nei minuti 3 e 4 il drag factor della WebGUI torna vicino al valore del minuto 1, come quello del Concept2.

*Se la WebGUI non torna al valore iniziale è proprio il difetto che stiamo cercando: completa comunque la prova e invia i file.*

## Scheda da compilare

| Prova | Ora inizio | Esito (OK / Non OK) | Note (valori letti, anomalie) |
|---|---|---|---|
| 1 — Colpi |  |  |  |
| 2 — Costante |  |  |  |
| 3 — Intensità |  |  |  |
| 4 — Damper |  |  | (tabella della prova 4) |

Se è ancora montato il **monitor Concept2 originale**, annota anche i valori che mostra (watt medi, cadenza, drag factor): ci servono per il confronto.

Posizione del damper usata nelle prove 1–3: \_\_\_\_

Al termine invia i file delle 4 sessioni (sezione 3) insieme a una foto di questa scheda compilata.
