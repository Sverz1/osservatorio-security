# ZeroDayNews · Tre proposte desktop

**ASTRA** · 17 dicembre 2026 · 1440 × 1000 px

| Direzione | File FigCraft | Anteprima chiara | Anteprima scura |
| --- | --- | --- | --- |
| A · Cipria Glass | [Apri il progetto A](ZeroDayNews-A-Cipria-Glass.figcraft) | [Chiaro](A-chiaro.png) | [Scuro](A-scuro.png) |
| B · Newsroom Split | [Apri il progetto B](ZeroDayNews-B-Newsroom-Split.figcraft) | [Chiaro](B-chiaro.png) | [Scuro](B-scuro.png) |
| C · Focus Deck | [Apri il progetto C](ZeroDayNews-C-Focus-Deck.figcraft) | [Chiaro](C-chiaro.png) | [Scuro](C-scuro.png) |

Ogni progetto ha una pagina con due frame affiancati, **Chiaro** e **Scuro**. Le anteprime mostrano il primo stato di ciascun tema. Testi, icone, illustrazioni, tacche, sfondi ed effetti si possono modificare separatamente.

## La scena e il metodo Breccia

Alla fine del turno, un’analista apre ZeroDayNews con una mano sul mouse e l’altra sulla tastiera. Deve capire cosa segnalare al collega, trovare il codice di una vulnerabilità e tornare alla fonte. Ha letto di Node.js, ma cerca anche un avviso sui firewall Cisco.

La home attuale tiene bene in vista la ricerca e le Breaking. Per leggere le CVE di un giorno occorre però scoprire che la sottile scala laterale si espande al passaggio del mouse. Le tre proposte mantengono la scorciatoia `/` e aprono già il 17 dicembre. **Prodotto, identificativo e punteggio sono leggibili senza passare il puntatore sulla timeline.**

Il fulmine indica la priorità editoriale. Le tacche colorate rappresentano le singole CVE. Le due informazioni possono divergere. La Breaking di Node.js nel feed non ha un identificativo associato e conserva la nota editoriale. La riga Cisco mostra invece il codice registrato nel feed, gravità, punteggio, PoC e azione di copia.

## Tre modi di decidere cosa leggere

### A · Cipria Glass

La domanda iniziale è «Quanto è urgente questa giornata?». La barra di comando galleggia sopra i filtri. Nel primo riquadro il cristallo esagonale identifica la notizia di apertura. Accanto, il grafico ad anello mostra il totale e le quattro quantità. Il confronto richiede una sola occhiata alla colonna dei numeri. Sotto, quattro righe mantengono il cuore e il collegamento alla fonte nella stessa posizione.

Le frecce cambiano l’apertura. Il cristallo passa dal monogramma JS al simbolo della Giustizia. La timeline e il riepilogo restano fermi. La voce «5 notizie con PoC» è pensata come scorciatoia per lo stesso filtro presente nella barra. La seconda Breaking richiede un gesto per essere letta.

### B · Newsroom Split

La domanda è «Cosa è cambiato dall’ultima volta che ho controllato?». La colonna sinistra conserva selezione, preferiti, filtri e conteggi. Al centro le due Breaking precedono cinque notizie ordinate per ora. La prima usa un grande titolo con grazie, la seconda introduce la vicenda collegata. Un filetto distingue il blocco urgente dal flusso cronologico.

L’orario ha una colonna dedicata. Il titolo di Booking.com può andare a capo senza spostare l’ora o i comandi. A destra si confrontano prima sette giorni, poi gli identificativi della data selezionata. Il prezzo della densità è una colonna di lettura più stretta. **È la direzione che proverei per prima con chi monitora il sito durante tutto il turno**, perché mostra entrambe le urgenze e i filtri nello stesso momento.

### C · Focus Deck

La domanda è «Cosa devo ricordare del 17 dicembre?». Data e conteggi aprono il percorso. Le pillole delimitano la selezione. La copertina sovrapposta alle altre schede contiene le due Breaking sfogliabili. Il segnale luminoso sulla cresta è un’illustrazione vettoriale, senza significato quantitativo.

La griglia sottostante offre quattro letture rapide. L’azione in basso a sinistra dipende dalla notizia e porta alla vicenda oppure al prompt. «Leggi» resta a destra. Sul margine, le date fanno da indice verticale. Questa direzione dedica più superficie a ogni titolo e richiede di sfogliare la seconda urgenza.

## Cosa provare in FigCraft

Avvia la presentazione dal frame **Chiaro**.

| Gesto collegato nel prototipo | Risposta |
| --- | --- |
| Premi sole o luna | Passi al frame dell’altro tema. |
| In A e C, premi una freccia nella Breaking | Alterni le due aperture e il relativo contesto, senza cambiare la lista. In B entrambe sono già aperte. |
| Premi **+3 CVE** nella notizia DPS Telecom | I quattro codici del record, ordinati per punteggio, sostituiscono la sintesi nello stesso spazio. In A e B sono affiancati, in C sono disposti su quattro righe. |
| Premi **×** nel dettaglio | Torni alla notizia senza spostare i contenuti vicini. |

Il gruppo di variabili `Prototipo` controlla la visibilità degli stati. I livelli alternativi sono già nel documento. I colori sono raccolti separatamente in 25 variabili con modalità Chiaro e Scuro. I gradienti delle illustrazioni, le trasparenze locali e le ombre si modificano sui livelli interessati.

### Comportamenti previsti per il sito

- `/` o clic mette a fuoco la ricerca. Categorie, genere, fonti e periodo aprono le opzioni vicino al comando. Solo con PoC e scartate agiscono sulla selezione. L’ingranaggio raccoglie impostazioni, filtri salvati e aiuto.
- Il cuore salva la notizia. Titolo e freccia diagonale aprono la fonte. «La vicenda» riunisce gli aggiornamenti correlati. La discussione su MZ rimane tra le azioni dell’articolo, fuori dal primo livello.
- «Copia prompt fix» è distinto dall’apertura della fonte. La conferma «Prompt copiato» è prevista accanto al comando. L’azione riguarda gli appunti e non applica modifiche ai sistemi.
- Un giorno si seleziona con clic oppure con Tab e Invio. Il dettaglio si aggiorna a fianco della data in A e C, sotto l’indice in B. L’informazione deve restare accessibile anche senza hover. La selezione di una CVE riporta alla notizia corrispondente. In caso di punteggio assente, il testo previsto è «Gravità non disponibile».

## Colore e materiali

Il tema chiaro parte in tutte le direzioni da **#F5D0C5**, con **#F0C5B8** e **#E8B5A5**. Il rosa proviene dal brief. Griglie, marchio e illustrazioni sono specifici di ZeroDayNews. I valori a otto cifre includono l’opacità finale.

| Token | A chiaro | A scuro | B chiaro | B scuro | C chiaro | C scuro |
| --- | --- | --- | --- | --- | --- | --- |
| Base | `#F5D0C5` | `#14282E` | `#F5D0C5` | `#171F29` | `#F5D0C5` | `#211F2D` |
| Superficie principale, prima tinta | `#FFFAF8EF` | `#2C4349E8` | `#FFFBF9ED` | `#1D2734EE` | `#FFFFFFEB` | `#313141EF` |
| Testo primario | `#2C2224` | `#EAF3F2` | `#2D2020` | `#EBEEF4` | `#302127` | `#F1EFF7` |
| Testo secondario | `#6E5959` | `#AEC0C3` | `#6A5757` | `#ABB8CA` | `#644E53` | `#C8C5D5` |
| Azione primaria | `#443034` | `#B3EADA` | `#462C2D` | `#E8BDB0` | `#402A34` | `#EBC6BE` |
| Link | `#7D4242` | `#9DDDD2` | `#884337` | `#F1B8AA` | `#864355` | `#F0B8B8` |

| Tacche | Critica | Alta | Media | Bassa |
| --- | --- | --- | --- | --- |
| Chiaro | `#8952D9` | `#E04B55` | `#EF8B32` | `#E2B431` |
| Scuro | `#B791FF` | `#F27880` | `#F9A35D` | `#F4CF63` |

I badge usano varianti di testo più scure o più chiare della tacca. Inter compone l’interfaccia, IBM Plex Mono distingue codici e orari, Source Serif 4 firma l’apertura di B. Raggi principali di 27–28 px in A, 24 px per la cornice di B e 22 px per le schede di C. Le superfici combinano angoli continui, bordi sottili, gradienti, vetro e sfocatura di fondo. B concentra il vetro sulla barra e sulla navigazione per preservare la continuità del testo.

## Dati e casi scomodi

Il campione deriva dal `data.js` locale consultato il 18 dicembre. La data di riferimento è fissata al **17 dicembre 2026**, come richiesto. Gli orari delle notizie derivano dal campo `added` in UTC. «Live · 23:50» e i due preferiti illustrano uno stato d’uso. I titoli sono adattamenti italiani e la lista è un estratto scelto per mettere alla prova l’impaginazione. Le notizie e i punteggi non sono stati verificati con fonti esterne.

- **Molte CVE**. Tra le 73 notizie selezionate del 17 ci sono 21 codici distinti nei campi strutturati, di cui 12 critici, 7 alti, 2 medi e 0 bassi. Una tacca equivale a un codice distinto in quel giorno. La lista a destra mostra un sottoinsieme con il totale esplicito. Il dettaglio DPS usa i quattro codici del campo `cve`. Il testo esteso del bollettino ne menziona altri.
- **Un dato assente**. Il 14 dicembre ha nove notizie e zero CVE associate. Il 13 non ha notizie selezionate. Il 12 ne ha una e zero CVE. La timeline conserva tutti e tre i giorni, senza assegnare gravità fittizie.
- **Titoli e badge**. La notizia Booking.com prova la fonte lunga e il ritorno a capo. La riga Cisco combina fonte, categoria, ora, codice, gravità, CVSS, PoC e copia. Nella prima prova il dettaglio DPS copriva parte della notizia adiacente. La versione consegnata sostituisce solo il contenuto di DPS.

## Verifiche e limiti

| Progetto | Nodi nel file | Livelli di testo per tema, inclusi gli stati | Minimo campionato chiaro / scuro |
| --- | ---: | ---: | --- |
| A | 837 | 124 | 4,97 / 4,78 |
| B | 655 | 131 | 5,25 / 6,22 |
| C | 1.237 | 121 | 5,05 / 4,97 |

- FigCraft CLI 0.11.2 ha riaperto i tre documenti senza riparazioni. `info --json` conferma due soli frame di primo livello per file, zero immagini incorporate e zero font mancanti nell’ambiente usato.
- Ho confrontato contenuti, posizioni locali e dimensioni dei testi tra i due temi. Ho controllato i riquadri rispetto al contenitore e alle altre scritte e ispezionato i sei PNG esportati a 1×. Ho verificato le azioni salvate e renderizzato gli stati alternativi modificando le variabili in memoria.
- Il controllo del contrasto confronta la tinta del testo con lo sfondo renderizzato a scritte nascoste, campionato ogni due pixel nelle relative aree. I valori in tabella sono rapporti rispetto a 1, arrotondati. La misura riguarda questi fondi e questi testi. Restano da verificare icone, navigazione da tastiera, lettori di schermo e contrasto su contenuti in movimento.
- I collegamenti elencati in «Cosa provare» sono configurati nel prototipo. Le prove sono state eseguite tramite CLI, senza simulare clic nel presentatore grafico. Ricerca, feed, lingua, salvataggi, filtri, apertura delle fonti, cambio giorno e copia sono rappresentazioni visive. Le tavole coprono il desktop, con posizionamento fisso. Traduzione completa, mobile e tempi di lettura richiedono prove separate.

## Rigenerazione

[Il generatore Python](genera.py) usa FigCraft MCP su stdio e un campione fisso per rendere ripetibile il confronto. Dalla cartella delle proposte, con Python 3, Pillow, i font indicati e `figcraft-cli` nel PATH, esegui `python3 -B genera.py` per ricreare tutti i file o `python3 -B genera.py B` per la sola direzione B. La rigenerazione sovrascrive i relativi file FigCraft e PNG. Conserva una copia delle eventuali modifiche manuali.
