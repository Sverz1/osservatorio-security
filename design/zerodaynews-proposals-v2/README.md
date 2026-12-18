# ZeroDayNews · Sei varianti desktop

**ASTRA · 1440 × 1000 px · 18 dicembre 2026**

Chi torna sul sito alle 14:31 vuole vedere cosa è cambiato e ritrovare una notizia del 17 dicembre. Il punto delicato è aprire la timeline mentre si legge il feed. Nello screenshot di partenza le CVE finiscono sopra il titolo e la nota. In tutte le varianti la tacca del 17 raggiunge il dettaglio in uno spazio riservato sulla destra. Il testo centrale resta visibile.

Per confrontare le proposte partirei da **V5**, la più vicina al sito, e **V1**, che introduce un bordo luminoso intorno a ogni notizia. **V3** mostra quante righe si guadagnano rinunciando alle sintesi nella prima vista.

## Tavole

Ogni nome apre il documento FigCraft con i frame **Chiaro** e **Scuro**. Le anteprime sono esportate dai rispettivi frame in scala 1×.

| Documento nativo | Anteprime | Differenza principale |
| --- | --- | --- |
| [V1 Glass Edge](ZeroDayNews-V1-Glass-Edge.figcraft) | [Chiaro](V1-chiaro.png) · [Scuro](V1-scuro.png) | Bordo sottile e riflesso sulle schede. Ricerca e Breaking emergono dal fondo. Le fonti seguono la sintesi. |
| [V2 Editoriale](ZeroDayNews-V2-Editoriale.figcraft) | [Chiaro](V2-chiaro.png) · [Scuro](V2-scuro.png) | Titoli in Source Serif 4, date sottolineate e filtri senza pittogrammi di categoria. Vetro limitato a ricerca e Breaking. |
| [V3 Newsroom Densità](ZeroDayNews-V3-Newsroom-Densita.figcraft) | [Chiaro](V3-chiaro.png) · [Scuro](V3-scuro.png) | Dieci righe oltre alle due Breaking, contro sei nelle altre proposte. Orario UTC e fonte in colonna, metadati in IBM Plex Mono. Solo la riga attiva ha il bordo in vetro. |
| [V4 Apple Soft](ZeroDayNews-V4-Apple-Soft.figcraft) | [Chiaro](V4-chiaro.png) · [Scuro](V4-scuro.png) | Pannello filtri traslucido, ricerca a capsula e profili arrotondati. I simboli grandi identificano fonte o prodotto prima del titolo. |
| [V5 Carta Quiete](ZeroDayNews-V5-Carta-Quiete.figcraft) | [Chiaro](V5-chiaro.png) · [Scuro](V5-scuro.png) | Date e cuori nel margine, divisori centrati e cornice aperta sul Breaking. Superfici piane, lieve sfocatura sulla ricerca e righello con le 21 CVE. |
| [V6 Segnale](ZeroDayNews-V6-Segnale.figcraft) | [Chiaro](V6-chiaro.png) · [Scuro](V6-scuro.png) | Fonte prima del titolo, gravità prima del codice e maggiore contrasto per la notizia attiva. Il radar dello scudo del sito ricompare soltanto nel Breaking. |

## Palette

Il chiaro usa il rosa cipria **`#F5D0C5`**, il petalo **`#F0C5B8`** e il rosa più intenso **`#E8B5A5`**. I piani di lettura variano per opacità. I colori della tabella sono valori di base, prima di trasparenze, riflessi e sfumature.

| Variante | Accento chiaro | Fondo scuro | Superficie scura | Accento scuro |
| --- | --- | --- | --- | --- |
| V1 · Petrolio | `#005E5A` | `#102328` | `#182F34` | `#91DDCE` |
| V2 · Grafite blu | `#8E362B` | `#191F2A` | `#202937` | `#F5BAA5` |
| V3 · Ardesia | `#244F88` | `#1B232F` | `#202C3A` | `#A2CAFF` |
| V4 · Prugna | `#85375A` | `#251E2C` | `#322938` | `#F4BDD6` |
| V5 · Salvia notte | `#335844` | `#192621` | `#202F29` | `#B5DBC0` |
| V6 · Blu notte | `#184C94` | `#101C32` | `#182943` | `#92C6FF` |

La legenda mantiene quattro livelli. Viola indica gravità critica, rosso alta, arancio media e ocra bassa. Nel dettaglio il nome del livello e il punteggio CVSS affiancano il colore. Inter è il carattere comune per i controlli.

## Cosa confrontare

- **Aggiornamento e filtri.** La ricerca resta fissa sopra i risultati. Le 178 notizie selezionate su 206 si dividono in 176 nel feed e due Breaking fuori dai filtri. La colonna sinistra conserva preferiti, filtri personali, periodo, scartate, Solo con PoC e conteggi. Categorie, generi e 33 fonti scorrono indipendentemente dal feed.
- **Lettura.** La nota dell’Osservatore compare sotto la notizia su Node.js. La seconda Breaking indica quante notizie compongono la vicenda. Il cuore resta distinguibile dal fumetto per il commento su MacchinaZero. Il comando di copia è vicino al codice CVE. “PoC non rilevata” descrive il dato disponibile, senza escludere che ne esistano altre.
- **Timeline.** Una tacca per ognuno dei 59 giorni di calendario, dal 18 dicembre in alto al 21 ottobre in basso. La lente aumenta la distanza tra le date vicine alla selezione. Il colore segue la gravità massima osservata quel giorno. Nel campione tutti i giorni con CVE includono almeno una critica, quindi le relative tacche sono viola. Le tacche neutre più tenui indicano giorni vuoti.
- **Caso limite.** Il 17 dicembre ha 71 notizie e 21 CVE distinte, di cui 12 critiche, 7 alte e 2 medie. V3 e V5 elencano tutti i codici e i punteggi. Le altre mostrano sette esempi ripartiti per gravità, con nomi dei prodotti e accesso previsto all’elenco completo. Il 18 dicembre ha tre notizie senza CVE. Il passaggio da una data all’altra e la selezione tramite tastiera restano da provare nel sito.

## Prototipo e limiti

In modalità presentazione, **Tema scuro** e **Tema chiaro** collegano i due frame. Filtri e notizie hanno contenitori FigCraft con scorrimento verticale. Il prototipo comprende le due Breaking e le prime dodici notizie ordinarie. I conteggi si riferiscono all’intero campione.

La ricerca, il filtraggio, i collegamenti alle fonti, la copia, il salvataggio, i commenti, le impostazioni e il cambio del giorno sono rappresentati graficamente. Il dettaglio è fissato al 17 dicembre. Il punto Live indica l’ora del campione. I titoli e le sintesi sono adattamenti italiani dei dati locali, senza verifica giornalistica esterna. I cuori pieni illustrano uno stato di esempio.

## Verifiche

- `figcraft-cli info --json` sui sei documenti ha confermato una pagina, due frame principali 1440 × 1000, 27 variabili colore, zero immagini importate e nessun font mancante nell’ambiente di esportazione. Testi, tracciati, forme, sfumature ed effetti sono modificabili.
- Il controllo della struttura salvata ha verificato entrambe le destinazioni del cambio tema, i due contenitori scorrevoli per frame, le 59 tacche in ordine e la presenza di contenuto oltre la finestra iniziale.
- Ho ispezionato i 12 PNG a dimensione piena. Ho corretto la distanza fra i mesi e i punteggi in V3 e spostato la fonte fuori dal riflesso del radar in V6. Il controllo dei limiti e delle intersezioni fra testi ha coperto anche le righe fuori vista.
- Il contrasto minimo campionato per i testi visibili è **4,56:1**. La misura usa il colore di testo e un rendering in memoria dei fondi senza scritte, con passo di 2 px. Restano da verificare l’uso con persone reali, il comportamento nel browser, il ridimensionamento e la navigazione da tastiera.
- Una seconda generazione dal campione incorporato ha prodotto 12 PNG con gli stessi SHA-256. Sono rimasti invariati anche gli SHA-256 dei quattro file del sito, del brief e del generatore precedente.

## Rigenerazione

Servono Python 3, Pillow, FigCraft CLI 0.11.2 e i font Inter, IBM Plex Mono e Source Serif 4. [genera.py](genera.py) contiene i dati necessari estratti da `data.js` del 18 dicembre 2026 alle 13:31 UTC, corrispondenti alle 14:31 a Roma. Funziona anche dopo un aggiornamento del feed.

Dalla cartella delle proposte, il primo comando ricrea tutte le tavole. Il secondo limita la rigenerazione alle varianti indicate. Entrambi riscrivono i corrispondenti documenti e PNG nella cartella dello script.

```sh
python3 -B genera.py
python3 -B genera.py V1 V5
```
