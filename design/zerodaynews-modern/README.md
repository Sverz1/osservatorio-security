# ZeroDayNews · Tre proposte desktop

**Per decidere cosa aggiornare partirei da M2 Advisory.** Le cinque righe hanno prodotto, codice e CVSS nelle stesse posizioni. M1 mantiene il ritmo del sito attuale per chi alterna vulnerabilità e cronaca. M3 dà più spazio al contesto e alla nota dell’Osservatore.

| File FigCraft | Anteprime a 1440 × 1000 | Feed | Banda per lato | Notizie visibili |
| --- | --- | ---: | ---: | ---: |
| [M1 · Quotidiano](ZeroDayNews-M1-Quotidiano.figcraft) | [Chiaro](M1-chiaro.png) · [Scuro](M1-scuro.png) | 620 px | 160 px | 4 |
| [M2 · Advisory](ZeroDayNews-M2-Advisory.figcraft) | [Chiaro](M2-chiaro.png) · [Scuro](M2-scuro.png) | 646 px | 152 px | 5 |
| [M3 · Reader](ZeroDayNews-M3-Reader.figcraft) | [Chiaro](M3-chiaro.png) · [Scuro](M3-scuro.png) | 598 px | 180 px | 3 |

## Scelte di lettura

- **M1** apre con la data e la selezione in evidenza. La riga CVE segue il titolo. I collegamenti alla vicenda raggruppano le fonti correlate. La ricerca ha un fondo leggero e le categorie riprendono le icone del sito.
- **M2** integra la ricerca nella testata. La prima riga di ogni avviso allinea gravità, identificativo, prodotto, CVSS e indicazioni PoC o KEV dove presenti. Seguono titolo, sintesi operativa e fonte. Il verde del pulsante di discussione è più tenue per dare precedenza ai dati.
- **M3** usa Source Serif 4 per i titoli, Inter per il testo e una semplice linea sotto la ricerca. L’identificativo apre la notizia. Nel dettaglio a destra ogni codice è associato al prodotto.

La ricerca resta centrale con il tasto `/`. La timeline ha una colonna dedicata. Il 18 dicembre è in alto e il 17 è aperto con 71 notizie e 21 CVE. Le tacche colorate distinguono i livelli presenti e la loro lunghezza cresce con il numero di CVE distinte. Una tacca neutra indica un giorno senza CVE nel campione. M1 e M3 mostrano quattro esempi del 17, M2 ne mostra cinque per punteggio. Il dettaglio lascia sempre libero il feed.

Il tasto **Commenta su MZ** usa IBM Plex Mono, bordo squadrato e ombra netta. L’icona mantiene i sei tracciati di [macchinazero.svg](../../assets/macchinazero.svg) su griglia 16 × 16. Le superfici sono opache, senza gradienti o sfocature.

## Palette

| Uso | Chiaro | Scuro |
| --- | --- | --- |
| Bande laterali | `#101014` | `#0C0D10` |
| M1 · fondo e selezione | `#F5D0C5` · `#E8B5A5` | `#1E2025` · `#383B43` |
| M2 · fondo e avvisi | `#F0C5B8` · `#F5D0C5` | `#191D22` · `#23282F` |
| M3 · fondo e testo | `#F5D0C5` · `#2C1D1D` | `#222224` · `#F3EDE6` |
| Critica · alta | `#6C2E8B` · `#A32635` | `#C7A4FF` · `#FF8489` |
| Media · bassa | `#8A4108` · `#6E5100` | `#FFAA68` · `#E4C661` |

## Campione e limiti

La schermata rappresenta il **18 dicembre 2026 alle 14:31**. Ho mantenuto i totali richiesti di **206 notizie e 33 fonti**. Le 178 selezionate, i conteggi di categoria, le 71 notizie del 17 e la cronaca del 18 riprendono gli screenshot. La copia locale di `data.js` contiene 204 notizie e 34 fonti, con articoli fino al 17 e 73 notizie non scartate quel giorno.

Ho adattato i titoli e le sintesi in italiano e scelto l’ordine delle notizie per illustrare ciascuna vista. Codici, punteggi e distribuzione giornaliera delle CVE sono stati confrontati con il campione locale. Le 21 CVE del 17 comprendono 12 critiche, 7 alte e 2 medie. La notizia Node.js nel campione è priva di identificativo e punteggio. I contenuti illustrano il layout e non sono stati verificati con fonti esterne.

In modalità prototipo **sole e luna cambiano tema** in entrambi i sensi. Ricerca, filtri, preferiti, timeline, collegamenti e azioni editoriali sono rappresentati nello stato visibile. I frame hanno dimensioni fisse. Non sono incluse viste mobili o integrazioni con il sito.

## Verifiche e riproduzione

Ogni documento contiene una pagina e due frame principali, `Chiaro` e `Scuro`. Il generatore crea testi, forme, vettori, gruppi di contenuti e variabili colore tramite `figcraft-cli mcp`. Esporta ogni frame con `figcraft-cli export` a scala 1.

| Documento | Nodi da `figcraft-cli info` | Variabili | Testi per frame | Tasti MZ per frame | Contrasto minimo chiaro / scuro |
| --- | ---: | ---: | ---: | ---: | ---: |
| M1 | 541 | 21 | 113 | 4 | 5,10:1 / 6,08:1 |
| M2 | 605 | 19 | 142 | 5 | 5,10:1 / 6,29:1 |
| M3 | 419 | 18 | 99 | 3 | 5,10:1 / 6,74:1 |

- Nessun font mancante e nessuna immagine raster incorporata nei documenti. Dimensioni e destinazioni dei cambi tema verificate nei file salvati.
- Controllo dei limiti dei testi e delle icone, delle sovrapposizioni e dei sei PNG a dimensione reale. Nessun taglio o accavallamento rilevato.
- Contrasto calcolato dalla luminanza relativa del colore del testo e del fondo prevalente nella sua area sul PNG. La misura riguarda i testi negli stati mostrati.
- Verificati i colori dei pixel delle 24 icone MZ e le bande scure su tutta l’altezza. Due esportazioni successive hanno prodotto gli stessi hash SHA-256 per tutti i PNG.

Per rigenerare gli elaborati da questa cartella usare Python 3 con Pillow e fontTools, FigCraft CLI 0.11.2 e i font Inter, IBM Plex Sans, IBM Plex Mono e Source Serif 4. Il comando riscrive i file di progetto e le anteprime. Si può aggiungere `M1`, `M2` o `M3` per limitarsi a una proposta.

```sh
python3 -B genera.py
```
