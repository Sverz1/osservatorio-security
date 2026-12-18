# GeoNews · criteri e copertura del 18 dicembre 2026

Il [registro versionato](../geo/sources.csv) descrive i candidati. L’ID collega ogni riga all’[audit tecnico](feed-audit.csv) e, per i canali attivi, a `checks` nello [snapshot](../geo/news.json). Il campo `latest` è la data della notizia più recente. `checked` indica l’ultimo tentativo, `success` l’ultimo controllo valido, anche con risposta 304, e `updated` l’ultima acquisizione di dati. Nel registro `type` indica il tipo di pubblicazione, `region_hint` la specializzazione territoriale e `publisher_country` la sede o edizione di riferimento. Per il Parlamento europeo è stata usata Strasburgo. Un comunicato rimane identificato come fonte istituzionale.

## Esito delle verifiche

- Dei 64 URL del CSV ricevuto, 63 hanno superato la verifica tecnica. Su Premium Times non è stato possibile verificare il certificato del dominio. Aggiungendo altri 34 candidati si arriva a 90 verifiche positive su 98. La selezione editoriale comprende 21 feed, 20 nomi di testata e 13 gruppi. Cinque feed arrivano dal CSV e sedici dalla ricerca successiva.
- Gli altri sette esiti negativi riguardano EU News (429), FirenzeToday (403), SWI (410), Wikinotizie (campi incompleti), Global Voices in italiano (vecchio), Pressenza in inglese (formato rifiutato) e il precedente indirizzo di Brasil de Fato (404). Per quest’ultimo funziona il [canale WordPress](https://www.brasildefato.com.br/feed/). I codici HTTP sono osservazioni al momento del controllo.
- Per ogni canale sono stati richiesti RSS, RDF o Atom leggibili entro 4 MB, almeno due elementi con titolo, URL Web pubblico e data con fuso, e una notizia negli ultimi 3, 7 o 14 giorni secondo il registro. Il [controllo HEAD di un articolo per canale attivo](articles-audit.csv) ha dato 19 risposte 200 e due 403 sul Parlamento europeo. Restano i collegamenti diretti presenti nei due canali ufficiali. Il controllo non copre ogni destinazione, il suo contenuto o cambiamenti futuri.
- Oltre ai problemi tecnici, `deny` esclude una fonte per le condizioni note, `hold` la sospende per dubbi di riuso, affidabilità del canale o verifiche mancanti. Solo `headline` (14, titolo originale e attribuzione) ed `extract` (7, anche un estratto breve se disponibile) entrano nella build. Per i casi dubbi la colonna `terms` può rinviare al sito della testata. I termini non sono stati accertati per tutti i candidati sospesi.

## Condizioni e limiti

La scelta presuppone un lettore pubblico senza finalità commerciali. Il registro conserva l’URL e la motivazione per ogni editore. Verificare nuovamente le condizioni prima di cambiare l’uso, specialmente per le fonti con clausole NC. I crediti si riferiscono agli originali, le descrizioni ammesse possono essere abbreviate. Nessun corpo integrale, recupero da pagine riservate o traduzione automatica.

- [ANSA](https://www.ansa.it/sito/static/ansa_rss.html) limita l’uso dei feed e vieta la ripubblicazione dei titoli su siti web. Tutti i 21 canali sono leggibili ma esclusi. [Rai News](https://www.rainews.it/rss) rimane fuori in assenza di un permesso accertato. Per [Euronews](https://www.euronews.com/widgets) sono stati considerati anche i [termini d’uso](https://www.euronews.com/terms-and-conditions). Il Post, Il Sole 24 Ore, Internazionale e Dire sono documentati nel registro.
- Dalla lista di partenza sono attivi [Istat](https://www.istat.it/altri-servizi/feed-rss/) con [credito CC BY](https://www.istat.it/note-legali/), [Openpolis](https://www.openpolis.it/), [Valigia Blu](https://www.valigiablu.it/), [Quotidiano Piemontese](https://www.quotidianopiemontese.it/) e [Agência Brasil](https://agenciabrasil.ebc.com.br/sobre). Per il quotidiano piemontese il testo del footer e la licenza collegata differiscono sulle modifiche. È stato mantenuto solo il titolo originale con credito, in uso non commerciale.
- Altri canali italiani comprendono [Provincia autonoma di Trento](https://www.provincia.tn.it/Informative/Note-legali-e-crediti), [MET Firenze](https://met.cittametropolitana.fi.it/copyright.aspx) e [Pressenza Italia](https://www.pressenza.com/it/informazioni/). Per l’Alto Adige, il campione ANSA Trentino contiene 7 riferimenti su 30 a Bolzano, Merano, Südtirol o Alto Adige nei titoli e nelle descrizioni. I controlli locali su Alto Adige (7/100), Il Dolomiti (3/50) e L’Adige (1/98) non bastano a chiarire il riuso. Il canale istituzionale trentino copre la propria provincia. Non è assicurata la cronaca di Bolzano.
- Sono attivi anche [Global Voices](https://globalvoices.org/about/), sei edizioni di [The Conversation](https://theconversation.com/uk/republishing-guidelines), tre di [Mongabay](https://news.mongabay.com/copyright/creative-commons/), due lingue del [Parlamento europeo](https://www.europarl.europa.eu/legal-notice/en) e [Brasil de Fato](https://www.brasildefato.com.br/). Edizioni locali, testi di analisi e comunicati non moltiplicano le conferme indipendenti.

## Cataloghi esaminati

Sono stati letti i dati e la cronologia dei repository. I link in tabella fissano le revisioni. Le quote riguardano la verifica tecnica dei [37 URL campionati](catalogs.csv), con esiti per singola voce nel [rapporto](feed-audit.csv). Nessuno script dei cataloghi è stato eseguito. Una licenza del catalogo riguarda l’elenco, le condizioni degli articoli restano quelle degli editori.

| Archivio e licenza rilevata | Ultimo intervento sui dati osservato | Origine, formato e copertura | Campione valido |
|---|---|---|---|
| [italia/awesome-rss-feeds](https://github.com/italia/awesome-rss-feeds/tree/2236067e2fb7687983256da2b8dd2c880e737b9d) · licenza non rilevata | 16 luglio 2018 | README di indirizzi della PA italiana, tre salute e uno finanze | 0/4, intero elenco. Tre risposte di formato rifiutato e un canale vecchio |
| [plenaryapp/awesome-rss-feeds](https://github.com/plenaryapp/awesome-rss-feeds/tree/9ab2482cae9031a5a39635c887fcfc8ece7e130a) · CC0-1.0 | Categorie e rimozione di URL inattivi il 2 giugno 2026, integrazione il 18 giugno. Correzione XML India del 30 settembre integrata il 5 ottobre | Plenary e segnalazioni della comunità. OPML per 25 paesi e liste tematiche | 9/13, intero file Italia |
| [yavuz/news-feed-list-of-countries](https://github.com/yavuz/news-feed-list-of-countries/tree/3d67e9ec7f43096a39c2768c21d41aca60dcce87) · licenza non rilevata | 13 dicembre 2026, Dalimss in India | Database JSON comunitario e lista automatica dei canali attivi, 140 chiavi paese | 8/10 |
| [vandenbroucke/rss-news-list](https://github.com/vandenbroucke/rss-news-list/tree/a48cd31a8f2ae1efbfa0c2586608f935cd8872bd) · licenza non rilevata | 1 dicembre 2026, ampliamento dei dati | Raccolta compilata in JSON, OPML, XML, CSV e YAML. Dichiara 1.679 URL, 1.165 fonti e 188 paesi | 9/10 |

Per gli ultimi due campioni è stata scelta la prima voce di Italia, Francia, Spagna, Germania, Stati Uniti, Argentina, Brasile, India, Australia e Canada rispettivamente in `active-feeds-auto-generated.json` e `data/news_list.json`. Plenary ha fornito un candidato per la copertura estera dell’Italia, The Guardian, rimasto sospeso. I cataloghi più ampi aiutano a trovare canali aggiuntivi ma non indicano in modo sufficiente i diritti sui singoli contenuti. Per le aggiunte attive sono stati preferiti canali degli editori con condizioni rintracciabili.

## Aggiungere una fonte

1. Inserire una riga in [geo/sources.csv](../geo/sources.csv) con un ID unico stabile e `policy=hold`. Scegliere una chiave di gruppo comune per edizioni e canali della stessa organizzazione. Specificare la sede editoriale ISO, la lingua, l’eventuale regione, il tipo e la provenienza. In `host` inserire il dominio esatto degli articoli. Indicare il periodo minimo fra download in ore, almeno sei, e l’età massima dell’ultimo articolo in giorni.
2. Dalla radice eseguire `python3 -B scripts/geo_feeds.py`. Leggere il rapporto, controllare che le notizie corrispondano alla testata, aprire un campione di link e verificare attribuzioni e condizioni. Inserire URL e decisione in `terms` e `review`. Attivare solo le modalità documentate. Per una favicon utilizzabile salvare un PNG locale in `assets/sources/geo-ID.png`. Altrimenti compare il monogramma.
3. Provare `python3 -B scripts/build_geo.py --out /tmp/geo-preview` in una directory nuova. Controllare `checks`, date, testo, attribuzioni e abbinamenti. Eseguire i test del [README](../README.md) e rigenerare con `python3 -B scripts/build_geo.py`. Versionare il registro insieme ai due JSON. L’audit generale e le tabelle di questa pagina sono fotografie della verifica iniziale.
4. La build ordinaria controlla solo le fonti ammesse con richieste condizionali, un download simultaneo per host e un solo nuovo tentativo dopo gli errori transitori previsti. Conserva fino a 75 articoli per canale nell’arco di 30 giorni e mantiene l’ultimo campione valido in caso di guasto. Se tutte le fonti falliscono interrompe la pubblicazione. Il file completo viene sostituito atomicamente prima dell’indice leggero.

## Interpretare i conteggi

Alle 18:12 UTC del 18 dicembre 2026, 601 articoli in inglese (276), italiano (101), portoghese (85), spagnolo (80) e francese (59) formano 589 eventi. La lingua di un canale può differire da quella del singolo titolo. Per i canali misti si usano anche il percorso dell’articolo o indicatori linguistici nel titolo. Il raggruppamento valuta il primo articolo nella finestra di 36 ore, confrontando luoghi, entità, numeri e parole condivise. Per lingue differenti richiede lo stesso identificativo documentale o una corrispondenza specifica esaminata. La provenienza dell’estratto è in `summary_source` e i segnali dell’abbinamento sono in `reasons`. I casi dubbi restano separati.

Dei 12 eventi con due articoli, 9 sono documenti del Parlamento europeo in due lingue, uno è una probabile traduzione dello stesso autore, uno è trattato da due edizioni dello stesso gruppo e uno da due gruppi distinti. L’indipendenza è una stima per gruppo e agenzia rilevata. Le riprese non dichiarate possono sfuggire. Ci sono due eventi in “Visti da fuori”.

Le tabelle derivano da [geo/index.json](../geo/index.json). Ogni evento conta al massimo una volta per valore e può riguardare più territori. Luoghi e categorie derivano da regole linguistiche sul contenuto e dal mandato delle istituzioni territoriali. La lingua o il dominio da soli non assegnano un paese. Per 310 eventi il paese del fatto resta indeterminato. Uno zero regionale indica l’assenza di aggiornamenti localizzati nel campione.

### Paesi

| Paese (ISO) | Eventi che lo riguardano | Eventi coperti da fonti del paese |
|---|---:|---:|
| AF | 1 | 0 |
| AR | 5 | 0 |
| AU | 12 | 50 |
| BD | 1 | 0 |
| BE | 1 | 0 |
| BF | 1 | 0 |
| BJ | 2 | 0 |
| BO | 2 | 0 |
| BR | 47 | 84 |
| CA | 2 | 0 |
| CD | 5 | 0 |
| CL | 3 | 0 |
| CN | 5 | 0 |
| CO | 3 | 0 |
| CU | 1 | 0 |
| DE | 1 | 0 |
| EC | 3 | 0 |
| ES | 7 | 50 |
| ET | 2 | 0 |
| FR | 7 | 68 |
| GB | 6 | 50 |
| GM | 2 | 0 |
| HU | 1 | 0 |
| ID | 2 | 0 |
| IE | 1 | 0 |
| IL | 6 | 0 |
| IN | 10 | 20 |
| IR | 2 | 0 |
| IT | 73 | 92 |
| KE | 4 | 0 |
| KR | 1 | 0 |
| LK | 2 | 0 |
| LR | 1 | 0 |
| MG | 1 | 0 |
| MX | 4 | 0 |
| NG | 10 | 0 |
| NL | 0 | 15 |
| NP | 1 | 0 |
| PE | 9 | 30 |
| PK | 1 | 0 |
| PL | 1 | 0 |
| PS | 7 | 0 |
| PY | 2 | 0 |
| RO | 1 | 0 |
| RU | 5 | 0 |
| RW | 1 | 0 |
| SD | 2 | 0 |
| SE | 1 | 0 |
| SY | 1 | 0 |
| SZ | 1 | 0 |
| TH | 1 | 0 |
| TN | 1 | 0 |
| TR | 1 | 0 |
| TW | 2 | 0 |
| TZ | 1 | 0 |
| UA | 5 | 0 |
| US | 21 | 82 |
| VE | 2 | 0 |
| ZA | 6 | 49 |

### Regioni italiane

| Regione | Eventi localizzati |
|---|---:|
| Abruzzo | 0 |
| Basilicata | 0 |
| Calabria | 1 |
| Campania | 1 |
| Emilia-Romagna | 0 |
| Friuli Venezia Giulia | 0 |
| Lazio | 1 |
| Liguria | 0 |
| Lombardia | 2 |
| Marche | 0 |
| Molise | 0 |
| Piemonte | 18 |
| Puglia | 0 |
| Sardegna | 0 |
| Sicilia | 2 |
| Toscana | 11 |
| Trentino-Alto Adige | 20 |
| Umbria | 0 |
| Valle d’Aosta | 0 |
| Veneto | 1 |
