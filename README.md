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
esplicita, PoC pubbliche, CISA KEV, tema scuro e tema chiaro panna. Tutto statico, senza dipendenze e
senza backend: i dati arrivano da `data.js`, lo stato utente resta in `localStorage`.

ZeroDayNews is an independent, bilingual **Italian / English** cybersecurity observatory: news feeds, search,
filters, favourites, timeline, Breaking, related stories, editor notes, explicit source, public PoCs,
CISA KEV, dark theme and cream light theme. Fully static, dependency-free and backend-free: data lives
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
  filtri, dialoghi, sintesi curate, note, changelog e documentazione sono tradotti. Persistito in `localStorage`.
  **Bilingual IT/EN**: `EN`/`IT` button in the search bar and selector in settings; UI, filters, dialogs,
  curated summaries, notes, changelog and docs are translated. Persisted in `localStorage`.
- **Ricerca** istantanea su titolo, sintesi, fonte, categoria, CVE e note (`/` per il focus). /
  **Search** across title, summary, source, category, CVE and notes (`/` to focus).
- **Filtri** per categoria, genere, fonte (conteggi live, ordine per numero/A-Z), periodo, «Mostra
  scartate», «Solo con PoC», «Da non perdere» e viste Selezione / Preferiti / I miei filtri. /
  **Filters** by category, genre, source (live counts, count/A-Z order), period, “Show discarded”,
  “PoC only”, “Must-read” and Selection / Favourites / My filters views.
- **Breaking** in cima, fuori dai filtri, con il tempo trascorso. / **Breaking** pinned at the top,
  outside filters, with elapsed time.
- **La vicenda / The story**: gruppi di notizie correlate (NemesIIS/IIS2Bleed, Fortinet, Cisco, VMware
  vCenter, SAP NetWeaver, Akira, Predator, PHP, Oracle, ecc.) con riquadro completo.
- **Fonte e riferimenti**: ogni scheda dichiara `Fonte:`/`Source:` e gli altri link (NVD, CISA KEV, ecc.).
- **PoC pubblica**: per le notizie con CVE il badge `PoC ×N` porta al repository trovato su
  PoC-in-GitHub; `senza PoC` indica che non ne è stata trovata una. Filtro «Solo con PoC» (18 nello snapshot). /
  **Public PoC**: for CVE items the `PoC ×N` badge links to a repository found on PoC-in-GitHub; `no PoC`
  means none was found. “PoC only” filter (18 in the snapshot).
- **Loghi delle fonti**: favicon ufficiali dei siti delle fonti (dove disponibili) accanto al titolo, tutte le 34 fonti coperte, senza fallback monogramma. / **Source logos**: official site favicons for all 34 sources, no monogram fallback needed.
- **Simboli vendor/prodotto**: accanto al titolo compaiono logo o iniziali colorate di Microsoft, Cisco,
  Fortinet, Oracle, VMware, SAP, PHP, Google, Apple, Booking.com e altri (icone Simple Icons CC0 + fallback). /
  **Vendor/product symbols**: logos or coloured initials next to the title for major vendors and products
  (Simple Icons CC0 paths + monogram fallback).
- **Live / real time**: GitHub Actions rigenera `data.js` ogni 15 minuti (workflow `update-data.yml`) e la
  pagina controlla `data.js` ogni 60 secondi, aggiungendo le nuove notizie senza ricaricare. / GitHub Actions
  rebuilds `data.js` every 15 minutes and the page polls `data.js` every 60 seconds, adding new items
  without a page reload.
- **Prompt fix per vulnerabilità**: ogni notizia con CVE offre un pulsante «Prompt fix» / «Fix prompt» che copia un prompt pronto per LLM e agenti di coding (CVE, severità, CVSS, vendor, fonte, PoC, riferimenti, obiettivi di patch/test/rollback). / **Vulnerability fix prompt**: CVE items have a “Fix prompt” button copying a ready LLM/coding-agent prompt.
- **Commenta su Macchina Zero**: tasto pixel-art «Commenta su MZ» / «Discuss on MZ» (icona pixel da
  antirez/macchinazero, licenza MIT) che apre `https://macchinazero.com/submit?sub=cybersecurity` nel canale
  `/cybersecurity` e copia titolo e URL della notizia negli appunti. /
  **Discuss on Macchina Zero**: pixel-art “Discuss on MZ” button (pixel icon from antirez/macchinazero, MIT)
  that opens `https://macchinazero.com/submit?sub=cybersecurity` in the
  `/cybersecurity` channel and copies the news title and URL to the clipboard.
- **Note dell'osservatore** espandibili, **preferiti** con cuore, **timeline** laterale cliccabile,
  **novità dall'ultima visita**, **segna tutte come viste**, filtri condivisibili via URL.
- **Tema chiaro/scuro**, nuova scheda esterna on/off, filtri ricordati, «I miei filtri», PWA minima, icona
  SVG/PNG, accessibilità (dialoghi nativi, `aria-*`, focus visibile, `prefers-reduced-motion`).
- **Mobile**: pannello filtri a scomparsa, layout a colonna, cuore sempre visibile.

## Struttura / Structure

```
index.html            shell, SVG sprite, dialogs (How it works / Changelog, Settings, story, note)
styles.css            dark/cream theme + responsive layout
app.js                filtering, search, timeline, favourites, i18n IT/EN, URL, localStorage, dialogs
data.js               generated snapshot: 209 news, 34 sources, 16 stories, 30 discarded, 22 hot, 18 PoC
manifest.webmanifest  PWA
assets/               SVG and PNG icons + assets/sources/ (source favicons, trademarks of their owners)
scripts/build_data.py RSS/Atom feeds + CISA KEV + PoC-in-GitHub + vendor detection -> data.js
scripts/serve.py      local static server
.github/workflows/update-data.yml   cron ogni 15 minuti: rigenera e committa data.js
```


## Live e verifica / Live and verification

`data.js` viene generato da `scripts/build_data.py` leggendo feed RSS/Atom pubblici, CISA KEV, CVE
Services (severity) e PoC-in-GitHub. I titoli, gli URL e le date sono quelli originali delle fonti; le
sintesi italiane, le note editoriali, le classificazioni, le severity e le PoC sono curate o calcolate.
Gli unici elementi costruiti sono le voci CISA KEV (titolo "CISA KEV: ..." dai dati ufficiali).

Il workflow `.github/workflows/update-data.yml` gira ogni 15 minuti (minuti 7, 22, 37, 52), rigenera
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

`data.js` è uno snapshot reale generato il 17 dicembre 2026 da feed pubblici: The Hacker News, The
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
```

Lo script usa solo la libreria standard di Python 3: scarica i feed in parallelo, deduplica, classifica
per categoria/genere, raggruppa le storie, applica la selezione editoriale (hot, scartate, note, sintesi
IT/EN curate), integra le CVE KEV e interroga PoC-in-GitHub. 36 feed configurati (34 presenti nello
snapshot; Google Online Security non aveva articoli recenti nel periodo). / The script uses only the
Python 3 standard library: parallel feed download, dedupe, category/genre classification, story grouping,
editorial selection (hot, discarded, notes, curated IT/EN summaries), KEV CVEs and PoC-in-GitHub lookup.
36 feeds configured (34 present in the snapshot; Google Online Security had no recent posts in range).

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
