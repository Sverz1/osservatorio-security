# ZeroDayNews · Apple Soft semplificata

**ASTRA · Quattro studi desktop · 1440 × 1000 px**

Partirei da **S1 Linea**. Si leggono cinque notizie complete oltre alle due Breaking. Il bordo individua subito la prima notizia e il dettaglio del 17 dicembre resta a destra, senza coprire il feed. Per valutare quanto aiuti una cornice su ogni notizia, il confronto più diretto è con **S2 Bordo**.

## Tavole

Ogni documento contiene i frame **Chiaro** e **Scuro**. La colonna “In vista” conta le notizie ordinarie interamente visibili prima di scorrere. Le due Breaking sono sempre presenti.

| Documento FigCraft | PNG a 1× | In vista | Differenze |
| --- | --- | ---: | --- |
| [S1 · Linea](ZeroDayNews-S1-Linea.figcraft) | [Chiaro](S1-chiaro.png) · [Scuro](S1-scuro.png) | 5 | Ricerca sottolineata, divisori sottili e vetro sulla prima notizia. Dettaglio CVE sul fondo. |
| [S2 · Bordo](ZeroDayNews-S2-Bordo.figcraft) | [Chiaro](S2-chiaro.png) · [Scuro](S2-scuro.png) | 6 | Ricerca a capsula e schede da 100 px con profilo traslucido. Il dettaglio del giorno ha un bordo leggero. |
| [S3 · Aria](ZeroDayNews-S3-Aria.figcraft) | [Chiaro](S3-chiaro.png) · [Scuro](S3-scuro.png) | 4 | Titoli da 21,5 px, righe da 136 px e spazio libero tra le notizie. Sei categorie in vista. Nella timeline bastano codice e punteggio. |
| [S4 · Compatta](ZeroDayNews-S4-Compatta.figcraft) | [Chiaro](S4-chiaro.png) · [Scuro](S4-scuro.png) | 9 | Righe da 76 px con titolo e una sola riga di metadati. Genere aperto, separatori tra i giorni. |

## Lettura e comandi

Il lettore torna alle 14:31 e vuole controllare il giorno precedente. La testata mostra Live e l’ora di aggiornamento. Il feed scorre al centro, con i filtri a sinistra e la timeline fissa a destra. Le due Breaking condividono la fonte e la data. Il cuore pieno indica una notizia salvata di esempio.

La timeline conserva 59 giorni dal **18 dicembre** in alto al **21 ottobre** in basso. La seconda tacca porta al **17 dicembre**, con 71 notizie, tre CVE critiche in evidenza e il totale di 21. I punteggi CVSS sono allineati e separati dai numeri del calendario. S1 e S2 aggiungono il prodotto. La tacca colorata indica la gravità massima giornaliera. Nel campione ogni giorno con CVE include almeno una critica, quindi tutte le tacche colorate sono viola. Il 18 ha tre notizie senza CVE associate.

**Macchina Zero** compare sulla prima notizia di ciascun giorno. Il pulsante usa i sei tracciati di [macchinazero.svg](../../assets/macchinazero.svg) a 16 × 16 px, IBM Plex Mono Bold, bordo squadrato e ombra piena di 2 px. Nessun effetto vetro o sfocatura sul pulsante. Per le altre notizie il progetto prevede di mostrare le azioni al passaggio del puntatore o al focus da tastiera.

## Palette

| Ruolo | Chiaro | Scuro |
| --- | --- | --- |
| Fondo e sfumature | `#F5D0C5` · `#F0C5B8` · `#E8B5A5` | `#251E2C` · `#322938` · `#4C394F` |
| Titoli e link | `#301F2D` · `#803452` | `#FBF2F9` · `#F4BDD6` |
| Live e Breaking | `#005E46` · `#A3223C` | `#6FE2B4` · `#FF9CA9` |
| Fondo e bordo MZ | `#E5F4EB` · `#147566` | `#1D3438` · `#78D4BD` |

I colori indicati precedono trasparenze e sfumature. Una luce diffusa attraversa le tre colonne. Inter è il carattere principale. IBM Plex Mono distingue codici, punteggi e pulsanti MZ.

## Verifiche

- **Struttura.** FigCraft MCP ha creato i documenti. `figcraft-cli info --json` conferma per ciascuno una pagina, due frame principali 1440 × 1000, 21 variabili colore, zero immagini importate e nessun font mancante. S1 ha 597 nodi, S2 ne ha 577, S3 ne ha 545 e S4 ne ha 583. V4 ne aveva 1.389.
- **Esportazione.** Otto PNG esportati con `figcraft-cli export` e ispezionati a dimensione piena. Verificati limiti dei testi, intersezioni con altri testi, simboli e divisori, ordine delle tacche e due pulsanti MZ visibili per frame. Nessun taglio o sovrapposizione rilevati. Controllati anche i sei colori dell’icona pixel in ciascun PNG.
- **Contrasto dei testi visibili.** Minimo di **4,73:1 in chiaro** e **5,16:1 in scuro**. Il calcolo confronta il colore pieno di ciascun testo con ogni pixel dello sfondo renderizzato in memoria senza scritte. La prova riguarda le tavole desktop.
- **Integrità.** Gli hash SHA-256 dei file del sito esaminati, dell’icona MZ, del brief e dei riferimenti V4 sono rimasti invariati.

## Prototipo e limiti

Il comando del tema collega i due frame in entrambe le direzioni. Il feed contiene 12 notizie ordinarie e due Breaking. Le destinazioni e lo scorrimento verticale sono verificati nella struttura del file. Ricerca, filtri, commenti, salvataggi, copia, cambio del giorno e apertura dei dettagli sono rappresentati graficamente. Il comportamento nel browser, la tastiera, il mobile e l’uso con lettori reali restano da provare.

Per confrontare le varianti con V4, il generatore usa la sua istantanea del **18 dicembre 2026 alle 14:31 di Roma**. Il conteggio di 178 su 206 include 176 notizie ordinarie e le due Breaking. Il `data.js` esaminato durante il lavoro riportava 72 notizie ordinarie il 17 e nessuna il 18. Ora e contenuti sono fissi. I titoli e le sintesi sono adattamenti italiani per il confronto visivo, senza verifica giornalistica esterna.

## Rigenerazione

[genera.py](genera.py) richiede Python 3, Pillow, FigCraft CLI 0.11.2, Inter, IBM Plex Mono e l’SVG MZ nella cartella originale del progetto. Dalla cartella di queste tavole, il primo comando ricrea tutti i documenti e gli otto PNG. Il secondo riscrive solo S1 e S3.

```sh
python3 -B genera.py
python3 -B genera.py S1 S3
```
