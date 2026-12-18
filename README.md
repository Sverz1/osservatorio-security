# ZeroDayNews

**Live:** https://sverz1.github.io/zerodaynews/ (deploy automatico con GitHub Pages
branch `main`, root `/`, `.nojekyll`). / automatic GitHub Pages deployment (branch `main`, root `/`, `.nojekyll`).

> **Clonato da Osservatorio AI di Enkk** ([enkk.me/aio](https://enkk.me/aio/)) perché era semplice da
> ricostruire e molto utile per la comunità security. Progetto indipendente, non affiliato a Enkk:
> codice, contenuti, dati e icone sono originali e nessun asset di enkk.me è stato copiato.
>
> **Cloned from Enkk's Osservatorio AI** ([enkk.me/aio](https://enkk.me/aio/)) because it was simple to
> rebuild and very useful for the security community. Independent project, not affiliated with Enkk:
> code, content, data and icons are original and no asset from enkk.me was copied.

ZeroDayNews è un osservatorio indipendente sulla sicurezza informatica, bilingue **Italiano / English**, con feed di
notizie, ricerca, filtri, preferiti, timeline, Breaking, vicende correlate, note editoriali, fonte
esplicita, PoC pubbliche, CISA KEV, tema antracite e tema chiaro rosa cipria. Tutto statico, senza dipendenze e
senza backend: i dati arrivano da `data.js`, lo stato utente resta in `localStorage`.

ZeroDayNews is an independent, bilingual **Italian / English** cybersecurity observatory: news feeds, search,
filters, favourites, timeline, Breaking, related stories, editor notes, explicit source, public PoCs,
CISA KEV, charcoal and powder pink themes. Fully static, dependency-free and backend-free: data lives
in `data.js`, user state stays in `localStorage`.

## Avvio / Run

```bash
python3 scripts/serve.py                 # http://localhost:4173
python3 scripts/serve.py 8080            # custom port
# oppure / or
python3 -m http.server 4173
```

Puoi anche aprire direttamente `index.html` (`file://`): in quel caso il polling live è disattivato.
Su HTTP/GitHub Pages l'app controlla `data.js` ogni 60 secondi. / You can also open `index.html` directly
(`file://`): live polling is disabled there. On HTTP/GitHub Pages the app checks `data.js` every 60 seconds.

## Cosa c'è / Features

- **Bilingue IT/EN**: pulsante `EN`/`IT` nella barra di ricerca e selettore nelle impostazioni; interfaccia,
  filtri, dialoghi, sintesi curate, note e documentazione sono tradotti. Persistito in `localStorage`.
  **Bilingual IT/EN**: `EN`/`IT` button in the search bar and selector in settings; UI, filters, dialogs,
  curated summaries, notes and docs are translated. Persisted in `localStorage`.
- **Ricerca** istantanea su titolo, sintesi, fonte, categoria, CVE e note (`/` per il focus). /
  **Search** across title, summary, source, category, CVE and notes (`/` to focus).
- **Filtri** per categoria, genere, fonte (conteggi live, ordine per numero/A-Z), periodo, «Mostra
  scartate», «Solo con PoC», «Da non perdere» e viste Selezione / Preferiti / I miei filtri. /
  **Filters** by category, genre, source (live counts, count/A-Z order), period, “Show discarded”,
  “PoC only”, “Must-read” and Selection / Favourites / My filters views.
- **Breaking** sempre visibili in modalità «In evidenza», tranne nei preferiti. «Più recenti» ordina tutte le notizie filtrate per data. / **Breaking** stays pinned in Featured except in Favourites. Latest sorts filtered articles by date.
- **La vicenda / The story**: gruppi di notizie correlate (NemesIIS/IIS2Bleed, Fortinet, Cisco, VMware
  vCenter, SAP NetWeaver, Akira, Predator, PHP, Oracle, ecc.) con riquadro completo.
- **Fonte e riferimenti**. Il titolo apre la fonte. Il codice CVE rimanda alla scheda NVD quando disponibile.
  La riga tecnica raccoglie PoC, patch, hotfix e advisory. Il conteggio PoC indica quanti repository hanno superato la verifica HTTP.
  «Senza PoC» è testo semplice. / **References**. The headline opens the source. CVE identifiers link to NVD when available.
  The technical row shows available updates and the number of public repositories that passed the HTTP check.
- **Loghi delle fonti**. Il sito carica le icone da `assets/sources/` e usa un monogramma per le fonti senza icona.
  / **Source logos**. Local favicons with a monogram fallback.
- **Simboli vendor/prodotto**: accanto al titolo compaiono logo o iniziali colorate di Microsoft, Cisco,
  Fortinet, Oracle, VMware, SAP, PHP, Google, Apple, Booking.com e altri (icone Simple Icons CC0 + fallback). /
  **Vendor/product symbols**: logos or coloured initials next to the title for major vendors and products
  (Simple Icons CC0 paths + monogram fallback).
- **Live / real time**: GitHub Actions rigenera `data.js` ogni sei ore (workflow `update-data.yml`) e la
  pagina controlla `data.js` ogni 60 secondi, aggiungendo le nuove notizie senza ricaricare. / GitHub Actions
  rebuilds `data.js` every six hours and the page polls `data.js` every 60 seconds, adding new items
  without a page reload.
- **Prompt fix per vulnerabilità**: ogni notizia con CVE offre un pulsante «Prompt fix» / «Fix prompt» che copia un prompt pronto per LLM e agenti di coding (CVE, severità, CVSS, vendor, fonte, PoC, riferimenti, obiettivi di patch/test/rollback). / **Vulnerability fix prompt**: CVE items have a “Fix prompt” button copying a ready LLM/coding-agent prompt.
- **Commenta su Macchina Zero**: tasto pixel-art «Commenta su MZ» / «Discuss on MZ» (icona pixel da
  antirez/macchinazero, licenza MIT) che apre `https://macchinazero.com/submit?sub=cybersecurity` nel canale
  `/cybersecurity` e copia titolo e URL della notizia negli appunti. /
  **Discuss on Macchina Zero**: pixel-art “Discuss on MZ” button (pixel icon from antirez/macchinazero, MIT)
  that opens `https://macchinazero.com/submit?sub=cybersecurity` in the
  `/cybersecurity` channel and copies the news title and URL to the clipboard.
- **Note dell'osservatore** espandibili, **preferiti** con cuore, **timeline** laterale cliccabile,
  **notizie dall'ultima visita**, **segna tutte come viste**, filtri condivisibili via URL.
- **Tema chiaro/scuro**, nuova scheda esterna on/off, filtri ricordati, «I miei filtri», PWA minima, icona
  SVG/PNG, accessibilità (dialoghi nativi, `aria-*`, focus visibile, `prefers-reduced-motion`).
- **Mobile**: pannello filtri a scomparsa, layout a colonna, cuore sempre visibile.

## Struttura / Structure

```
index.html            shell, SVG sprite, dialogs (How it works, Settings, story, note)
styles.css            M1 Quotidiano, charcoal and powder pink themes, responsive layout
app.js                filtering, search, timeline, favourites, i18n IT/EN, URL, localStorage, dialogs
data.js               generated snapshot of articles, stories and checked links
manifest.webmanifest  PWA
assets/fonts/         Inter + IBM Plex Mono, SIL Open Font License
assets/               SVG and PNG icons + assets/sources/ (source favicons, trademarks of their owners)
scripts/build_data.py RSS/Atom feeds + CISA KEV + PoC-in-GitHub + vendor detection -> data.js
scripts/serve.py      local static server
.github/workflows/update-data.yml   cron ogni sei ore: rigenera e committa data.js
```


## Live e verifica / Live and verification

`data.js` viene generato da `scripts/build_data.py` leggendo feed RSS/Atom pubblici, CISA KEV, CVE
Services (CVSS, prodotti e riferimenti CNA) e PoC-in-GitHub. Il campo `title` conserva il titolo della fonte. Le versioni brevi in italiano (`title_it`), le
sintesi italiane, le note editoriali, le classificazioni, le severity e le PoC sono curate o calcolate.
Gli unici elementi costruiti sono le voci CISA KEV (titolo "CISA KEV: ..." dai dati ufficiali).

Il workflow `.github/workflows/update-data.yml` gira ogni sei ore (al minuto 17 UTC), rigenera
`data.js` e lo committa solo se il contenuto cambia; GitHub Pages rifà il deploy e la pagina controlla
`data.js` ogni 60 secondi, aggiornando le notizie senza reload. GitHub Pages è statico: non può avere
WebSocket o push dal server, quindi il tempo massimo è circa un ciclo cron più il deploy.

Verifica locale:

```bash
python3 scripts/check_live.py
# oppure: gh workflow run update-data.yml && gh run list --workflow=update-data.yml --limit 3
```

Se il cron di GitHub Actions non parte o è in ritardo:
1. controlla `gh run list --workflow=update-data.yml --event schedule`;
2. esegui `gh workflow run update-data.yml` per forzare un aggiornamento;
3. per una cadenza garantita, usa un cron esterno (cron-job.org, UptimeRobot, Cloudflare Worker Cron)
   che chiami `POST https://api.github.com/repos/Sverz1/zerodaynews/actions/workflows/update-data.yml/dispatches`
   con un fine-grained PAT con permesso `Actions: write`;
4. per vero real-time (<1 min) serve un backend serverless (Cloudflare Worker, Vercel/Netlify Function)
   che scarichi i feed e serva un JSON/API, con il frontend in polling o SSE.

## Dati e aggiornamento / Data & refresh

`data.js` è uno snapshot reale generato da feed pubblici: The Hacker News, The
Register, Dark Reading, BleepingComputer, SecurityWeek, Help Net Security, CyberScoop, The Record,
KrebsOnSecurity, Cybersecurity360, CERT-AGID, CISA ICS, CISA News, Security Affairs, Hackread, Wired
Security, Infosecurity Magazine, The Cyber Express, ESET WeLiveSecurity, Securelist, Malwarebytes Labs,
Cisco Talos, Agenda Digitale Sicurezza, Microsoft Security, Rapid7, PortSwigger Research, Google Project
Zero, Trail of Bits, Unit 42, SentinelLabs, The DFIR Report, SANS ISC, GitHub Security, Cloudflare Blog,
Hacker News, più **CISA KEV** e **PoC-in-GitHub** per le PoC.

Rigenerazione / Refresh:

```bash
python3 scripts/build_data.py             # feeds + PoC -> data.js
python3 scripts/build_data.py --out /tmp/data.js
python3 scripts/build_data.py --skip-poc  # feeds only, no PoC-in-GitHub lookup
python3 scripts/build_data.py --check-links  # ricontrolla data.js senza modificarlo
python3 -B scripts/test_build_data.py        # test offline
```

Lo script usa solo la libreria standard di Python 3. Scarica i feed in parallelo, elimina i duplicati,
classifica le notizie, raggruppa le vicende e integra CVE, suggerimenti di aggiornamento e riferimenti.
Il numero di fonti pubblicate dipende dagli articoli selezionati e dall’esito dei controlli HTTP.

The build uses only the Python standard library. It downloads feeds in parallel, removes duplicates,
groups related articles and adds CVE records, update links and references. The number of sources
varies with the selected articles and HTTP checks.

### Link e aggiornamenti / Links and updates

La build conserva le notizie con PoC uscite dai feed per la durata dell’archivio (64 giorni).
Ricontrolla gli URL a ogni esecuzione. Accetta HTTP 2xx, 3xx, 401, 403, 405 e 429.
Un controllo HTTP non certifica il contenuto o la sicurezza della destinazione.
`--check-links` termina con codice 1 se un link pubblicato fallisce il controllo.

- `items[].url` è la fonte e `refs[]` contiene gli altri riferimenti.
- `items[].fixes[]` contiene `{label, url, kind}`, al massimo una voce per tipo tra `patch`, `hotfix` e `advisory`.
- `items[].poc` conserva `available`, con URL e conteggio solo quando disponibili.
- `cves[code]` riporta gravità, punteggio, prodotto quando noto e URL NVD quando verificato.
- `links` contiene i collegamenti a Enkk e Macchina Zero.

The build checks article and reference URLs before publication. Run `--check-links` to validate the
published snapshot without writing files. HTTP reachability does not establish that a link is safe.

## Note su stile e diritti / Style & rights

L'impianto visivo è un **clone/ricostruzione** di Osservatorio AI di Enkk perché era semplice da
ricostruire e molto utile per la comunità security. Il progetto è indipendente e non affiliato a Enkk;
nessun contenuto o asset di enkk.me è stato copiato. I contenuti delle notizie e i marchi appartengono
ai rispettivi autori; i link portano sempre alla fonte.

The visual layout is a **clone/rebuild** of Enkk's Osservatorio AI because it was simple to rebuild and
very useful for the security community. This project is independent and not affiliated with Enkk; no
content or asset from enkk.me was copied. News content and trademarks belong to their respective owners;
links always point to the source.


## Proposte UX/UI (ASTRA + FigCraft)

Tre direzioni di redesign create da ASTRA con la skill Breccia e FigCraft, in `design/zerodaynews-proposals/`:

- `ZeroDayNews-A-Cipria-Glass.figcraft`: Cipria Glass, griglia bento e vetro Apple, tema scuro petrolio.
- `ZeroDayNews-B-Newsroom-Split.figcraft`: Newsroom Split, rail filtri e notiziario editoriale, tema scuro grafite blu.
- `ZeroDayNews-C-Focus-Deck.figcraft`: Focus Deck, schede compatte, pillole filtro e Breaking sfogliabile, tema scuro prugna.

Ogni file ha i frame Chiaro e Scuro 1440x1000, variabili colore, prototipo e anteprime PNG. Dettagli in `design/zerodaynews-proposals/README.md`.

## Aggiornamento continuo (autopilot)

Oltre al workflow GitHub Actions, il progetto include `scripts/autopilot.py`: un processo che ogni 10 minuti rigenera `data.js`, aggiorna il timestamp locale e lo pubblica su `main` (GitHub Pages si riavvia da solo). In questo modo le notizie continuano a essere scoperte anche se il cron di GitHub Actions non parte.

Avvio in background:

```bash
nohup python3 scripts/autopilot.py >> autopilot.log 2>&1 &
```

Il timestamp mostrato nel sito viene convertito nell'ora locale del browser; il workflow e l'autopilot aggiornano `generatedAt` a ogni controllo riuscito.
