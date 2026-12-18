# 0dayNews

[0dayNews](https://sverz1.github.io/zerodaynews/) è il lettore principale. [GeoNews](./geo/) è la rassegna internazionale e regionale nello stesso progetto statico. Per cambiare edizione si usa la freccia accanto al nome. I due URL di GitHub Pages restano sotto `/zerodaynews/`. La pubblicazione avviene separatamente su `main`.

## Avvio locale

```bash
python3 scripts/serve.py 4173 0.0.0.0
```

- [0dayNews](http://localhost:4173/) e [0dayNews in inglese](http://localhost:4173/?lang=en)
- [GeoNews Mondo](http://localhost:4173/geo/?edition=world&lang=it) e [GeoNews Italia](http://localhost:4173/geo/?edition=it&lang=it)
- [Dalle regioni](http://localhost:4173/geo/?edition=it&section=regions&lang=it) e [Visti da fuori](http://localhost:4173/geo/?edition=it&section=abroad&lang=it)

Bastano un browser e un server HTTP statico. Non servono account, geolocalizzazione, chiavi o dipendenze JavaScript in produzione. 0dayNews può leggere lo snapshot anche da file. Per GeoNews, URL e aggiornamenti usa HTTP.

## Lettura e dati locali

- `/` porta alla ricerca. La freccia sotto l’ora o un clic sullo spazio libero apre il dettaglio. Invio e Spazio agiscono sul pulsante, Esc richiude. Il titolo e il nome della testata aprono l’originale.
- La data apre il calendario. Sulla scala a destra, usa le frecce e Invio oppure scegli una tacca. Una CVE porta alla notizia. Su GeoNews la categoria seleziona giorno e argomento. Sul telefono il calendario è anche accanto alla ricerca.
- Le selezioni nello stesso gruppo sono alternative. Tra gruppi valgono tutte le condizioni. In GeoNews lingua, paese editoriale, testata e tipo devono corrispondere alla stessa copertura. Gli eventi contano una volta per valore. Le date sono mostrate nel fuso Europe/Rome.
- Apri Impostazioni per salvare un filtro e richiamarlo dall’icona con i cursori. Sono disponibili preferiti, stato di lettura, evidenziazione delle novità, tema, lingua e apertura in nuova scheda. I dati restano nel browser.
- `obs.lang` e `obs.tema` sono condivisi. 0dayNews continua a leggere `obs.pref`, `obs.lette`, `obs.filtri`, `obs.miei` e le altre chiavi storiche. `obs.reader-v2` evita di migrare due volte le query. GeoNews usa `geo.*`. `lang` controlla l’interfaccia, `edition` e `section` la rassegna. I parametri dei filtri e `item` sono riproducibili con URL e cronologia. Un link a un evento richiede che sia ancora nello snapshot.
- La pagina controlla gli aggiornamenti ogni minuto quando è visibile. Accetta le nuove storie con il pulsante sopra il feed. L’ora in alto indica la generazione dei dati e apre lo stato dei controlli, anche per singola fonte su GeoNews. Dopo otto ore compare la dicitura Archivio.

## 0dayNews

Tutti gli elementi validi dei feed vengono conservati: nessun tetto globale o per fonte e nessun taglio degli annunci. Advisory, CISA, CERT-AGID, CISA News, KEV e titoli con CVE/patch non vengono trattati come rumore; gli elementi a basso segnale restano comunque disponibili con «Scartate».

`data.js` espone `window.OBS_DATA`. Conserva gli ID, le notizie, le vicende e le note disponibili. La build usa feed RSS/Atom, CISA KEV e CVE Services. Le traduzioni curate hanno precedenza. Dove mancano rimane il testo originale. In evidenza mette in apertura un aggiornamento urgente documentato, le Breaking e le notizie recenti da non perdere. Più recenti ordina per data.

La scheda NVD è collegata al codice quando disponibile. Gravità, prodotto e punteggio sono in dettaglio. `null` è assenza del punteggio. Il valore zero viene mostrato. `items[].fixes[]` mantiene `label`, `kind` e `url`. Le nuove build possono aggiungere `cve` e `product` alle voci con più CVE. Un riferimento generico non viene promosso ad avviso urgente.

[Le decisioni editoriali](js/editorial.js) associano ID, prodotto, CVE, data, scadenza, motivazione bilingue e URL ufficiali esatti. Il link prioritario è una patch o un hotfix, poi l’avviso. In assenza di destinazione verificata rimane il testo motivato. Alla scadenza o con `superseded` la barra sparisce. Per aggiornare queste decisioni confrontare manualmente il prodotto e la destinazione nelle indicazioni ufficiali. Le due decisioni iniziali usano [Cisco PSIRT](https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-asaftd-vpn-rce-r4rHZ4QV), [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) e le [indicazioni di Vercel](https://vercel.com/blog/postmortem-on-next-js-middleware-bypass).

Exploit usa solo segnalazioni pubbliche esplicite recensite in `js/editorial.js`. Per aggiungerne una, documentare ID, fonte e identificativo pertinenti. Sfruttamento osservato e disponibilità di una dimostrazione sono informazioni separate. I vecchi URL `?poc=1` restano un filtro distinto. La build storica conserva i metadati `poc` e l’archivio fino a 64 giorni. Il lettore non recupera né esegue dimostrazioni. Il prompt di correzione è copiato solo su richiesta.

Macchina Zero apre [il modulo di invio](https://macchinazero.com/submit?sub=cybersecurity) configurato in `links.comment` e copia titolo originale e URL solo su attivazione. Se gli appunti non funzionano, il testo si può copiare dal dialogo. Nessun invio automatico. GeoNews condivide solo l’URL dell’evento.

## GeoNews

Consulta [metodo, verifiche e copertura](docs/FONTI.md), [registro completo](geo/sources.csv), [controlli RSS e cataloghi](docs/feed-audit.csv) e [campione delle destinazioni](docs/articles-audit.csv). I dati del fatto e quelli della pubblicazione sono separati. Le località derivate dal testo possono essere incomplete. Le sezioni italiane hanno 20 regioni selezionabili anche quando il conteggio è zero. Le fonti conservano lingua, titolo, attribuzione e collegamento. I contenuti in lingua originale non vengono tradotti automaticamente.

## Build e verifiche

Python 3.11 o successivo, sola libreria standard per i generatori.

```bash
python3 -B scripts/build_geo.py
python3 -B scripts/build_geo.py --out /tmp/geo-preview
python3 -B scripts/geo_feeds.py
python3 -B scripts/build_data.py --check-links
python3 -B scripts/build_data.py --skip-poc --out /tmp/news-test.js
python3 -B scripts/build_data.py
python3 -B -m unittest discover -s scripts -p 'test_*.py'
node scripts/test_editorial.cjs
```

Il generatore GeoNews rispetta la frequenza del registro. Un’uscita separata inizialmente vuota permette di ripetere la verifica senza toccare lo snapshot. `geo_feeds.py` ripete l’audit tecnico completo, incluse le fonti escluse, e aggiorna solo il rapporto. `--check-links` applica la politica storica di raggiungibilità di 0dayNews. Include risposte 401, 403, 405 e 429. Queste risposte non certificano la disponibilità del contenuto.

Con il server attivo, Chrome e Playwright installati, il test seguente usa i dati della consegna. Per riprodurre le verifiche di articoli specifici mantenere gli snapshot di questa revisione. `BASE_URL` e `CHROME` permettono di cambiare l’origine e il browser.

```bash
NODE_PATH=/percorso/node_modules \
RECORD=1 CAPTURES=/tmp/zd-checks node scripts/test_reader.cjs
```

[Anteprime e video della verifica](docs/preview/README.md). Il test blocca le navigazioni esterne e simula gli appunti e un aggiornamento in memoria. Non invia nulla.

Il [workflow unico](.github/workflows/update-data.yml) gira ogni sei ore al minuto 17 UTC o manualmente. Verifica i test offline, aggiorna le edizioni separatamente e raccoglie in un solo commit i file delle build riuscite. Un errore viene segnalato anche se l’altra edizione è stata aggiornata. Lo script storico `autopilot.py` pubblica direttamente e non va eseguito insieme al workflow. GitHub Pages usa la radice del repository e `.nojekyll`.

## Crediti

La firma “cloned from enkk with” rimanda a [Osservatorio AI di Enkk](https://enkk.me/aio/). Progetto indipendente, non affiliato a Enkk. Icona di Macchina Zero da [antirez/macchinazero](https://github.com/antirez/macchinazero), licenza MIT. Inter e IBM Plex Mono sono locali, con [licenza OFL](assets/fonts/OFL.txt). I titoli, le favicon e i marchi restano dei rispettivi titolari. Le proposte storiche nella cartella `design/` conservano i riferimenti ai file originali.

## English

0dayNews is the primary edition. GeoNews covers international events and Italy. Use the arrow beside the wordmark to switch, and the language button for English or Italian. Press `/` to search. Select the date to open the calendar, or use arrows and Enter on the timeline. Saved items and filters stay on this device. Source headlines keep their original language unless a curated translation is available. See [the source register](geo/sources.csv) for attribution and limits on reuse. Both editions are independent of Enkk.
