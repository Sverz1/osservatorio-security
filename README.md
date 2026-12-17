# Osservatorio Security

Osservatorio indipendente sulla sicurezza informatica, ispirato allo stile e alla struttura di
[Osservatorio AI](https://enkk.me/aio/): feed di notizie, ricerca, filtri, preferiti, timeline,
Breaking, vicende correlate, note editoriali, tema scuro e tema chiaro panna. Tutto statico, senza
dipendenze e senza backend: i dati arrivano da `data.js`, lo stato utente resta sotto `localStorage`.

> Progetto indipendente, non affiliato a Enkk, a Osservatorio AI o alle fonti citate. I contenuti
> delle notizie e i marchi appartengono ai rispettivi autori; i link portano sempre alla fonte.

## Avvio

```bash
# dalla cartella del progetto
python3 scripts/serve.py                 # http://localhost:4173
python3 scripts/serve.py 8080            # porta personalizzata
# oppure
python3 -m http.server 4173
```

È anche possibile aprire direttamente `index.html` nel browser (`file://`): l'app non usa `fetch`
a runtime, solo `<script src="data.js">`.

## Cosa c'è

- **Ricerca** istantanea su titolo, sintesi, fonte, categoria, CVE e note (`/` per mettere a fuoco).
- **Filtri** per categoria, genere, fonte (con conteggi aggiornati e ordinamento per numero/A-Z),
  periodo, «Mostra scartate», «Da non perdere» e viste Selezione / Preferiti / I miei filtri.
- **Breaking**: i casi più urgenti del giorno, sempre in cima, fuori dai filtri.
- **La vicenda**: gruppi di notizie correlate (NemesIIS/IIS2Bleed, Fortinet, Cisco, VMware vCenter,
  SAP NetWeaver, Akira, Predator, PHP, Oracle, ecc.) con riquadro completo.
- **Fonte e riferimenti**: ogni scheda dichiara la fonte principale (`Fonte: ...`) e gli altri link utili (NVD, CISA KEV, ecc.).
- **PoC pubblica**: per le notizie con CVE il badge `PoC ×N` porta al repository pubblico trovato su PoC-in-GitHub; `PoC –` indica che non ne è stata trovata una. C'è anche il filtro «Solo con PoC» (18 notizie nello snapshot).
- **Note dell'osservatore** espandibili e **preferiti** con cuore (persistiti nel browser).
- **Timeline** laterale dei giorni: passaggio del mouse per data e conteggio, clic per saltare al
  giorno; si adatta ai filtri attivi.
- **Novità dalla tua ultima visita** (opzionale), **segna tutte come viste**, **copia link**
  implicito via URL dei filtri (condivisibile).
- **Tema chiaro/scuro**, nuova scheda esterna on/off, filtri ricordati, filtri salvati «I miei filtri».
- **Mobile**: pannello filtri a scomparsa, layout a colonna, legge i preferiti con cuore sempre visibile.
- **PWA minima**: manifest, icona SVG e PNG (32/180/192/512), `theme-color`.
- **Accessibilità**: dialoghi nativi, `aria-label`/`aria-pressed`, focus visibile, rispetto di
  `prefers-reduced-motion`, etichette collegate ai controlli.

## Struttura

```
index.html            shell, sprite SVG, dialoghi (Come funziona, Changelog, Impostazioni, vicenda, nota)
styles.css            tema scuro/chiaro panna e layout responsive
app.js                filtro, ricerca, timeline, preferiti, URL, localStorage, dialoghi
data.js               snapshot generato: 209 notizie, 34 fonti, 16 storie, 30 scartate, 22 hot
manifest.webmanifest  PWA
assets/               icona SVG e PNG
scripts/build_data.py raccoglitore feed RSS/Atom + CISA KEV -> data.js
scripts/serve.py      server statico locale
```

## Dati e aggiornamento

`data.js` è uno snapshot reale generato il 17 dicembre 2026 da feed pubblici (The Hacker News,
The Register, Dark Reading, BleepingComputer, SecurityWeek, Help Net Security, CyberScoop, The Record,
KrebsOnSecurity, Cybersecurity360, CERT-AGID, CISA ICS e CISA News, Security Affairs, Hackread, Wired
Security, Infosecurity Magazine, The Cyber Express, ESET WeLiveSecurity, Securelist, Malwarebytes Labs,
Cisco Talos, Agenda Digitale Sicurezza, Microsoft Security, Rapid7, PortSwigger Research, Google Project
Zero, Trail of Bits, Unit 42, SentinelLabs, The DFIR Report, SANS ISC, GitHub Security, Cloudflare Blog,
Hacker News) più il catalogo **CISA KEV** e, per le CVE, l'API pubblica **PoC-in-GitHub**
(`poc-in-github.motikan2010.net`) per segnalare le PoC disponibili.

Per rigenerarlo:

```bash
python3 scripts/build_data.py            # scarica feed + PoC e riscrive data.js
python3 scripts/build_data.py --out /tmp/data.js
python3 scripts/build_data.py --skip-poc # solo feed, senza interrogare PoC-in-GitHub
```

Lo script usa solo la libreria standard di Python 3, scarica i feed in parallelo, deduplica, classifica
per categoria/genere, raggruppa le storie, applica la selezione editoriale (hot, scartate, note,
sintesi italiane curate), integra le ultime CVE KEV e interroga PoC-in-GitHub per le CVE presenti. I feed sono 36 configurati (34 presenti nello snapshot; Google Online Security non aveva articoli recenti nel periodo). Le sintesi in italiano sono curate per i casi
principali; per le altre la scheda riporta l'estratto originale della fonte.

## Note su stile e diritti

L'impianto visivo (palette scuro/panna, barra di ricerca sticky, filtri a sinistra, timeline,
righe con barretta arancione/grigia, riquadro Breaking, dialoghi) è un omaggio allo stile di
Osservatorio AI, ma il codice, i testi, i dati e le icone di questo progetto sono originali.
Nessun contenuto o asset di enkk.me è stato copiato.
