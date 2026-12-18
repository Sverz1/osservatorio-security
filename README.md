# Osservatorio Security / Security Observatory

**Live:** https://sverz1.github.io/osservatorio-security/ (deploy automatico con GitHub Pages
branch `main`, root `/`, `.nojekyll`). / automatic GitHub Pages deployment (branch `main`, root `/`, `.nojekyll`).

> **Clonato da Osservatorio AI di Enkk** ([enkk.me/aio](https://enkk.me/aio/)) perché era semplice da
> ricostruire e molto utile per la comunità security. Progetto indipendente, non affiliato a Enkk:
> codice, contenuti, dati e icone sono originali e nessun asset di enkk.me è stato copiato.
>
> **Cloned from Enkk's Osservatorio AI** ([enkk.me/aio](https://enkk.me/aio/)) because it was simple to
> rebuild and very useful for the security community. Independent project, not affiliated with Enkk:
> code, content, data and icons are original and no asset from enkk.me was copied.

Osservatorio indipendente sulla sicurezza informatica, bilingue **Italiano / English**, con feed di
notizie, ricerca, filtri, preferiti, timeline, Breaking, vicende correlate, note editoriali, fonte
esplicita, PoC pubbliche, CISA KEV, tema scuro e tema chiaro panna. Tutto statico, senza dipendenze e
senza backend: i dati arrivano da `data.js`, lo stato utente resta in `localStorage`.

An independent, bilingual **Italian / English** cybersecurity observatory: news feeds, search,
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
- **Simboli vendor/prodotto**: accanto al titolo compaiono logo o iniziali colorate di Microsoft, Cisco,
  Fortinet, Oracle, VMware, SAP, PHP, Google, Apple, Booking.com e altri (icone Simple Icons CC0 + fallback). /
  **Vendor/product symbols**: logos or coloured initials next to the title for major vendors and products
  (Simple Icons CC0 paths + monogram fallback).
- **Live / real time**: GitHub Actions rigenera `data.js` ogni 15 minuti (workflow `update-data.yml`) e la
  pagina controlla `data.js` ogni 60 secondi, aggiungendo le nuove notizie senza ricaricare. / GitHub Actions
  rebuilds `data.js` every 15 minutes and the page polls `data.js` every 60 seconds, adding new items
  without a page reload.
- **Commenta su Macchina Zero**: tasto pixel-art «Commenta su MZ» / «Discuss on MZ» (icona pixel da
  antirez/macchinazero, licenza MIT) che apre `https://macchinazero.com/submit?sub=cybersecurity` passando anche
  `title` e `url` della notizia e li copia negli appunti. Il canale `/cybersecurity` è prefillato nativamente;
  il prefill di titolo/URL lato forum è proposto in [antirez/macchinazero#27](https://github.com/antirez/macchinazero/pull/27),
  nel frattempo titolo e link restano negli appunti. /
  **Discuss on Macchina Zero**: pixel-art “Discuss on MZ” button (pixel icon from antirez/macchinazero, MIT)
  that opens `https://macchinazero.com/submit?sub=cybersecurity` passing `title` and `url` too and copies them to
  the clipboard. The `/cybersecurity` channel is prefilled natively; server-side title/URL prefill is proposed in
  [antirez/macchinazero#27](https://github.com/antirez/macchinazero/pull/27); until then title and link stay
  in the clipboard.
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
assets/               SVG and PNG icons
scripts/build_data.py RSS/Atom feeds + CISA KEV + PoC-in-GitHub + vendor detection -> data.js
scripts/serve.py      local static server
.github/workflows/update-data.yml   cron ogni 15 minuti: rigenera e committa data.js
```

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
