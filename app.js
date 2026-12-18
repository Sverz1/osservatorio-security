/* Osservatorio Security - logica client, senza dipendenze.
   I dati arrivano da data.js (window.OBS_DATA); tutto lo stato utente resta in localStorage. */
(() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  let DATA = window.OBS_DATA;
  if (!DATA) { console.error('Osservatorio Security: data.js mancante'); return; }

  document.documentElement.classList.remove('nojs');

  /* ---------- storage sicuro ---------- */
  const LS = {
    tema: 'obs.tema', schede: 'obs.schede', ricorda: 'obs.ricorda', novita: 'obs.novita',
    filtri: 'obs.filtri', miei: 'obs.miei', pref: 'obs.pref', lette: 'obs.lette',
    visto: 'obs.visto', letto: 'obs.letto', visite: 'obs.visite', ultima: 'obs.ultimaVisita', lang: 'obs.lang'
  };
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, String(v)); } catch {} },
    del(k) { try { localStorage.removeItem(k); } catch {} },
    json(k, def) { try { const v = localStorage.getItem(k); return v == null ? def : JSON.parse(v); } catch { return def; } }
  };
  const getBool = (k, def) => { const v = store.get(k); return v == null ? def : v !== '0'; };

  /* ---------- indici ---------- */
  let byId, CATS, GENRES, SOURCES, STORIES, ALL;
  function rebuildIndices(data) {
    byId = new Map(data.items.map(i => [i.id, i]));
    CATS = new Map(data.categories.map(c => [c.id, c]));
    GENRES = new Map(data.genres.map(g => [g.id, g]));
    SOURCES = new Map(data.sources.map(s => [s.id, s]));
    STORIES = new Map(data.stories.map(s => [s.id, s]));
    ALL = {
      cat: data.categories.map(c => c.id),
      tipo: data.genres.map(g => g.id),
      fonte: data.sources.map(s => s.id)
    };
  }
  rebuildIndices(DATA);
  const SOURCE_ICONS = new Set(["agendadigitale", "bleeping_gnews", "certagid", "cisa", "cisanews", "cloudflareblog", "cyberscoop", "darkreading", "githubsecurity", "hackernews", "hackread", "helpnet", "infosecuritymag", "kev", "krebsonsecurity", "malwarebytes", "microsoft_security", "portswiggerresearch", "projectzero", "rapid7", "record", "sansisc", "securelist", "securityaffairs", "securityweek_gnews", "sentinellabs", "talos", "thecyberexpress", "theregister", "thn", "trailofbits", "unit42", "welivesecurity", "wired"]);
  const VENDOR_ICONS = new Set(["cisco", "fortinet", "vmware", "sap", "php", "drupal", "nodejs", "redis", "google", "apple", "1password", "booking", "citrix", "f5", "wordpress", "linux", "gitlab", "github", "cloudflare", "trendmicro", "vercel", "mozilla", "apache", "onlyoffice", "juniper", "paloalto"]);
  const PAGE = 24;

  /* ---------- stato ---------- */
  let PREFS = new Set(store.json(LS.pref, []));
  let LETTE = new Set(store.json(LS.lette, []));
  let MIEI = store.get(LS.miei);           // stringa query salvata, oppure null
  let newThreshold = 0;                    // epoch (secondi) della visita precedente
  let moreLock = false;
  let activeFlashId = null;
  let activeFlashTimer = null;

  /* ---------- lingua e dizionario ---------- */
  let lang = (() => {
    const q = new URLSearchParams(location.search).get('lang');
    const v = (q === 'en' || q === 'it') ? q : store.get(LS.lang);
    return v === 'en' ? 'en' : 'it';
  })();
  const CAT_EN = {
    vulnerabilita: 'Vulnerabilities', malware: 'Malware & Ransomware', breach: 'Data breach',
    ricerca: 'Research', difesa: 'Defense', cloud: 'Cloud & Infra', identita: 'Identity & Access',
    policy: 'Policy & Privacy', ot: 'OT & ICS', altro: 'Other'
  };
  const GENRE_EN = {
    media: 'Media', advisory: 'Advisory', ricerca: 'Research', threatintel: 'Threat Intel',
    strumenti: 'Tools', analisi: 'Analysis'
  };
  const I18N = {
    it: {
      'meta.title': 'Osservatorio Security',
      'meta.desc': 'Osservatorio indipendente sulla sicurezza informatica: vulnerabilità, malware, breach, advisory e ricerca, selezionati dalle fonti pubbliche.',
      'common.close': 'Chiudi', 'common.source': 'Fonte:', 'common.more': 'continua ›',
      'mz.label': 'Commenta su MZ', 'mz.title': 'Apri Macchina Zero nel canale /cybersecurity per questa notizia (copia anche titolo e link)',
      'mz.copied': 'Titolo e link copiati negli appunti.',
      'fix.label': 'Prompt fix', 'fix.title': 'Copia un prompt pronto per correggere la vulnerabilità con un LLM o un agente di coding',
      'fix.copied': 'Prompt fix copiato negli appunti.',
      'vendor.title': 'Vendor/prodotto: {name}',
      'live.label': 'Live', 'live.title': 'Aggiornamento automatico attivo (controlla ogni 60 secondi)',
      'live.checked': 'Ultimo controllo: {time}', 'live.stale': 'Dati non aggiornati da oltre 90 minuti',
      'live.updatedOne': 'Aggiornato: 1 nuova notizia', 'live.updatedMany': 'Aggiornato: {n} nuove notizie',
      'poc.noneLabel': 'senza PoC',
      'sev.critical': 'Critica', 'sev.high': 'Alta', 'sev.medium': 'Media', 'sev.low': 'Bassa', 'sev.unknown': 'Non nota',
      'sev.short.critical': 'Crit', 'sev.short.high': 'Alta', 'sev.short.medium': 'Media', 'sev.short.low': 'Bassa', 'sev.short.unknown': 'N/D',
      'tl.noCve': 'Nessuna CVE in questo giorno',
      'common.newsOne': '1 notizia', 'common.newsMany': '{n} notizie',
      'count.searchOne': '1 notizia per “{q}”', 'count.searchMany': '{n} notizie per “{q}”',
      'legend.news': 'notizie, di cui', 'legend.selected': 'selezionate e', 'legend.mustread': 'da non perdere',
      'legend.solohot': 'Mostra solo queste', 'legend.solohotOff': 'Mostra tutte le notizie',
      'filter.title': 'Filtri', 'filter.scartate': 'Mostra scartate', 'filter.pocOnly': 'Solo con PoC',
      'filter.period': 'Periodo', 'filter.category': 'Categoria', 'filter.genre': 'Genere', 'filter.source': 'Fonte',
      'filter.all': 'tutti', 'filter.none': 'nessuno', 'filter.allF': 'tutte', 'filter.noneF': 'nessuna',
      'filter.always': 'Sempre', 'filter.last7': 'Ultimi 7 giorni', 'filter.apply': 'Applica',
      'filter.sortNum': 'per numero', 'filter.sortAz': 'A-Z', 'filter.changeOrder': 'Cambia ordine',
      'tip.scartate': 'Le notizie scartate dalla selezione editoriale. Nella lista hanno la barretta grigia.',
      'tip.poc': 'Mostra solo le notizie con una PoC pubblica disponibile (ricerca su PoC-in-GitHub) o indicata esplicitamente nella fonte.',
      'tip.category': 'Di cosa parla la notizia: vulnerabilità, malware, breach, ricerca, difesa, cloud, identità, policy, OT/ICS.',
      'tip.genre': "Che tipo di testo è: un articolo di media, un advisory istituzionale, ricerca, threat intelligence, uno strumento open source o un'analisi.",
      'tip.source': 'Da dove arriva la notizia: testate, istituzioni, laboratori di ricerca, threat intelligence e progetti.',
      'view.group': 'Quali notizie', 'view.selection': 'Selezione', 'view.fav': 'I miei preferiti',
      'view.mine': 'I miei filtri', 'view.mineEmpty': 'I miei filtri: si impostano nelle impostazioni',
      'search.placeholder': 'Cerca fra le notizie, CVE, fonti…', 'search.slash': 'Premi / per cercare',
      'search.filters': 'Filtri',
      'hows.how': 'Come funziona', 'hows.settings': 'Impostazioni',
      'settings.title': 'Impostazioni', 'settings.dark': 'Dark Mode',
      'settings.newtab': 'Apri le notizie in una nuova scheda',
      'settings.newtabNote': 'I link che portano fuori dal sito si aprono in una scheda a parte.',
      'settings.remember': 'Riparti dagli ultimi filtri usati',
      'settings.rememberNote': 'Alla prossima visita ritrovi la pagina con i filtri che stavi usando. Togliendo la spunta si riparte sempre dai filtri iniziali.',
      'settings.myfilters': 'I miei filtri',
      'settings.myfiltersNote': 'Scegli i filtri nella colonna a sinistra e salvali qui: in alto, accanto a Selezione e ai preferiti, compare un bottone che li rimette con un clic.',
      'settings.saveFilters': 'Salva i filtri attuali', 'settings.deleteFilters': 'Cancellali',
      'settings.news': 'Segnala le novità dalla mia ultima visita',
      'settings.newsNote': "Evidenzia le notizie arrivate dopo la tua ultima visita. Togliendo la spunta si cancella l'ora salvata.",
      'settings.lang': 'Lingua / Language', 'settings.markSeen': 'Segna tutte come viste',
      'settings.reset': 'Azzera preferiti, letti e filtri salvati',
      'settings.local': 'Le impostazioni restano solo nel tuo browser.',
      'settings.savedMark': ' salvati ✓',
      'about.tabInfo': 'Come funziona', 'about.tabLog': 'Changelog',
      'about.visits': "Hai consultato l'osservatorio<br>{n}",
      'about.timesOne': '1 volta', 'about.timesMany': '{n} volte',
      'about.infoHtml': `<p>Ogni giorno la sicurezza informatica produce bollettini, advisory, CVE, analisi di minacce e notizie che si rincorrono. Questo è un <i>osservatorio indipendente</i> che raccoglie il segnale dalle fonti pubbliche e lo ordina in un'unica timeline.</p>
<p><b>Clonato da Osservatorio AI di Enkk</b> (<a href="https://enkk.me/aio/" target="_blank" rel="noopener">enkk.me/aio</a>) perché era semplice da ricostruire e molto utile per la comunità security. Progetto indipendente, non affiliato a Enkk: codice, contenuti e dati sono originali.</p>
<p>Le notizie arrivano in automatico da testate, istituzioni (CISA, CERT-AGID), laboratori di ricerca e threat intelligence. Una selezione editoriale tiene quelle utili, scarta quelle a basso segnale («Mostra scartate») e marca con una barretta arancione le poche <b class="piccante">Da non perdere</b>; le <b>Breaking</b> in cima sono i casi più urgenti del momento.</p>
<p>Ogni scheda indica la <b>fonte</b>, i riferimenti e il <b>logo di vendor o prodotto</b>; per le notizie con CVE controlliamo se esiste una <b>PoC pubblica</b> (via PoC-in-GitHub): il badge <b>PoC</b> porta al repository, «senza PoC» indica che non ne è stata trovata una. Le notizie correlate sono raggruppate in «La vicenda», le <b>note dell'osservatore</b> aggiungono contesto e il tasto pixel-art <b>Commenta su MZ</b> apre Macchina Zero nel canale <b>/cybersecurity</b> copiando titolo e link.</p>
<p>Usa la ricerca (<kbd>/</kbd>), i filtri per categoria, genere, fonte e periodo, la timeline a destra (i trattini si colorano per severità CVE; passando sopra la barra questa si estende in verticale per tutta la pagina e mostra le CVE distribuite e cliccabili) per muoverti fra i giorni, il cuore per i preferiti e le impostazioni per tema e lingua. Il sito è <b>live</b>: GitHub Actions aggiorna i feed ogni 15 minuti e la pagina controlla <code>data.js</code> ogni 60 secondi, aggiungendo le nuove notizie senza ricaricare.</p>
<p>Titoli, URL e date arrivano dai feed pubblici originali; sintesi, note editoriali, classificazioni, severity e PoC sono curate o calcolate. Preferiti, letti, filtri e impostazioni restano solo nel tuo browser: nessun dato lascia la pagina. Le fonti sono linkate articolo per articolo; i contenuti appartengono ai rispettivi autori.</p>`,
      'about.changelogHtml': `<div class="cl"><h3><time datetime="2026-12-17">17 dicembre 2026</time></h3><ul>
<li><span class="pill nuovo">Nuovo</span><span><b>Prompt fix per vulnerabilità</b>: sulle notizie con CVE compare «Prompt fix» / «Fix prompt», che copia un prompt pronto per LLM e agenti di coding con CVE, severità, CVSS, fonte, PoC e passi di remediation e verifica.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Timeline reale per giorni e severità CVE</b>: una tacca per ogni giorno di calendario fino a oggi, con numero del giorno e data completa; passando sulla barra si apre una lente verticale che allunga le linee verso l'alto e le ingrandisce, la tacca attiva resta sotto il cursore e si allunga quanto la CVE più lunga; le CVE compaiono in una colonna separata dalle tacche, con data, conteggio notizie e link cliccabili senza nascondere il testo; i giorni vuoti mostrano solo la data e non hanno link CVE; legenda accanto alla timeline.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Loghi delle fonti</b> accanto al titolo, presi dalle favicon ufficiali dei siti (dove disponibili) con fallback al monogramma.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Simboli di vendor e prodotto</b> accanto al titolo (Microsoft, Cisco, Fortinet, Oracle, VMware, SAP, PHP, Google, Apple, ecc.) con icone Simple Icons e iniziali colorate per i marchi senza logo.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Sito live</b>: GitHub Actions aggiorna i feed ogni 15 minuti e la pagina controlla gli aggiornamenti ogni 60 secondi, aggiungendo le nuove notizie senza ricaricare.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Versione inglese completa</b>: interfaccia, filtri, dialoghi, sintesi curate e documentazione sono ora bilingui (IT/EN). Cambia lingua dal pulsante in alto o dalle impostazioni.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Clonato da Osservatorio AI di Enkk</b> (enkk.me/aio) perché era semplice da ricostruire e molto utile per la comunità security. Progetto indipendente, non affiliato a Enkk.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Commenta su Macchina Zero</b>: tasto pixel-art «Commenta su MZ» che apre il submit di macchinazero.com nel canale <b>/cybersecurity</b> e copia titolo e URL della notizia negli appunti.</span></li>
<li><span class="pill nuovo">Nuovo</span><span><b>Fonti ampliate</b>: 14 nuovi feed di sicurezza, internazionali e italiani (Security Affairs, Hackread, Wired Security, Infosecurity Magazine, The Cyber Express, ESET WeLiveSecurity, Securelist, Malwarebytes Labs, Agenda Digitale Sicurezza, Cisco Talos, Google Online Security, Microsoft Security, CISA News, Rapid7). L'osservatorio raccoglie ora {items} notizie da {sources} fonti.</span></li>
<li><span class="pill nuovo">Nuovo</span><span>Ogni scheda dichiara la <b>Fonte</b>, i riferimenti e se c'è una <b>PoC pubblica</b> (via PoC-in-GitHub): badge arancione «PoC» con link al repository, oppure «senza PoC». Aggiunto l'interruttore «Solo con PoC».</span></li>
<li><span class="pill nuovo">Nuovo</span><span>Nasce Osservatorio Security: notizie, advisory, CVE e ricerche da fonti pubbliche, con selezione editoriale, {hot} «Da non perdere», {stories} vicende, Breaking e catalogo CISA KEV.</span></li>
<li><span class="pill nuovo">Nuovo</span><span>Preferiti, letti, filtri salvati, tema chiaro/scuro, novità dall'ultima visita e «Riparti dagli ultimi filtri» restano nel browser.</span></li>
<li><span class="pill cambiato">Cambiato</span><span>Le notizie scartate non hanno più un voto numerico: sono escluse dalla selezione, con barretta grigia, e si vedono attivando «Mostra scartate».</span></li>
<li><span class="pill cambiato">Cambiato</span><span>La categoria «Sicurezza» è divisa in Vulnerabilità, Malware &amp; Ransomware, Data breach, Identità &amp; Accessi, Cloud &amp; Infra, OT &amp; ICS, Difesa, Ricerca, Policy &amp; Privacy e Altro.</span></li>
</ul></div>
<div class="cl"><h3><time datetime="2026-12-10">10 dicembre 2026</time></h3><ul>
<li><span class="pill nuovo">Nuovo</span><span>Timeline laterale per navigare i giorni con notizie e vedere a colpo d'occhio i casi più caldi.</span></li>
<li><span class="pill nuovo">Nuovo</span><span>Filtri per fonte con conteggi aggiornati e ordinamento per numero o alfabetico.</span></li>
<li><span class="pill corretto">Corretto</span><span>I link esterni si aprono in una nuova scheda (disattivabile) e le icone delle fonti sono coerenti in lista, breaking e vicende.</span></li>
</ul></div>
<div class="cl"><h3><time datetime="2026-12-01">1 dicembre 2026</time></h3><ul>
<li><span class="pill nuovo">Nuovo</span><span>Prima versione dell'osservatorio: feed, ricerca, filtri, preferiti e tema panna.</span></li>
</ul></div>`,
      'story.title': 'La vicenda', 'story.link': '↪ Vai alla vicenda',
      'story.newsOne': '1 notizia', 'story.newsMany': '{n} notizie',
      'story.moreOne': '…altra notizia…', 'story.moreMany': '…altre {n} notizie…',
      'note.title': "Nota dell'osservatore", 'note.observer': 'Osservatore',
      'fav.add': 'Aggiungi ai preferiti', 'fav.remove': 'Togli dai preferiti',
      'new.since': 'Nuove dalla tua ultima visita',
      'empty.filter': 'Nessuna notizia con questi filtri.',
      'empty.other': "Nessun'altra notizia con questi filtri. Le Breaking restano in cima.",
      'more.button': 'Mostra altre {n} notizie ({m} rimaste)',
      'tl.aria': 'Vai a un giorno',
      'poc.sourceTitle': 'PoC indicata nella fonte', 'poc.linkTitle': 'Link a una PoC nella fonte',
      'poc.publicOne': 'PoC pubblica per {cve}{repo}',
      'poc.publicMany': 'PoC pubblica per {cve} ({n} repository){repo}',
      'poc.noneTitle': "Nessuna PoC pubblica trovata su PoC-in-GitHub al momento dell'aggiornamento",
      'update.title': 'Ultimo aggiornamento',
      'toast.filtersSaved': 'Filtri attuali salvati.', 'toast.filtersRemoved': 'Filtri salvati rimossi.',
      'toast.allSeen': 'Tutte le notizie sono segnate come viste.',
      'toast.reset': 'Preferiti, letti e filtri salvati azzerati.',
      'toast.needSave': 'Salva prima i filtri attuali nelle impostazioni.',
      'toast.confirmReset': 'Azzerare preferiti, notizie lette e filtri salvati? Le impostazioni restano.',
      'agg.title': "Nuove funzionalità nell'osservatorio!", 'agg.cta': 'clicca per saperne di più',
      'breaking.lessHour': "da meno di un'ora", 'breaking.hour': 'da {h} ora', 'breaking.hours': 'da {h} ore',
      'breaking.days': 'da {n} giorni',
      'footer.text': 'Osservatorio Security - {items} notizie da {sources} fonti pubbliche · Ultimo aggiornamento {label} · <b>Clonato da Osservatorio AI di Enkk</b> (<a href="https://enkk.me/aio/" target="_blank" rel="noopener">enkk.me/aio</a>) perché era semplice da ricostruire e molto utile per la comunità security. Progetto indipendente, non affiliato a Enkk · <a href="https://macchinazero.com/" target="_blank" rel="noopener">Macchina Zero</a>.',
      'lang.switch': 'Switch to English',
      'cat.vulnerabilita': 'Vulnerabilità', 'cat.malware': 'Malware & Ransomware', 'cat.breach': 'Data breach',
      'cat.ricerca': 'Ricerca', 'cat.difesa': 'Difesa', 'cat.cloud': 'Cloud & Infra',
      'cat.identita': 'Identità & Accessi', 'cat.policy': 'Policy & Privacy', 'cat.ot': 'OT & ICS', 'cat.altro': 'Altro',
      'genre.media': 'Media', 'genre.advisory': 'Advisory', 'genre.ricerca': 'Ricerca',
      'genre.threatintel': 'Threat Intel', 'genre.strumenti': 'Strumenti', 'genre.analisi': 'Analisi',
    },
    en: {
      'meta.title': 'Security Observatory',
      'meta.desc': 'Independent observatory on cybersecurity: vulnerabilities, malware, breaches, advisories and research selected from public sources.',
      'common.close': 'Close', 'common.source': 'Source:', 'common.more': 'more ›',
      'mz.label': 'Discuss on MZ', 'mz.title': 'Open Macchina Zero in /cybersecurity for this news item (also copies title and link)',
      'mz.copied': 'Title and link copied to clipboard.',
      'fix.label': 'Fix prompt', 'fix.title': 'Copy a ready prompt to fix the vulnerability with an LLM or coding agent',
      'fix.copied': 'Fix prompt copied to clipboard.',
      'vendor.title': 'Vendor/product: {name}',
      'live.label': 'Live', 'live.title': 'Auto-update on (checks every 60 seconds)',
      'live.checked': 'Last check: {time}', 'live.stale': 'Data not updated for over 90 minutes',
      'live.updatedOne': 'Updated: 1 new news item', 'live.updatedMany': 'Updated: {n} new news items',
      'poc.noneLabel': 'no PoC',
      'sev.critical': 'Critical', 'sev.high': 'High', 'sev.medium': 'Medium', 'sev.low': 'Low', 'sev.unknown': 'Unknown',
      'sev.short.critical': 'Crit', 'sev.short.high': 'High', 'sev.short.medium': 'Med', 'sev.short.low': 'Low', 'sev.short.unknown': 'N/A',
      'tl.noCve': 'No CVEs on this day',
      'common.newsOne': '1 news item', 'common.newsMany': '{n} news items',
      'count.searchOne': '1 news item for “{q}”', 'count.searchMany': '{n} news items for “{q}”',
      'legend.news': 'news items, of which', 'legend.selected': 'selected and', 'legend.mustread': 'must-read',
      'legend.solohot': 'Show only these', 'legend.solohotOff': 'Show all news',
      'filter.title': 'Filters', 'filter.scartate': 'Show discarded', 'filter.pocOnly': 'PoC only',
      'filter.period': 'Period', 'filter.category': 'Category', 'filter.genre': 'Genre', 'filter.source': 'Source',
      'filter.all': 'all', 'filter.none': 'none', 'filter.allF': 'all', 'filter.noneF': 'none',
      'filter.always': 'All time', 'filter.last7': 'Last 7 days', 'filter.apply': 'Apply',
      'filter.sortNum': 'by count', 'filter.sortAz': 'A-Z', 'filter.changeOrder': 'Change order',
      'tip.scartate': 'Items discarded by the editorial selection. They show a grey bar in the list.',
      'tip.poc': 'Show only items with a public PoC available (PoC-in-GitHub lookup) or explicitly mentioned by the source.',
      'tip.category': 'What the item is about: vulnerabilities, malware, breaches, research, defense, cloud, identity, policy, OT/ICS.',
      'tip.genre': 'What kind of text it is: a media article, an institutional advisory, research, threat intelligence, an open-source tool or an analysis.',
      'tip.source': 'Where the item comes from: outlets, institutions, research labs, threat intelligence and projects.',
      'view.group': 'Which news', 'view.selection': 'Selection', 'view.fav': 'My favourites',
      'view.mine': 'My filters', 'view.mineEmpty': 'My filters: set them in settings',
      'search.placeholder': 'Search news, CVEs, sources…', 'search.slash': 'Press / to search',
      'search.filters': 'Filters',
      'hows.how': 'How it works', 'hows.settings': 'Settings',
      'settings.title': 'Settings', 'settings.dark': 'Dark mode',
      'settings.newtab': 'Open news in a new tab',
      'settings.newtabNote': 'Links pointing outside the site open in a separate tab.',
      'settings.remember': 'Resume from the last filters used',
      'settings.rememberNote': 'On your next visit the page restores the filters you were using. Uncheck to always start from the default filters.',
      'settings.myfilters': 'My filters',
      'settings.myfiltersNote': 'Choose filters in the left column and save them here: a button next to Selection and favourites restores them in one click.',
      'settings.saveFilters': 'Save current filters', 'settings.deleteFilters': 'Delete them',
      'settings.news': 'Highlight news since my last visit',
      'settings.newsNote': 'Highlights items arrived after your last visit. Unchecking clears the saved time.',
      'settings.lang': 'Language / Lingua', 'settings.markSeen': 'Mark all as seen',
      'settings.reset': 'Reset favourites, read items and saved filters',
      'settings.local': 'Settings stay only in your browser.',
      'settings.savedMark': ' saved ✓',
      'about.tabInfo': 'How it works', 'about.tabLog': 'Changelog',
      'about.visits': 'You have visited the observatory<br>{n}',
      'about.timesOne': 'once', 'about.timesMany': '{n} times',
      'about.infoHtml': `<p>Every day cybersecurity produces advisories, bulletins, CVEs, threat analyses and fast-moving news. This is an <i>independent observatory</i> that gathers signals from public sources and sorts them into a single timeline.</p>
<p><b>Cloned from Enkk's Osservatorio AI</b> (<a href="https://enkk.me/aio/" target="_blank" rel="noopener">enkk.me/aio</a>) because it was simple to rebuild and very useful for the security community. Independent project, not affiliated with Enkk: code, content and data are original.</p>
<p>News items arrive automatically from media outlets, institutions (CISA, CERT-AGID), research labs and threat intelligence. An editorial selection keeps what is useful, discards low-signal items (“Show discarded”) and marks the few <b class="piccante">Must-read</b> items with an orange bar; <b>Breaking</b> at the top covers the most urgent cases of the moment.</p>
<p>Every card shows the <b>source</b>, references and the <b>vendor or product logo</b>; for items with a CVE we check whether a <b>public PoC</b> exists (via PoC-in-GitHub): the <b>PoC</b> badge links to the repository, “no PoC” means none was found. Related items are grouped in “The story”, <b>observer notes</b> add context and the pixel-art <b>Discuss on MZ</b> button opens Macchina Zero in the <b>/cybersecurity</b> channel and copies the title and link.</p>
<p>Use search (<kbd>/</kbd>), filters by category, genre, source and period, the timeline on the right (ticks are coloured by CVE severity; hovering extends the bar vertically across the whole page with that day's clickable CVEs spread along it) to move across days, the heart for favourites and settings for theme and language. The site is <b>live</b>: GitHub Actions refreshes feeds every 15 minutes and the page checks <code>data.js</code> every 60 seconds, adding new items without a reload.</p>
<p>Titles, URLs and dates come from the original public feeds; summaries, editorial notes, classifications, severities and PoCs are curated or computed. Favourites, read items, filters and settings stay only in your browser: no data leaves the page. Sources are linked article by article; content belongs to its respective authors.</p>`,
      'about.changelogHtml': `<div class="cl"><h3><time datetime="2026-12-17">17 December 2026</time></h3><ul>
<li><span class="pill nuovo">New</span><span><b>Vulnerability fix prompt</b>: CVE items now show “Fix prompt”, which copies a ready prompt for LLMs and coding agents with CVE, severity, CVSS, source, PoC and remediation/verification steps.</span></li>
<li><span class="pill nuovo">New</span><span><b>Real day-by-day CVE severity timeline</b>: one tick per calendar day through today, with day number and full date; hovering opens a vertical magnifying lens that stretches lines upward and enlarges them, the active tick stays under the cursor and reaches the longest CVE width; CVEs appear in a separate column away from ticks, with date, news count and clickable links without hiding page text; empty days show only the date and no CVE links; legend next to the timeline.</span></li>
<li><span class="pill nuovo">New</span><span><b>Source logos</b> next to the title, taken from the official site favicons where available, with monogram fallback.</span></li>
<li><span class="pill nuovo">New</span><span><b>Vendor and product symbols</b> next to the title (Microsoft, Cisco, Fortinet, Oracle, VMware, SAP, PHP, Google, Apple, etc.) using Simple Icons and coloured initials for brands without an icon.</span></li>
<li><span class="pill nuovo">New</span><span><b>Live site</b>: GitHub Actions refreshes feeds every 15 minutes and the page checks for updates every 60 seconds, adding new items without a reload.</span></li>
<li><span class="pill nuovo">New</span><span><b>Full English version</b>: interface, filters, dialogs, curated summaries and documentation are now bilingual (IT/EN). Switch language from the top button or settings.</span></li>
<li><span class="pill nuovo">New</span><span><b>Cloned from Enkk's Osservatorio AI</b> (enkk.me/aio) because it was simple to rebuild and very useful for the security community. Independent project, not affiliated with Enkk.</span></li>
<li><span class="pill nuovo">New</span><span><b>Discuss on Macchina Zero</b>: pixel-art “Discuss on MZ” button that opens the macchinazero.com submit page in the <b>/cybersecurity</b> channel and copies the news title and URL to the clipboard.</span></li>
<li><span class="pill nuovo">New</span><span><b>Expanded sources</b>: 14 new security feeds, international and Italian (Security Affairs, Hackread, Wired Security, Infosecurity Magazine, The Cyber Express, ESET WeLiveSecurity, Securelist, Malwarebytes Labs, Agenda Digitale Sicurezza, Cisco Talos, Google Online Security, Microsoft Security, CISA News, Rapid7). The observatory now collects {items} news items from {sources} sources.</span></li>
<li><span class="pill nuovo">New</span><span>Every card states its <b>Source</b>, references and whether a <b>public PoC</b> exists (via PoC-in-GitHub): orange “PoC” badge linking to the repository, or “no PoC”. Added the “PoC only” switch.</span></li>
<li><span class="pill nuovo">New</span><span>Security Observatory is born: news, advisories, CVEs and research from public sources, with editorial selection, {hot} must-read items, {stories} stories, Breaking and the CISA KEV catalog.</span></li>
<li><span class="pill nuovo">New</span><span>Favourites, read items, saved filters, light/dark theme, news since last visit and “Resume from the last filters used” stay in the browser.</span></li>
<li><span class="pill cambiato">Changed</span><span>Discarded items no longer have a numeric score: they are excluded from the selection, marked with a grey bar, and visible with “Show discarded”.</span></li>
<li><span class="pill cambiato">Changed</span><span>The “Security” category is split into Vulnerabilities, Malware &amp; Ransomware, Data breach, Identity &amp; Access, Cloud &amp; Infra, OT &amp; ICS, Defense, Research, Policy &amp; Privacy and Other.</span></li>
</ul></div>
<div class="cl"><h3><time datetime="2026-12-10">10 December 2026</time></h3><ul>
<li><span class="pill nuovo">New</span><span>Side timeline to navigate days with news and spot the hottest cases at a glance.</span></li>
<li><span class="pill nuovo">New</span><span>Source filters with live counts and sorting by count or alphabetically.</span></li>
<li><span class="pill corretto">Fixed</span><span>External links open in a new tab (can be disabled) and source icons are consistent across list, breaking and stories.</span></li>
</ul></div>
<div class="cl"><h3><time datetime="2026-12-01">1 December 2026</time></h3><ul>
<li><span class="pill nuovo">New</span><span>First version of the observatory: feeds, search, filters, favourites and cream theme.</span></li>
</ul></div>`,
      'story.title': 'The story', 'story.link': '↪ Open story',
      'story.newsOne': '1 news item', 'story.newsMany': '{n} news items',
      'story.moreOne': '…1 more item…', 'story.moreMany': '…{n} more items…',
      'note.title': "Observer's note", 'note.observer': 'Observer',
      'fav.add': 'Add to favourites', 'fav.remove': 'Remove from favourites',
      'new.since': 'New since your last visit',
      'empty.filter': 'No news items with these filters.',
      'empty.other': 'No other news items with these filters. Breaking items stay at the top.',
      'more.button': 'Show {n} more news items ({m} left)',
      'tl.aria': 'Jump to a day',
      'poc.sourceTitle': 'PoC mentioned in the source', 'poc.linkTitle': 'Link to a PoC in the source',
      'poc.publicOne': 'Public PoC for {cve}{repo}',
      'poc.publicMany': 'Public PoC for {cve} ({n} repositories){repo}',
      'poc.noneTitle': 'No public PoC found on PoC-in-GitHub at update time',
      'update.title': 'Last update',
      'toast.filtersSaved': 'Current filters saved.', 'toast.filtersRemoved': 'Saved filters removed.',
      'toast.allSeen': 'All news items marked as seen.',
      'toast.reset': 'Favourites, read items and saved filters reset.',
      'toast.needSave': 'Save your current filters in settings first.',
      'toast.confirmReset': 'Reset favourites, read news and saved filters? Settings are kept.',
      'agg.title': 'New features in the observatory!', 'agg.cta': 'click to learn more',
      'breaking.lessHour': 'less than an hour ago', 'breaking.hour': '{h} hour ago', 'breaking.hours': '{h} hours ago',
      'breaking.days': '{n} days ago',
      'footer.text': 'Security Observatory - {items} news items from {sources} public sources · Last update {label} · <b>Cloned from Enkk\'s Osservatorio AI</b> (<a href="https://enkk.me/aio/" target="_blank" rel="noopener">enkk.me/aio</a>) because it was simple to rebuild and very useful for the security community. Independent project, not affiliated with Enkk · <a href="https://macchinazero.com/" target="_blank" rel="noopener">Macchina Zero</a>.',
      'lang.switch': 'Passa all\'italiano',
      'cat.vulnerabilita': 'Vulnerabilities', 'cat.malware': 'Malware & Ransomware', 'cat.breach': 'Data breach',
      'cat.ricerca': 'Research', 'cat.difesa': 'Defense', 'cat.cloud': 'Cloud & Infra',
      'cat.identita': 'Identity & Access', 'cat.policy': 'Policy & Privacy', 'cat.ot': 'OT & ICS', 'cat.altro': 'Other',
      'genre.media': 'Media', 'genre.advisory': 'Advisory', 'genre.ricerca': 'Research',
      'genre.threatintel': 'Threat Intel', 'genre.strumenti': 'Tools', 'genre.analisi': 'Analysis',
    }
  };
  function t(key, vars) {
    let s = (I18N[lang] && I18N[lang][key] != null) ? I18N[lang][key] : (I18N.it[key] != null ? I18N.it[key] : key);
    if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll('{' + k + '}', String(v));
    return s;
  }
  const catLabel = id => lang === 'en' ? (CAT_EN[id] || CATS.get(id)?.label || id) : (CATS.get(id)?.label || id);
  const genreLabel = id => lang === 'en' ? (GENRE_EN[id] || GENRES.get(id)?.label || id) : (GENRES.get(id)?.label || id);
  const storyLabel = st => lang === 'en' ? (st.label_en || st.label) : st.label;
  const localizedWhy = it => lang === 'en' ? (it.why_en || it.why || '') : (it.why || '');
  const localizedNote = it => lang === 'en' ? (it.note_en || it.note || '') : (it.note || '');

  const state = {
    q: '', view: 'selezione', scartate: false, soloHot: false, pocOnly: false, periodo: '',
    cat: new Set(ALL.cat), tipo: new Set(ALL.tipo), fonte: new Set(ALL.fonte),
    sortFonte: 'num', limit: PAGE
  };

  /* ---------- utilità ---------- */
  const MESI = ['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'];
  const MESI_LONG = ['Gennaio', 'Febbraio', 'Marzo', 'Aprile', 'Maggio', 'Giugno', 'Luglio', 'Agosto', 'Settembre', 'Ottobre', 'Novembre', 'Dicembre'];
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const safeUrl = u => /^https?:\/\//i.test(String(u || '')) ? u : '#';
  const norm = s => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const dateObj = d => new Date(d + 'T12:00:00Z');
  const locale = () => lang === 'en' ? 'en-GB' : 'it-IT';
  const cap = s => s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
  const shortDate = d => {
    const dt = dateObj(d);
    if (lang === 'en') return new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' }).format(dt);
    return `${dt.getUTCDate()} ${MESI[dt.getUTCMonth()]}`;
  };
  const longDate = d => new Intl.DateTimeFormat(locale(), { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' }).format(dateObj(d));
  const longDateYear = d => new Intl.DateTimeFormat(locale(), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(dateObj(d));
  const monthLabel = ym => {
    const dt = dateObj(ym + '-01');
    return cap(new Intl.DateTimeFormat(locale(), { month: 'long', year: 'numeric', timeZone: 'UTC' }).format(dt));
  };
  const newTab = () => getBool(LS.schede, true);
  const tabAttrs = () => newTab() ? ' target="_blank" rel="noopener"' : '';
  const remembering = () => getBool(LS.ricorda, true);

  function sinceLabel(epoch) {
    const diff = Math.max(0, Math.floor(Date.now() / 1000 - epoch));
    const m = Math.floor(diff / 60), h = Math.floor(m / 60);
    if (m < 60) return t('breaking.lessHour');
    if (h < 48) return t(h === 1 ? 'breaking.hour' : 'breaking.hours', { h });
    return t('breaking.days', { n: Math.floor(h / 24) });
  }

  let toastTimer = null;
  function toast(msg) {
    const t = $('#toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove('on'), 2300);
  }

  /* ---------- filtri e conteggi ---------- */
  const eff = (set, all, val) => set.size === all.length ? true : set.size === 0 ? false : set.has(val);

  function matchesQuery(it, q) {
    const toks = norm(q).split(/\s+/).filter(Boolean);
    if (!toks.length) return true;
    const src = SOURCES.get(it.source);
    const hay = norm([
      it.title, it.why, it.why_en || '', it.note || '', it.note_en || '', (it.cve || []).join(' '),
      CATS.get(it.cat)?.label, GENRES.get(it.genre)?.label, CAT_EN[it.cat] || '', GENRE_EN[it.genre] || '', src?.name,
      (it.refs || []).map(r => r.label).join(' ')
    ].join(' '));
    return toks.every(t => hay.includes(t));
  }
  function matchesPeriodo(it) {
    if (!state.periodo) return true;
    if (state.periodo === '7g') return it.added >= DATA.newest - 7 * 86400;
    return it.date.startsWith(state.periodo);
  }
  function filterItems(opts = {}) {
    const excl = opts.exclude || null;
    return DATA.items.filter(it => {
      if (state.view === 'preferiti' && !PREFS.has(it.id)) return false;
      if (state.view !== 'preferiti' && !state.scartate && it.scartata) return false;
      if (state.soloHot && !it.hot) return false;
      if (state.pocOnly && !(it.poc && it.poc.available)) return false;
      if (state.q && !matchesQuery(it, state.q)) return false;
      if (state.periodo && !matchesPeriodo(it)) return false;
      if (excl !== 'cat' && !eff(state.cat, ALL.cat, it.cat)) return false;
      if (excl !== 'tipo' && !eff(state.tipo, ALL.tipo, it.genre)) return false;
      if (excl !== 'fonte' && !eff(state.fonte, ALL.fonte, it.source)) return false;
      return true;
    });
  }

  /* ---------- costruzione controlli ---------- */
  const monthsAvailable = [...new Set(DATA.items.map(i => i.date.slice(0, 7)))].sort().reverse();

  function buildFilters() {
    // periodo
    $('#periodo-list').innerHTML =
      `<label><input type="radio" name="periodo" value="" checked> ${esc(t('filter.always'))} <span class="n"></span></label>` +
      `<label><input type="radio" name="periodo" value="7g"> ${esc(t('filter.last7'))} <span class="n"></span></label>` +
      monthsAvailable.map(ym => `<label><input type="radio" name="periodo" value="${ym}"> ${esc(monthLabel(ym))} <span class="n"></span></label>`).join('');

    // categorie
    $('#cat-list').innerHTML = ALL.cat.map(id => {
      const c = CATS.get(id);
      return `<label data-val="${id}"><input type="checkbox" name="cat" value="${id}" checked> <span class="cat"><svg class="ic" aria-hidden="true"><use href="#${c.icon}"/></svg>${esc(catLabel(id))}</span> <span class="n">0</span></label>`;
    }).join('');

    // generi
    $('#tipo-list').innerHTML = ALL.tipo.map(id => {
      const g = GENRES.get(id);
      return `<label data-val="${id}"><input type="checkbox" name="tipo" value="${id}" checked> <span class="cat"><svg class="ic" aria-hidden="true"><use href="#${g.icon}"/></svg>${esc(genreLabel(id))}</span> <span class="n">0</span></label>`;
    }).join('');

    buildSourceList();
  }

  function sourceOrder() {
    const counts = new Map(ALL.fonte.map(id => [id, 0]));
    for (const it of DATA.items) counts.set(it.source, (counts.get(it.source) || 0) + 1);
    const ids = [...ALL.fonte];
    const col = locale();
    if (state.sortFonte === 'az') {
      ids.sort((a, b) => (SOURCES.get(a)?.name || a).localeCompare(SOURCES.get(b)?.name || b, col));
    } else {
      ids.sort((a, b) => (counts.get(b) - counts.get(a)) || (SOURCES.get(a)?.name || a).localeCompare(SOURCES.get(b)?.name || b, col));
    }
    return ids;
  }

  function buildSourceList() {
    $('#fonte-list').innerHTML = sourceOrder().map(id => {
      const s = SOURCES.get(id);
      const checked = state.fonte.has(id) ? ' checked' : '';
      return `<label data-val="${id}" class="${checked ? 'keep' : ''}"><input type="checkbox" name="fonte" value="${id}"${checked}> <span class="tx" title="${esc(s.name)}">${esc(s.name)}</span> <span class="n">0</span></label>`;
    }).join('');
  }

  const groupBoxes = g => $$(`#${g}-list input[type=checkbox]`);
  const groupSet = g => new Set(groupBoxes(g).filter(b => b.checked).map(b => b.value));

  function readControls() {
    state.q = $('#q').value.trim();
    state.scartate = $('#scartate').checked;
    state.pocOnly = $('#solopoc') ? $('#solopoc').checked : false;
    const p = $('#form').querySelector('input[name="periodo"]:checked');
    state.periodo = p ? p.value : '';
    state.cat = groupSet('cat');
    state.tipo = groupSet('tipo');
    state.fonte = groupSet('fonte');
  }

  function syncViewButtons() {
    for (const b of $$('.vista button[data-v]')) {
      const on = b.dataset.v === state.view;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      let label;
      if (b.dataset.v === 'selezione') label = t('view.selection');
      else if (b.dataset.v === 'preferiti') label = t('view.fav');
      else {
        b.classList.toggle('vuoto', MIEI == null);
        label = MIEI == null ? t('view.mineEmpty') : t('view.mine');
      }
      b.title = label; b.setAttribute('aria-label', label);
    }
    $('#favCount').textContent = String(PREFS.size);
  }

  function syncControls() {
    $('#q').value = state.q;
    $('#scartate').checked = state.scartate;
    if ($('#solopoc')) $('#solopoc').checked = state.pocOnly;
    for (const g of ['cat', 'tipo', 'fonte']) {
      for (const b of groupBoxes(g)) {
        const on = state[g].has(b.value);
        b.checked = on;
        if (g === 'fonte') b.closest('label').classList.toggle('keep', on);
      }
    }
    const per = $('#form').querySelector(`input[name="periodo"][value="${CSS.escape(state.periodo || '')}"]`)
      || $('#form').querySelector('input[name="periodo"][value=""]');
    if (per) per.checked = true;
    const sh = $('#solohot');
    sh.classList.toggle('on', state.soloHot);
    sh.title = state.soloHot ? t('legend.solohotOff') : t('legend.solohot');
    syncViewButtons();
    $('#sortFonte').textContent = state.sortFonte === 'az' ? t('filter.sortAz') : t('filter.sortNum');
    $('#sortFonte').title = t('filter.changeOrder');
  }

  function updateFacets() {
    for (const g of ['cat', 'tipo', 'fonte']) {
      const base = filterItems({ exclude: g });
      const counts = {};
      for (const it of base) {
        const v = g === 'cat' ? it.cat : g === 'tipo' ? it.genre : it.source;
        counts[v] = (counts[v] || 0) + 1;
      }
      for (const label of $$(`#${g}-list label`)) {
        const id = label.dataset.val;
        const n = counts[id] || 0;
        label.querySelector('.n').textContent = String(n);
        label.classList.toggle('zero', n === 0);
        if (g === 'fonte') {
          const on = state.fonte.has(id);
          label.classList.toggle('keep', on);
          label.querySelector('input').checked = on;
        } else {
          label.querySelector('input').checked = state[g].has(id);
        }
      }
    }
    // conteggi del periodo (senza applicare il periodo stesso)
    const savedP = state.periodo;
    state.periodo = '';
    const baseP = filterItems();
    state.periodo = savedP;
    for (const input of $$('#periodo-list input[type=radio]')) {
      const val = input.value;
      const n = baseP.filter(it => {
        if (!val) return true;
        if (val === '7g') return it.added >= DATA.newest - 7 * 86400;
        return it.date.startsWith(val);
      }).length;
      const nEl = input.closest('label').querySelector('.n');
      if (nEl) nEl.textContent = String(n);
    }
    syncViewButtons();
  }

  /* ---------- URL e filtri ricordati ---------- */
  function encodeGroup(set, all) {
    if (set.size === all.length) return null;
    if (set.size === 0) return '-';
    return [...set].join(',');
  }
  function parseGroup(raw, g) {
    if (raw == null) { state[g] = new Set(ALL[g]); return; }
    if (raw === '-' || raw === '') { state[g] = new Set(); return; }
    const valid = new Set(ALL[g]);
    const vals = raw.split(',').map(x => x.trim()).filter(x => valid.has(x));
    state[g] = vals.length ? new Set(vals) : new Set(ALL[g]);
  }
  function applyParams(p) {
    state.q = (p.get('q') || '').trim();
    state.view = p.get('pref') === '1' ? 'preferiti' : 'selezione';
    state.scartate = p.get('scartate') === '1';
    state.soloHot = p.get('hot') === '1';
    state.pocOnly = p.get('poc') === '1';
    state.periodo = p.get('periodo') || '';
    parseGroup(p.get('cat'), 'cat');
    parseGroup(p.get('tipo'), 'tipo');
    parseGroup(p.get('fonte'), 'fonte');
  }
  function currentParams(includeQ = true, includeView = true) {
    const p = new URLSearchParams();
    if (includeQ && state.q) p.set('q', state.q);
    if (includeView && state.view === 'preferiti') p.set('pref', '1');
    if (includeView && lang === 'en') p.set('lang', 'en');
    if (state.scartate) p.set('scartate', '1');
    if (state.soloHot) p.set('hot', '1');
    if (state.pocOnly) p.set('poc', '1');
    if (state.periodo) p.set('periodo', state.periodo);
    for (const g of ['cat', 'tipo', 'fonte']) {
      const v = encodeGroup(state[g], ALL[g]);
      if (v !== null) p.set(g, v);
    }
    return p;
  }
  function updateURL() {
    if (location.protocol === 'file:') return;
    try {
      const qs = currentParams().toString();
      history.replaceState(null, '', qs ? '?' + qs : location.pathname);
    } catch {}
  }
  function saveFilters() {
    if (!remembering()) return;
    const qs = currentParams(false, false).toString();
    if (qs) store.set(LS.filtri, qs); else store.del(LS.filtri);
  }

  /* ---------- rendering schede ---------- */
  function srcSpan(sourceId, genreId) {
    const s = SOURCES.get(sourceId);
    const title = `${genreId ? genreLabel(genreId) + ' · ' : ''}${s ? s.name : sourceId}`;
    if (SOURCE_ICONS.has(sourceId)) {
      return `<span class="src" title="${esc(title)}"><img class="src-logo" src="assets/sources/${esc(sourceId)}.png" alt="" width="16" height="16"></span>`;
    }
    return `<span class="src" title="${esc(title)}"><span class="logo-mono">${esc(s ? s.badge : '?')}</span></span>`;
  }
  function vendorSpan(it) {
    const v = it.vendor;
    if (!v) return '';
    const title = t('vendor.title', { name: v.name });
    if (VENDOR_ICONS.has(v.id)) {
      return `<span class="vendor-mark" style="color:${esc(v.color)}" title="${esc(title)}" aria-label="${esc(title)}" role="img"><svg class="vendor-logo" aria-hidden="true"><use href="#v-${esc(v.id)}"/></svg></span>`;
    }
    return `<span class="vendor-mark mono" title="${esc(title)}" aria-label="${esc(title)}" role="img"><span style="background:${esc(v.color)}">${esc(v.mono)}</span></span>`;
  }
  function catSpan(catId, cls = '') {
    const c = CATS.get(catId) || { label: catId, icon: 'i-altro' };
    return `<span class="cat${cls ? ' ' + cls : ''}"><svg class="ic" aria-hidden="true"><use href="#${c.icon}"/></svg>${esc(catLabel(catId))}</span>`;
  }
  function favButton(it, cls = '') {
    const on = PREFS.has(it.id);
    const title = on ? t('fav.remove') : t('fav.add');
    return `<button type="button" class="fav${cls ? ' ' + cls : ''}" data-k="${it.id}" aria-pressed="${on}" title="${esc(title)}" aria-label="${esc(title)}"><svg class="ic" aria-hidden="true"><use href="#i-cuore"/></svg></button>`;
  }
  function noteHtml(it) {
    const note = localizedNote(it);
    if (!note) return '';
    return `<div class="nota" data-k="${it.id}"><span class="nx"><b>${esc(t('note.observer'))}</b>${esc(note)}</span><button type="button" class="vt">${esc(t('common.more'))}</button></div>`;
  }
  function pocHtml(it) {
    const p = it.poc;
    if (!p) return '';
    if (p.available) {
      let title;
      if (p.kind === 'source') title = t('poc.sourceTitle');
      else if (p.kind === 'link') title = t('poc.linkTitle');
      else {
        const repo = p.repo ? ' - ' + p.repo : '';
        const key = p.count > 1 ? 'poc.publicMany' : 'poc.publicOne';
        title = t(key, { cve: p.cve || '', n: p.count || 1, repo });
      }
      const n = p.count > 1 ? ` ×${p.count}` : '';
      const url = p.url || it.url;
      return `<a class="poc on ext" href="${esc(safeUrl(url))}"${tabAttrs()} title="${esc(title)}" aria-label="${esc(title)}"><svg class="ic" aria-hidden="true"><use href="#i-bolt"/></svg>PoC${esc(n)}</a>`;
    }
    return `<span class="poc no" title="${esc(t('poc.noneTitle'))}">${esc(t('poc.noneLabel'))}</span>`;
  }
  function mzUrl(it) {
    return 'https://macchinazero.com/submit?sub=cybersecurity';
  }
  function refsHtml(it, opts = {}) {
    const refs = (it.refs || []).slice(0, 4);
    let out = catSpan(it.cat, 'mcat');
    if (!opts.noStoryLink && it.story && (STORIES.get(it.story)?.items.length || 0) >= 2) {
      out += `<button type="button" class="vic-va" data-story="${it.story}">${esc(t('story.link'))}</button>`;
    }
    const seenURLs = new Set();
    const uniqRefs = refs.filter(r => { const u = safeUrl(r.url); if (seenURLs.has(u)) return false; seenURLs.add(u); return true; });
    const primary = uniqRefs.shift();
    if (primary) {
      out += `<span class="fonte-lbl">${esc(t('common.source'))}</span> <a class="ext" href="${esc(safeUrl(primary.url))}"${tabAttrs()}>${esc(primary.label)}</a>`;
    }
    if (uniqRefs.length) {
      out += ' · ' + uniqRefs.map(r => `<a class="ext" href="${esc(safeUrl(r.url))}"${tabAttrs()}>${esc(r.label)}</a>`).join(' · ');
    }
    out += pocHtml(it);
    if (it.cve && it.cve.length) {
      const fixTitle = t('fix.title');
      out += `<button type="button" class="fix-link" data-fix="${it.id}" title="${esc(fixTitle)}" aria-label="${esc(fixTitle)}"><svg class="ic" aria-hidden="true"><use href="#i-code"/></svg>${esc(t('fix.label'))}</button>`;
    }
    const mzTitle = t('mz.title');
    out += `<a class="mz-link ext" href="${esc(mzUrl(it))}"${tabAttrs()} data-mz="${it.id}" title="${esc(mzTitle)}" aria-label="${esc(mzTitle)}"><img class="mz-pixel" src="assets/macchinazero.svg" alt="" width="16" height="16">${esc(t('mz.label'))}</a>`;
    return `<div class="refs">${out}</div>`;
  }
  function storyPreviewHtml(it) {
    if (!it.story) return '';
    const st = STORIES.get(it.story);
    if (!st || st.items.length < 2) return '';
    const members = st.items.map(id => byId.get(id)).filter(Boolean);
    const rowsAll = members.filter(m => m.id !== it.id);
    const rows = rowsAll.slice(0, 2);
    const more = rowsAll.length - rows.length;
    const totalLabel = t(members.length === 1 ? 'story.newsOne' : 'story.newsMany', { n: members.length });
    return `<div class="prevs">` +
      `<button type="button" class="linkbtn tutte ph" data-story="${st.id}"><svg class="ic" aria-hidden="true"><use href="#i-pin"/></svg>${esc(t('story.title'))} <span style="color:var(--muted);font-weight:400">· ${esc(totalLabel)}</span></button>` +
      rows.map(m => `<div class="prev"><time datetime="${m.date}">${shortDate(m.date)}</time>${srcSpan(m.source, m.genre)}<a class="pt" href="#n-${m.id}" data-k="${m.id}" data-story="${st.id}">${esc(m.title)}</a></div>`).join('') +
      (more > 0 ? `<button type="button" class="linkbtn tutte piu" data-story="${st.id}">${esc(t(more === 1 ? 'story.moreOne' : 'story.moreMany', { n: more }))}</button>` : '') +
      `</div>`;
  }

  function renderItem(it, opts = {}) {
    const cls = ['it'];
    if (it.hot) cls.push('k-hot');
    if (it.scartata) cls.push('k-fuori');
    if (PREFS.has(it.id)) cls.push('fav-on');
    if (opts.newIds && opts.newIds.has(it.id)) cls.push('new');
    const link = safeUrl(it.url);
    const why = localizedWhy(it);
    return `<div class="${cls.join(' ')}" id="n-${it.id}" data-k="${it.id}" data-d="${it.date}" data-a="${it.added}">` +
      `<time datetime="${it.date}" title="${esc(longDateYear(it.date))}">${shortDate(it.date)}${favButton(it)}</time>` +
      `<div class="body">` +
        `<h3><a class="ext" href="${esc(link)}"${tabAttrs()}>${srcSpan(it.source, it.genre)}${vendorSpan(it)}<span class="ttl">${esc(it.title)}</span></a><span class="marks">${catSpan(it.cat)}</span></h3>` +
        `<div class="why">${why ? `<p>${esc(why)}</p>` : ''}${noteHtml(it)}</div>` +
        refsHtml(it) +
        storyPreviewHtml(it) +
      `</div>` +
    `</div>`;
  }

  function renderBreaking() {
    const box = $('#breaking');
    const items = DATA.items.filter(it => it.breaking && !it.scartata).sort((a, b) => b.added - a.added);
    if (!items.length || state.view === 'preferiti') {
      box.hidden = true; box.innerHTML = ''; return;
    }
    box.hidden = false;
    box.innerHTML = `<div class="breaking" data-b="${items[0].added}">` +
      `<div class="bk-head"><span class="bk-tag">Breaking</span><span class="bk-da">(${sinceLabel(items[0].added)})</span></div>` +
      items.map(it => renderItem(it)).join('') +
      `</div>`;
  }

  function measureNotes() {
    for (const el of $$('.nota')) {
      const nx = el.querySelector('.nx');
      if (nx && nx.scrollHeight > nx.clientHeight + 1) el.classList.add('lunga');
    }
  }

  function renderList() {
    let listItems = filterItems();
    // il riquadro Breaking sta fuori dai filtri: togliamo dal resto della lista ciò che è già lì
    const breakingVisible = !$('#breaking').hidden;
    if (breakingVisible) listItems = listItems.filter(it => !it.breaking);
    listItems.sort((a, b) => (b.added - a.added) || (a.id < b.id ? -1 : 1));
    window.__listItems = listItems;

    const visible = listItems.slice(0, state.limit);
    const newSet = new Set();
    if (newThreshold) {
      for (const it of visible) {
        if (it.added > newThreshold && !LETTE.has(it.id)) newSet.add(it.id);
      }
    }
    let html = '';
    let lastDate = '';
    let sepDone = false;
    for (const it of visible) {
      if (it.date !== lastDate) {
        html += `<div class="day" data-date="${it.date}"><span>${esc(longDate(it.date))}</span></div>`;
        lastDate = it.date;
      }
      if (newSet.has(it.id) && !sepDone) {
        html += `<div class="nvsep">${esc(t('new.since'))}</div>`;
        sepDone = true;
      }
      html += renderItem(it, { newIds: newSet });
    }
    const list = $('#list');
    list.innerHTML = html;
    if (activeFlashId) {
      const f = document.getElementById('n-' + activeFlashId);
      if (f) f.classList.add('flash');
    }
    requestAnimationFrame(measureNotes);

    const remaining = listItems.length - visible.length;
    const more = $('#more');
    if (remaining > 0) {
      more.hidden = false;
      more.textContent = t('more.button', { n: Math.min(PAGE, remaining), m: remaining });
    } else {
      more.hidden = true;
    }
    $('#none').hidden = listItems.length > 0;
    $('#none').textContent = (breakingVisible && listItems.length === 0) ? t('empty.other') : t('empty.filter');
    const unit = listItems.length === 1 ? t('common.newsOne') : t('common.newsMany', { n: listItems.length });
    $('#count').textContent = state.q
      ? t(listItems.length === 1 ? 'count.searchOne' : 'count.searchMany', { n: listItems.length, q: state.q })
      : unit;
  }

  /* ---------- timeline ---------- */
  let timelineDays = [];
  let timelineData = new Map();
  let tlBaseHeight = 400;
  const TL_TOP = 96;
  const TL_BOTTOM = 56;
  function tlExpandedHeight() { return Math.max(240, innerHeight - TL_TOP - TL_BOTTOM); }
  const SEV_RANK = { critical: 4, high: 3, medium: 2, low: 1, unknown: 0 };
  const sevRank = s => SEV_RANK[s] ?? 0;
  function renderTimeline(listItems) {
    const tl = $('#tl');
    const tk = tl.querySelector('.tk');
    const counts = new Map();
    const dayCves = new Map();
    for (const it of listItems) {
      counts.set(it.date, (counts.get(it.date) || 0) + 1);
      for (const cve of (it.cve || [])) {
        const info = (DATA.cves && DATA.cves[cve]) || {};
        const sev = info.severity || it.severity || 'unknown';
        if (!dayCves.has(it.date)) dayCves.set(it.date, new Map());
        const prev = dayCves.get(it.date).get(cve);
        if (!prev || (!prev.hot && it.hot) || (prev.hot === it.hot && it.added > prev.added)) {
          dayCves.get(it.date).set(cve, { severity: sev, score: info.score != null ? info.score : null, itemId: it.id, hot: !!it.hot, title: it.title, added: it.added });
        }
      }
    }
    const dates = [...counts.keys()].sort();
    if (!dates.length) { tl.hidden = true; timelineDays = []; timelineData = new Map(); return; }
    const allDays = [];
    const d = dateObj(dates[0]);
    const todayKey = new Date().toISOString().slice(0, 10);
    const lastKey = dates[dates.length - 1] > todayKey ? dates[dates.length - 1] : todayKey;
    const end = dateObj(lastKey);
    while (d <= end) {
      allDays.push(d.toISOString().slice(0, 10));
      d.setUTCDate(d.getUTCDate() + 1);
    }
    timelineDays = allDays;
    const n = allDays.length;
    timelineData = new Map();
    const monthFmt = new Intl.DateTimeFormat(locale(), { month: 'short', timeZone: 'UTC' });
    const fullFmt = new Intl.DateTimeFormat(locale(), { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
    tk.innerHTML = allDays.map((date, i) => {
      const dt = dateObj(date);
      const count = counts.get(date) || 0;
      const cves = dayCves.get(date) || new Map();
      let topSev = '';
      for (const info of cves.values()) {
        if (!topSev || sevRank(info.severity) > sevRank(topSev)) topSev = info.severity;
      }
      timelineData.set(date, { count, cves });
      const dow = dt.getUTCDay(), day = dt.getUTCDate(), month = dt.getUTCMonth() + 1;
      const cls = [];
      if (i === 0 || (month === 1 && day === 1)) cls.push('y');
      else if (day === 1) cls.push('m');
      else if (dow === 1) cls.push('w');
      if (count === 0) cls.push('zero');
      if (topSev) cls.push('sev-' + topSev);
      const top = n <= 1 ? 0 : (i / (n - 1)) * 100;
      const yAttr = cls.includes('y') ? ` data-y="${dt.getUTCFullYear()}"` : '';
      const mshort = monthFmt.format(dt).replace('.', '');
      let dayLabel = String(day);
      if (i === 0) dayLabel = `${day} ${mshort} ${dt.getUTCFullYear()}`;
      else if (month === 1 && day === 1) dayLabel = `1 ${mshort} ${dt.getUTCFullYear()}`;
      else if (day === 1) dayLabel = `1 ${mshort}`;
      return `<i class="${cls.join(' ')}" style="top:${top}%" data-date="${date}" data-day="${esc(dayLabel)}" data-count="${count}" data-i="${i}" title="${esc(fullFmt.format(dt))}" aria-label="${esc(fullFmt.format(dt))}"${topSev ? ` data-sev="${topSev}"` : ''}${yAttr}></i>`;
    }).join('');
    tlBaseHeight = Math.max(240, Math.min(400, window.innerHeight * 0.46));
    tl.style.height = tlBaseHeight + 'px';
    tl.hidden = false;
    updateTimelineCur();
  }

  function updateTimelineCur() {
    const tl = $('#tl');
    if (tl.hidden) return;
    const days = $$('#list .day[data-date]');
    if (!days.length) {
      const first = tl.querySelector('.tk i');
      for (const i of $$('.tk i.cur')) i.classList.remove('cur');
      if (first) first.classList.add('cur');
      return;
    }
    let active = days[0].dataset.date;
    for (const el of days) {
      if (el.getBoundingClientRect().top <= 140) active = el.dataset.date; else break;
    }
    for (const i of $$('.tk i.cur')) i.classList.remove('cur');
    const tick = tl.querySelector(`.tk i[data-date="${active}"]`);
    if (tick) tick.classList.add('cur');
  }

  function goToDate(date) {
    const items = window.__listItems || [];
    const idx = items.findIndex(it => it.date === date);
    if (idx < 0) return;
    if (idx >= state.limit) {
      state.limit = Math.ceil((idx + 1) / PAGE) * PAGE;
      render();
    }
    requestAnimationFrame(() => {
      const el = $(`#list .day[data-date="${date}"]`);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }

  function timelineTick(e) {
    const tl = $('#tl');
    const n = timelineDays.length;
    if (!n) return null;
    const tk = tl.querySelector('.tk');
    const r = tk.getBoundingClientRect();
    if (e.clientX < r.left - 10 || e.clientX > r.right + 10) return null;
    let ratio = (e.clientY - r.top) / Math.max(1, r.height);
    ratio = Math.max(0, Math.min(1, ratio));
    const idx = Math.round(ratio * (n - 1));
    return { date: timelineDays[idx], idx, y: r.top + (n <= 1 ? 0 : (idx / (n - 1)) * r.height) };
  }

  /* ---------- render complessivo ---------- */
  function render() {
    renderBreaking();
    renderList();
    updateFacets();
    renderTimeline(window.__listItems || []);
    updateURL();
  }

  function loadMore() {
    const total = (window.__listItems || []).length;
    if (state.limit >= total) return;
    state.limit += PAGE;
    render();
  }

  /* ---------- dialoghi ---------- */
  let currentTab = 'tab-info';
  function openTab(id) {
    currentTab = id;
    for (const tab of $$('.tabs button')) {
      const on = tab.getAttribute('aria-controls') === id;
      tab.setAttribute('aria-selected', on ? 'true' : 'false');
      const pane = document.getElementById(tab.getAttribute('aria-controls'));
      if (pane) pane.classList.toggle('off', !on);
      if (on) $('#ptitle').textContent = t(tab.getAttribute('aria-controls') === 'tab-log' ? 'about.tabLog' : 'about.tabInfo');
    }
    if (id === 'tab-log') markChangelogSeen();
  }
  function markChangelogSeen() {
    store.set(LS.letto, DATA.changelogVersion);
    $('#how').classList.remove('nuovo');
    $('#agg').hidden = true;
  }

  function renderStoryItem(it) {
    const cls = ['fi'];
    if (it.hot) cls.push('k-hot');
    if (it.scartata) cls.push('k-fuori');
    if (PREFS.has(it.id)) cls.push('fav-on');
    const link = safeUrl(it.url);
    const why = localizedWhy(it), note = localizedNote(it);
    return `<div class="${cls.join(' ')}" data-k="${it.id}" id="sfi-${it.id}">` +
      `<time datetime="${it.date}" title="${esc(longDateYear(it.date))}">${shortDate(it.date)}${favButton(it)}</time>` +
      `<h4><span>${srcSpan(it.source, it.genre)}${vendorSpan(it)}<a class="ext" href="${esc(link)}"${tabAttrs()}>${esc(it.title)}</a></span><span class="marks">${catSpan(it.cat)}</span></h4>` +
      (why ? `<p>${esc(why)}</p>` : '') +
      (note ? `<div class="nota"><span class="nx"><b>${esc(t('note.observer'))}</b>${esc(note)}</span></div>` : '') +
      refsHtml(it, { noStoryLink: true }) +
      `</div>`;
  }

  function openStory(sid, focusId) {
    const st = STORIES.get(sid);
    if (!st) return;
    const members = st.items.map(id => byId.get(id)).filter(Boolean);
    if (!members.length) return;
    const label = storyLabel(st);
    const countTxt = t(members.length === 1 ? 'story.newsOne' : 'story.newsMany', { n: members.length });
    $('#story-title').textContent = label;
    $('#story-body').innerHTML =
      `<div class="fsec"><svg class="ic" aria-hidden="true"><use href="#i-pin"/></svg>${esc(label)} <span style="color:var(--muted);font-weight:400">· ${esc(countTxt)}</span></div>` +
      members.map(renderStoryItem).join('');
    const dlg = $('#storyd');
    dlg.setAttribute('aria-label', t('story.title'));
    if (!dlg.open) dlg.showModal();
    if (focusId) {
      requestAnimationFrame(() => {
        const el = document.getElementById('sfi-' + focusId);
        if (el) {
          el.scrollIntoView({ block: 'center' });
          el.classList.add('flash');
          setTimeout(() => el.classList.remove('flash'), 1900);
        }
      });
    }
  }

  function openNote(it) {
    if (!it || !it.note) return;
    $('#nota-title').textContent = it.title;
    $('#nota-text').textContent = localizedNote(it);
    $('#notad').setAttribute('aria-label', t('note.title'));
    $('#notad').showModal();
  }

  function toggleFav(id) {
    if (!id || !byId.has(id)) return;
    if (PREFS.has(id)) PREFS.delete(id); else PREFS.add(id);
    store.set(LS.pref, JSON.stringify([...PREFS]));
    const on = PREFS.has(id);
    for (const b of $$(`.fav[data-k="${id}"]`)) {
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      const title = on ? t('fav.remove') : t('fav.add');
      b.title = title; b.setAttribute('aria-label', title);
    }
    for (const el of $$(`.it[data-k="${id}"], .fi[data-k="${id}"]`)) el.classList.toggle('fav-on', on);
    $('#favCount').textContent = String(PREFS.size);
    if (state.view === 'preferiti') render();
  }

  function markRead(id) {
    if (!id || LETTE.has(id)) return;
    LETTE.add(id);
    store.set(LS.lette, JSON.stringify([...LETTE]));
    const el = document.getElementById('n-' + id);
    if (el) el.classList.remove('new');
  }

  /* ---------- lingua: applicazione e cambio ---------- */
  let visitCount = 1;
  function statsVars() {
    return {
      items: DATA.items.length,
      sources: DATA.sources.length,
      selected: DATA.items.filter(i => !i.scartata).length,
      hot: DATA.items.filter(i => i.hot && !i.scartata).length,
      stories: DATA.stories.length
    };
  }
  let lastCheckAt = null;
  function updatedLabel() {
    const d = new Date(DATA.generatedAt);
    if (isNaN(d)) return DATA.generatedLabel || '';
    try {
      return new Intl.DateTimeFormat(locale(), { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).format(d);
    } catch { return DATA.generatedLabel || ''; }
  }
  function updatedFullLabel() {
    const d = new Date(DATA.generatedAt);
    if (isNaN(d)) return DATA.generatedLabel || '';
    try {
      return new Intl.DateTimeFormat(locale(), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short' }).format(d);
    } catch { return DATA.generatedLabel || ''; }
  }
  function updateFreshness() {
    const liveEl = $('#live');
    if (!liveEl) return;
    const gen = Date.parse(DATA.generatedAt || '');
    const ageMin = isNaN(gen) ? 0 : (Date.now() - gen) / 60000;
    const stale = ageMin > 90;
    liveEl.classList.toggle('stale', stale);
    let title = t('live.title');
    if (lastCheckAt) {
      try { title += ' · ' + t('live.checked', { time: new Intl.DateTimeFormat(locale(), { hour: '2-digit', minute: '2-digit', hour12: false }).format(lastCheckAt) }); } catch {}
    }
    if (stale) title += ' · ' + t('live.stale');
    liveEl.title = title;
    const upd = $('#upd');
    if (upd) upd.title = t('update.title') + ': ' + updatedFullLabel();
  }
  function visitsHtml() {
    const n = visitCount === 1 ? t('about.timesOne') : t('about.timesMany', { n: visitCount });
    return t('about.visits', { n });
  }
  function renderVisits() {
    const line = visitsHtml();
    const el = $('#visiteLine');
    if (el) el.innerHTML = line;
    const info = $('#tab-info');
    if (info) {
      let p = $('#visiteLine2');
      if (!p) { p = document.createElement('p'); p.className = 'visits'; p.id = 'visiteLine2'; info.appendChild(p); }
      p.innerHTML = line;
    }
  }
  function applyStaticLanguage() {
    const vars = statsVars();
    document.documentElement.lang = lang;
    document.title = t('meta.title');
    const meta = document.querySelector('meta[name="description"]');
    if (meta) meta.setAttribute('content', t('meta.desc'));
    for (const el of $$('[data-i18n]')) el.textContent = t(el.dataset.i18n);
    for (const el of $$('[data-i18n-html]')) el.innerHTML = t(el.dataset.i18nHtml, vars);
    for (const el of $$('[data-i18n-aria]')) el.setAttribute('aria-label', t(el.dataset.i18nAria));
    for (const el of $$('[data-i18n-title]')) el.title = t(el.dataset.i18nTitle);
    for (const el of $$('[data-i18n-tip]')) el.dataset.tip = t(el.dataset.i18nTip);
    for (const el of $$('[data-i18n-placeholder]')) el.placeholder = t(el.dataset.i18nPlaceholder);
    $('#tab-info').innerHTML = t('about.infoHtml', vars);
    $('#tab-log').innerHTML = t('about.changelogHtml', vars);
    renderVisits();
    for (const el of $$('dialog .close')) {
      el.title = t('common.close');
      el.setAttribute('aria-label', t('common.close'));
    }
    $('#notad').setAttribute('aria-label', t('note.title'));
    $('#storyd').setAttribute('aria-label', t('story.title'));
    $('#tl').setAttribute('aria-label', t('tl.aria'));
    $('#updLabel').textContent = updatedLabel();
    updateFreshness();
    const lb = $('#langbtn');
    lb.textContent = lang === 'en' ? 'IT' : 'EN';
    lb.title = t('lang.switch');
    lb.setAttribute('aria-label', t('lang.switch'));
    const sel = $('#lingua');
    if (sel) sel.value = lang;
    $('#foot').innerHTML = t('footer.text', { items: DATA.items.length, sources: DATA.sources.length, label: updatedLabel() });
    const vg = $('.vista');
    if (vg) vg.setAttribute('aria-label', t('view.group'));
    // aggiorna eventuali titoli/aria dinamici
    if ($('#about') && $('#about').open) openTab(currentTab);
  }
  function setLanguage(code) {
    if (code !== 'it' && code !== 'en') return;
    lang = code;
    store.set(LS.lang, lang);
    applyStaticLanguage();
    buildFilters();
    syncControls();
    if ($('#impo').open) syncSettings();
    render();
  }

  function updateGlobalCounts() {
    const selectedCount = DATA.items.filter(i => !i.scartata).length;
    const hotCount = DATA.items.filter(i => i.hot && !i.scartata).length;
    const scartateCount = DATA.items.filter(i => i.scartata).length;
    const pocCount = DATA.items.filter(i => i.poc && i.poc.available && !i.scartata).length;
    const set = (sel, val) => { const el = $(sel); if (el) el.textContent = String(val); };
    set('#tot', DATA.items.length);
    set('#totSel', selectedCount);
    set('#hotCount', hotCount);
    set('#totSc', scartateCount);
    set('#totPoc', pocCount);
  }

  function mergeFilterSet(cur, oldAll, nextAll) {
    if (cur.size === oldAll.length) return new Set(nextAll);
    return new Set([...cur].filter(id => nextAll.includes(id)));
  }

  function refreshData(nextData) {
    const oldCats = ALL.cat, oldGenres = ALL.tipo, oldSources = ALL.fonte;
    const oldIds = new Set(DATA.items.map(i => i.id));
    const added = nextData.items.filter(i => !oldIds.has(i.id) && !i.scartata).length;
    const anchor = (() => {
      if (scrollY <= 140) return null;
      const els = $$('#list .it');
      const el = els.find(x => x.getBoundingClientRect().bottom > 120);
      return el ? { id: el.dataset.k, top: el.getBoundingClientRect().top } : null;
    })();
    const nextCat = mergeFilterSet(state.cat, oldCats, nextData.categories.map(c => c.id));
    const nextTipo = mergeFilterSet(state.tipo, oldGenres, nextData.genres.map(g => g.id));
    const nextFonte = mergeFilterSet(state.fonte, oldSources, nextData.sources.map(s => s.id));
    DATA = nextData;
    rebuildIndices(DATA);
    state.cat = nextCat; state.tipo = nextTipo; state.fonte = nextFonte;
    updateGlobalCounts();
    applyStaticLanguage();
    buildFilters();
    syncControls();
    render();
    if (anchor) {
      const el = document.querySelector(`#list .it[data-k="${anchor.id}"]`);
      if (el) window.scrollBy(0, el.getBoundingClientRect().top - anchor.top);
    }
    return added;
  }

  async function checkLiveUpdate() {
    if (location.protocol === 'file:' || livePolling) return;
    livePolling = true;
    try {
      const res = await fetch('data.js?t=' + Date.now(), { cache: 'no-store' });
      if (!res.ok) return;
      lastCheckAt = new Date();
      updateFreshness();
      const text = await res.text();
      const marker = 'window.OBS_DATA = ';
      const i = text.indexOf(marker);
      if (i < 0) return;
      let raw = text.slice(i + marker.length).trim();
      if (raw.endsWith(';')) raw = raw.slice(0, -1);
      const next = JSON.parse(raw);
      if (!next || !Array.isArray(next.items)) return;
      if (next.generatedAt === DATA.generatedAt && next.newest === DATA.newest && next.items.length === DATA.items.length) {
        updateFreshness();
        return;
      }
      const added = refreshData(next);
      updateFreshness();
      if (added > 0) toast(t(added === 1 ? 'live.updatedOne' : 'live.updatedMany', { n: added }));
    } catch {} finally { livePolling = false; }
  }
  let livePolling = false;
  const LIVE_POLL_MS = 60000;
  function startLive() {
    if (location.protocol === 'file:') return;
    setInterval(() => { if (!document.hidden) checkLiveUpdate(); }, LIVE_POLL_MS);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) checkLiveUpdate(); });
  }

  /* ---------- inizializzazione stato ---------- */
  // contatore visite locale (serve anche per le righe "visite" in Come funziona)
  visitCount = (parseInt(store.get(LS.visite) || '0', 10) || 0) + 1;
  store.set(LS.visite, String(visitCount));

  applyStaticLanguage();
  buildFilters();

  const params = new URLSearchParams(location.search);
  if (params.toString()) {
    applyParams(params);
  } else if (remembering()) {
    const saved = store.get(LS.filtri);
    if (saved) applyParams(new URLSearchParams(saved));
  }
  syncControls();

  // novità: base = ultima visita precedente; poi aggiorniamo l'ora
  const novitaOn = store.get(LS.novita) === '1';
  const prevVisit = parseFloat(store.get(LS.ultima) || '0');
  if (novitaOn && prevVisit > 0) newThreshold = prevVisit;
  if (novitaOn) store.set(LS.ultima, String(Date.now() / 1000));

  updateGlobalCounts();

  // contesto nuovo/vecchio visitatore
  const seenBefore = store.get(LS.visto) === '1';
  if (!seenBefore) {
    store.set(LS.visto, '1');
    store.set(LS.letto, DATA.changelogVersion);
  } else if (store.get(LS.letto) !== DATA.changelogVersion) {
    $('#how').classList.add('nuovo');
  }

  lastCheckAt = new Date();
  updateFreshness();
  render();
  startLive();
  requestAnimationFrame(() => document.documentElement.classList.remove('restoring'));

  // banner novità per chi torna
  if (seenBefore && store.get(LS.letto) !== DATA.changelogVersion) {
    const agg = $('#agg');
    agg.hidden = false;
    agg.querySelector('.bar')?.addEventListener('animationend', () => { agg.hidden = true; });
  }
  // primo accesso: apri "Come funziona" una volta
  if (!seenBefore) {
    setTimeout(() => {
      if (!document.querySelector('dialog[open]')) {
        $('#about').showModal();
        openTab('tab-info');
      }
    }, 350);
  }

  /* ---------- eventi: filtri ---------- */
  $('#q').addEventListener('input', e => {
    state.q = e.target.value.trim();
    if (state.view === 'miei') { state.view = 'selezione'; syncViewButtons(); }
    state.limit = PAGE;
    saveFilters();
    render();
  });
  $('#form').addEventListener('change', e => {
    if (e.target.id === 'q' || e.target.closest('.vista')) return;
    readControls();
    if (state.view === 'miei') { state.view = 'selezione'; syncViewButtons(); }
    state.limit = PAGE;
    saveFilters();
    render();
  });
  $('#form').addEventListener('submit', e => {
    e.preventDefault();
    readControls();
    if (state.view === 'miei') { state.view = 'selezione'; syncViewButtons(); }
    state.limit = PAGE;
    saveFilters();
    render();
  });

  // toggle "tutti / nessuno" e viste
  document.addEventListener('click', e => {
    const btn = e.target.closest('.all');
    if (btn) {
      const g = btn.dataset.all || btn.dataset.none;
      if (g && ALL[g]) {
        state[g] = btn.dataset.all ? new Set(ALL[g]) : new Set();
        if (state.view === 'miei') state.view = 'selezione';
        syncControls();
        if (g === 'fonte' && state.sortFonte != null) buildSourceList();
        syncControls();
        state.limit = PAGE;
        saveFilters();
        render();
      }
      return;
    }
  });

  $('#solohot').addEventListener('click', () => {
    state.soloHot = !state.soloHot;
    if (state.view === 'miei') state.view = 'selezione';
    state.limit = PAGE;
    syncControls();
    saveFilters();
    render();
  });

  $('#sortFonte').addEventListener('click', e => {
    e.preventDefault();
    state.sortFonte = state.sortFonte === 'num' ? 'az' : 'num';
    buildSourceList();
    syncControls();
    updateFacets();
  });

  document.addEventListener('click', e => {
    const vb = e.target.closest('.vista button[data-v]');
    if (!vb) return;
    const v = vb.dataset.v;
    if (v === 'miei') {
      if (MIEI == null) {
        document.body.classList.remove('sheet');
        syncSettings();
        $('#impo').showModal();
        const box = $('#mieisez');
        box.classList.remove('lampo');
        void box.offsetWidth;
        box.classList.add('lampo');
        box.scrollIntoView({ block: 'center' });
        toast(t('toast.needSave'));
        return;
      }
      const p = new URLSearchParams(MIEI);
      const q = state.q;
      applyParams(p);
      state.q = q;
      state.view = 'miei';
      state.limit = PAGE;
      syncControls();
      saveFilters();
      render();
      return;
    }
    state.view = v === 'preferiti' ? 'preferiti' : 'selezione';
    state.limit = PAGE;
    syncViewButtons();
    saveFilters();
    render();
  });

  // mobile: pannello filtri
  $('#filt').addEventListener('click', () => document.body.classList.add('sheet'));
  $('#closefilt').addEventListener('click', () => document.body.classList.remove('sheet'));
  document.addEventListener('click', e => {
    if (document.body.classList.contains('sheet') && !e.target.closest('aside, #filt, dialog')) {
      document.body.classList.remove('sheet');
    }
  });

  // tastiera
  addEventListener('keydown', e => {
    if (e.key === 'Escape') document.body.classList.remove('sheet');
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || '')) {
      e.preventDefault();
      $('#q').focus();
    }
  });

  function buildFixPrompt(it) {
    const cves = (it.cve || []).map(cve => {
      const info = (DATA.cves && DATA.cves[cve]) || {};
      const sev = t('sev.' + (info.severity || it.severity || 'unknown'));
      const score = info.score != null ? `, CVSS ${info.score}` : '';
      return `${cve}: ${sev}${score}`;
    });
    const vendor = it.vendor ? it.vendor.name : '';
    const poc = (it.poc && it.poc.available) ? (it.poc.url || 'disponibile') : t('poc.noneTitle');
    const refs = (it.refs || []).map(r => `${r.label}: ${r.url}`).join('\n');
    if (lang === 'en') {
      return [
        'You are an application security assistant. Help me fix and verify the following vulnerability in my project, working only in authorised environments.',
        '',
        'Vulnerability: ' + cves.join('; '),
        'News title: ' + it.title,
        vendor ? 'Vendor/product: ' + vendor : '',
        'Source: ' + it.url,
        'Public PoC: ' + poc,
        'References:\n' + refs,
        '',
        'Tasks:',
        '1. Locate the affected components, versions and configurations in the repository.',
        '2. Propose the smallest safe fix (code, configuration or dependency upgrade) with files and commands.',
        '3. Add regression tests and an isolated reproduction test.',
        '4. Suggest temporary mitigations and detection rules (logs, WAF, IDS).',
        '5. List validation steps, rollback plan and residual risks.',
        '',
        'Constraints: do not invent CVEs or references; cite the sources; ask before modifying files; do not run offensive actions outside the authorised scope.'
      ].filter(Boolean).join('\n');
    }
    return [
      'Sei un assistente di sicurezza applicativa. Aiutami a correggere e verificare la vulnerabilità seguente nel mio progetto, operando solo in ambienti autorizzati.',
      '',
      'Vulnerabilità: ' + cves.join('; '),
      'Titolo notizia: ' + it.title,
      vendor ? 'Vendor/prodotto: ' + vendor : '',
      'Fonte: ' + it.url,
      'PoC pubblica: ' + poc,
      'Riferimenti:\n' + refs,
      '',
      'Obiettivo:',
      '1. Individua nel repository i componenti, le versioni e le configurazioni esposte.',
      '2. Proponi la patch minima e sicura (codice, configurazione o aggiornamento) con file e comandi.',
      '3. Aggiungi test di regressione e un test di riproduzione in ambiente isolato.',
      '4. Suggerisci mitigazioni temporanee e regole di rilevamento (log, WAF, IDS).',
      '5. Elenca passi di validazione, piano di rollback e rischi residui.',
      '',
      'Vincoli: non inventare CVE o riferimenti; cita le fonti; chiedi conferma prima di modificare file; nessuna azione offensiva fuori perimetro.'
    ].filter(Boolean).join('\n');
  }

  function fallbackCopy(text) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.top = '-1000px'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove();
    } catch {}
  }
  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      try { await navigator.clipboard.writeText(text); return; } catch {}
    }
    fallbackCopy(text);
  }

  /* ---------- eventi: schede dinamiche ---------- */
  document.addEventListener('click', e => {
    // copia prompt fix per LLM/agente
    const fix = e.target.closest('.fix-link');
    if (fix) {
      const it = byId.get(fix.dataset.fix);
      if (it) { copyText(buildFixPrompt(it)); toast(t('fix.copied')); }
      e.preventDefault();
      return;
    }
    // commenta su Macchina Zero: copia titolo + link e lascia aprire il forum
    const mz = e.target.closest('.mz-link');
    if (mz) {
      const it = byId.get(mz.dataset.mz);
      if (it) {
        copyText(`${it.title}\n${it.url}`);
        toast(t('mz.copied'));
      }
      // non blocchiamo la navigazione: il link esterno apre /submit (anche in nuova scheda)
    }
    // cuore preferiti
    const fav = e.target.closest('.fav');
    if (fav) { e.preventDefault(); e.stopPropagation(); toggleFav(fav.dataset.k); return; }

    // nota dell'osservatore
    const nota = e.target.closest('.nota');
    if (nota && !nota.closest('dialog')) {
      if (nota.classList.contains('lunga') || e.target.closest('.vt')) {
        const it = byId.get(nota.dataset.k);
        if (it) { e.preventDefault(); openNote(it); return; }
      }
    }

    // vicenda
    const vic = e.target.closest('[data-story]');
    if (vic && (vic.classList.contains('ph') || vic.classList.contains('tutte') || vic.classList.contains('vic-va'))) {
      e.preventDefault();
      openStory(vic.dataset.story);
      return;
    }
    const pt = e.target.closest('.prevs .pt');
    if (pt) {
      e.preventDefault();
      const id = pt.dataset.k;
      const inList = document.getElementById('n-' + id);
      if (inList) {
        inList.scrollIntoView({ behavior: 'smooth', block: 'center' });
        inList.classList.add('flash');
        setTimeout(() => inList.classList.remove('flash'), 1900);
      } else {
        openStory(pt.dataset.story, id);
      }
      return;
    }

    // carica altre
    if (e.target.closest('#more')) { loadMore(); return; }
  });

  // link esterni: nuova scheda e "letta"
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a) return;
    const holder = a.closest('[data-k]');
    if (holder && holder.dataset.k) markRead(holder.dataset.k);
    let url;
    try { url = new URL(a.getAttribute('href'), location.href); } catch { return; }
    const external = /^https?:$/.test(url.protocol) && url.origin !== location.origin;
    if (!external) return;
    if (newTab()) { a.target = '_blank'; a.rel = 'noopener'; }
    else { a.removeAttribute('target'); a.removeAttribute('rel'); }
  });

  // observer per caricare altre notizie scorrendo
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      if (entries.some(x => x.isIntersecting) && !moreLock) {
        moreLock = true;
        setTimeout(() => {
          moreLock = false;
          const more = $('#more');
          if (more && !more.hidden) loadMore();
        }, 140);
      }
    }, { rootMargin: '500px 0px' });
    io.observe($('#more'));
  }

  /* ---------- timeline eventi ---------- */
  const tl = $('#tl');
  const tlLabels = $('#tllabels');
  let tlLastDate = null;
  let tlExpanded = false;
  let tlExpanding = false;
  let tlLastHit = null;
  let tlExpandTimer = null;
  let tlDateTimer = null;
  let tlPendingDate = null;
  let tlCloseTimer = null;
  let tlPointerY = null;
  let tlTargetY = null;
  let tlLensY = null;
  let tlLensRaf = 0;
  let tlActiveMaxW = 0;
  let tlLabelFullH = 0;
  let tlLastLabelTop = NaN;
  let tlLastLabelMaxH = NaN;
  var tlLastTickY = 0;
  const TL_LENS_M = 4.0;
  const tlReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  function tlTickBaseY(idx) {
    const tk = tl.querySelector('.tk');
    const r = tk.getBoundingClientRect();
    const n = timelineDays.length;
    return r.top + (n <= 1 ? 0 : (idx / (n - 1)) * r.height);
  }

  function tlBaseTickWidth(el) {
    if (el.classList.contains('y')) return 23;
    if (el.classList.contains('m')) return 16;
    if (el.classList.contains('w')) return 11;
    return 6;
  }

  function applyTlLens() {
    const ticks = $$('#tl .tk i');
    if (!ticks.length || tlLensY == null) return null;
    const tk = tl.querySelector('.tk');
    const r = tk.getBoundingClientRect();
    const H = Math.max(1, r.height);
    const top = r.top;
    const n = ticks.length;
    const R = Math.min(188, Math.max(120, H * 0.26));
    const bottom = top + H;
    const center = Math.max(top, Math.min(bottom, tlLensY));
    const spanUp = Math.max(1, center - top);
    const spanDown = Math.max(1, bottom - center);
    const base = new Array(n);
    const moved = new Array(n);
    for (let j = 0; j < n; j++) {
      const by = top + (n <= 1 ? 0 : (j / (n - 1)) * H);
      base[j] = by;
      const d = by - center;
      if (d === 0) { moved[j] = center; continue; }
      const span = d < 0 ? spanUp : spanDown;
      const u = Math.max(-1, Math.min(1, d / span));
      const au = Math.abs(u);
      // lente monotona: centro fisso, bordi fissi, pendenza massima al centro
      moved[j] = center + span * Math.sign(u) * (TL_LENS_M * au / (1 + (TL_LENS_M - 1) * au));
    }
    const activeIdx = tlLastHit ? tlLastHit.idx : -1;
    const sigmaW = Math.max(60, R * 0.55);
    const sigmaH = Math.max(40, R * 0.32);
    let activeY = null;
    for (let j = 0; j < n; j++) {
      const el = ticks[j];
      const baseY = base[j];
      const d = baseY - center;
      const gw = Math.exp(-(d * d) / (sigmaW * sigmaW));
      const gh = Math.exp(-(d * d) / (sigmaH * sigmaH));
      const y = moved[j];
      const delta = y - baseY;
      const hot = j === activeIdx;
      const baseW = tlBaseTickWidth(el);
      let width;
      if (hot) {
        width = tlActiveMaxW > 0 ? tlActiveMaxW : 94;
      } else {
        const cap = tlActiveMaxW > 0 ? Math.max(42, tlActiveMaxW - 8) : 88;
        width = Math.min(cap, baseW * (1 + 13.5 * gw));
      }
      const thick = Math.min(6.2, Math.max(1, 1 + 4.8 * gh + (hot ? 1 : 0)));
      el.style.width = width.toFixed(1) + 'px';
      el.style.height = thick.toFixed(2) + 'px';
      el.style.transform = `translateY(calc(-50% + ${delta.toFixed(2)}px))`;
      el.style.zIndex = hot ? '3' : (gw > 0.45 ? '2' : '1');
      el.classList.toggle('hot', hot);
      if (hot) activeY = y;
    }
    return activeY != null ? activeY : center;
  }

  function tlLensStep() {
    if (!tlExpanded) { tlLensRaf = 0; return; }
    if (tlTargetY != null) {
      if (tlLensY == null) tlLensY = tlTargetY;
      const diff = tlTargetY - tlLensY;
      if (tlReducedMotion.matches || Math.abs(diff) < 0.25) tlLensY = tlTargetY;
      else tlLensY += diff * 0.25;
    }
    const activeY = applyTlLens();
    if (activeY != null) {
      tlLastTickY = activeY;
      if (tlLabels.classList.contains('on')) positionTlLabels(activeY);
    }
    tlLensRaf = requestAnimationFrame(tlLensStep);
  }
  function startTlLens() {
    if (!tlLensRaf) tlLensRaf = requestAnimationFrame(tlLensStep);
  }

  function positionTlLabels(tickY) {
    if (!tlLabels.classList.contains('on') || tickY == null) return;
    const gap = 12;
    const fullH = tlLabelFullH || tlLabels.scrollHeight;
    const above = tickY - gap - 10;
    const below = innerHeight - tickY - gap - 10;
    let maxH, top, origin;
    if (above >= Math.min(fullH, 140) || above >= below) {
      maxH = Math.max(40, Math.min(fullH, above));
      const h = Math.min(fullH, maxH);
      top = Math.max(10, tickY - gap - h);
      origin = 'right bottom';
    } else {
      maxH = Math.max(60, Math.min(fullH, below));
      top = tickY + gap;
      origin = 'right top';
    }
    if (!(Math.abs(top - tlLastLabelTop) <= 0.4)) {
      tlLabels.style.top = top.toFixed(2) + 'px';
      tlLastLabelTop = top;
    }
    if (!(Math.abs(maxH - tlLastLabelMaxH) <= 0.4)) {
      tlLabels.style.maxHeight = maxH.toFixed(2) + 'px';
      tlLastLabelMaxH = maxH;
    }
    tlLabels.style.transformOrigin = origin;
  }

  function showTlDate(date, tickY) {
    if (tlLastDate !== date) {
      tlLastDate = date;
      const rec = timelineData.get(date) || { count: 0, cves: new Map() };
      const cves = [...rec.cves.entries()].sort((a, b) => (sevRank(b[1].severity) - sevRank(a[1].severity)) || ((b[1].score || 0) - (a[1].score || 0)));
      const dt = dateObj(date);
      const dateFmt = new Intl.DateTimeFormat(locale(), { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(dt);
      const countTxt = t(rec.count === 1 ? 'common.newsOne' : 'common.newsMany', { n: rec.count });
      const cveTxt = cves.length ? ` · ${cves.length} CVE` : '';
      const head = `<div class="tl-dayhead"><b>${esc(dateFmt)}</b><span>${esc(countTxt + cveTxt)}</span></div>`;
      const cveHtml = cves.slice(0, 40).map(([cve, info], idx) => {
        const sev = info.severity || 'unknown';
        const sevLabel = t('sev.' + sev);
        const scoreTxt = info.score != null ? ` (CVSS ${info.score})` : '';
        const title = `${sevLabel}${scoreTxt} - ${info.title || ''}`;
        const href = info.itemId ? `#n-${info.itemId}` : '#';
        return `<a class="tl-label sev-${esc(sev)}" style="--i:${idx}" href="${esc(href)}" data-k="${esc(info.itemId || '')}" title="${esc(title)}">${esc(cve)}</a>`;
      }).join('') + (cves.length > 40 ? `<span class="tl-label cve-more">+${cves.length - 40}</span>` : '');
      tlLabels.innerHTML = head + cveHtml;
      tlLabels.classList.remove('on', 'waiting');
      tlLastLabelTop = NaN;
      tlLastLabelMaxH = NaN;
      tlLabels.style.maxHeight = '';
      const labelEls = [...tlLabels.querySelectorAll('.tl-label[data-k]')];
      const maxCveW = labelEls.length ? Math.ceil(Math.max(...labelEls.map(e => e.offsetWidth))) + 2 : 0;
      const activeW = maxCveW > 0 ? maxCveW : 94;
      tlActiveMaxW = activeW;
      document.documentElement.style.setProperty('--tl-lane', activeW + 'px');
      tlLabelFullH = tlLabels.scrollHeight;
      startTlLens();
      const onDate = date;
      requestAnimationFrame(() => {
        if (tlLastDate === onDate && tlLabels.innerHTML) {
          tlLabels.classList.add('on');
          if (tlLastTickY != null) positionTlLabels(tlLastTickY);
        }
      });
    }
    if (tlLabels.classList.contains('on') && tickY != null) positionTlLabels(tickY);
  }

  function closeTimeline() {
    tlExpanded = false;
    tlExpanding = false;
    clearTimeout(tlExpandTimer);
    clearTimeout(tlDateTimer);
    clearTimeout(tlCloseTimer);
    tlCloseTimer = null;
    tlPointerY = null;
    tlPendingDate = null;
    tlTargetY = null;
    tlLensY = null;
    if (tlLensRaf) { cancelAnimationFrame(tlLensRaf); tlLensRaf = 0; }
    tl.style.top = '';
    tl.style.height = tlBaseHeight + 'px';
    tlLabels.classList.remove('on', 'waiting');
    tlLabels.innerHTML = '';
    tlLabels.style.maxHeight = '';
    tlLabels.style.top = '';
    tlLastDate = null;
    tlLastHit = null;
    tlLastTickY = 0;
    tlActiveMaxW = 0;
    tlLabelFullH = 0;
    tlLastLabelTop = NaN;
    tlLastLabelMaxH = NaN;
    document.documentElement.style.removeProperty('--tl-lane');
    for (const k of $$('.tk i', tl)) {
      k.style.removeProperty('width');
      k.style.removeProperty('height');
      k.style.removeProperty('transform');
      k.style.removeProperty('zIndex');
      k.classList.remove('hot', 'active-tick');
    }
  }

  function jumpToItem(id) {
    closeTimeline();
    if (!id) return;
    const items = window.__listItems || [];
    const idx = items.findIndex(it => it.id === id);
    if (idx >= 0 && idx >= state.limit) {
      state.limit = Math.ceil((idx + 1) / PAGE) * PAGE;
      render();
    }
    requestAnimationFrame(() => {
      const el = document.getElementById('n-' + id);
      if (!el) return;
      const r = el.getBoundingClientRect();
      const targetY = Math.max(0, Math.round(scrollY + r.top - (innerHeight - r.height) / 2));
      const dist = Math.abs(targetY - scrollY);
      window.scrollTo({ top: targetY, behavior: dist > 2500 ? 'auto' : 'smooth' });
      activeFlashId = id;
      clearTimeout(activeFlashTimer);
      el.classList.add('flash');
      activeFlashTimer = setTimeout(() => {
        activeFlashId = null;
        document.querySelectorAll('.it.flash').forEach(x => x.classList.remove('flash'));
      }, 1900);
    });
  }

  function tlHitAtY(y) {
    const tk = tl.querySelector('.tk');
    const r = tk.getBoundingClientRect();
    const n = timelineDays.length;
    if (!n) return null;
    let ratio = (y - r.top) / Math.max(1, r.height);
    ratio = Math.max(0, Math.min(1, ratio));
    const idx = Math.round(ratio * (n - 1));
    return { date: timelineDays[idx], idx, y: r.top + (n <= 1 ? 0 : (idx / (n - 1)) * r.height) };
  }

  tl.addEventListener('mousemove', e => {
    const hit = timelineTick(e);
    if (!hit) return;
    tlLastHit = hit;
    tlPointerY = e.clientY;
    tlTargetY = hit.y;
    if (!tlExpanded) return;
    startTlLens();
    if (!tlExpanding) {
      if (hit.date !== tlLastDate) {
        clearTimeout(tlDateTimer);
        tlDateTimer = setTimeout(() => {
          if (tlExpanded && !tlExpanding && tlPendingDate) {
            showTlDate(tlPendingDate, tlLastTickY || hit.y);
          }
        }, 45);
        tlPendingDate = hit.date;
      } else {
        clearTimeout(tlDateTimer);
        tlPendingDate = null;
        if (tlLabels.classList.contains('on')) positionTlLabels(tlLastTickY || hit.y);
      }
    }
  });
  function cancelTlClose() { clearTimeout(tlCloseTimer); tlCloseTimer = null; }
  function scheduleTlClose() { clearTimeout(tlCloseTimer); tlCloseTimer = setTimeout(closeTimeline, 160); }
  tl.addEventListener('mouseenter', e => {
    cancelTlClose();
    if (tlExpanded) return;
    tlExpanded = true;
    tlExpanding = true;
    tl.style.top = TL_TOP + 'px';
    tl.style.height = tlExpandedHeight() + 'px';
    tlLabels.classList.add('waiting');
    const hit = timelineTick(e);
    tlPointerY = e.clientY;
    if (hit) {
      tlLastHit = hit;
      tlTargetY = hit.y;
      tlLensY = hit.y;
    }
    startTlLens();
    clearTimeout(tlExpandTimer);
    tlExpandTimer = setTimeout(() => {
      tlExpanding = false;
      if (tlPointerY == null) return;
      const hitNow = tlHitAtY(tlPointerY);
      if (hitNow) {
        tlLastHit = hitNow;
        tlTargetY = hitNow.y;
        tlPendingDate = null;
        showTlDate(hitNow.date, tlLastTickY || hitNow.y);
      }
    }, 460);
  });
  tl.addEventListener('mouseleave', e => {
    clearTimeout(tlDateTimer);
    if (e.relatedTarget && e.relatedTarget.closest && e.relatedTarget.closest('#tllabels')) return;
    scheduleTlClose();
  });
  tlLabels.addEventListener('mouseenter', () => { cancelTlClose(); clearTimeout(tlDateTimer); });
  tlLabels.addEventListener('mouseleave', e => {
    if (e.relatedTarget && e.relatedTarget.closest && e.relatedTarget.closest('#tl')) return;
    scheduleTlClose();
  });
  tlLabels.addEventListener('click', e => {
    const a = e.target.closest('.tl-label[data-k]');
    if (!a) return;
    e.preventDefault();
    jumpToItem(a.dataset.k);
  });
  tl.addEventListener('click', e => {
    const hit = timelineTick(e);
    if (!hit) return;
    const count = (window.__listItems || []).filter(it => it.date === hit.date).length;
    if (count > 0) goToDate(hit.date);
  });

  let scrollTick = false;
  window.addEventListener('scroll', () => {
    if (scrollTick) return;
    scrollTick = true;
    requestAnimationFrame(() => { scrollTick = false; updateTimelineCur(); });
  }, { passive: true });
  window.addEventListener('resize', () => {
    if (!tl || tl.hidden) return;
    tlBaseHeight = Math.max(240, Math.min(400, window.innerHeight * 0.46));
    if (tlExpanded) {
      tl.style.top = TL_TOP + 'px';
      tl.style.height = tlExpandedHeight() + 'px';
    } else {
      tl.style.height = tlBaseHeight + 'px';
    }
  });

  /* ---------- dialoghi: about, impostazioni, chiusura fuori ---------- */
  for (const dlg of $$('dialog')) {
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  }

  for (const tab of $$('.tabs button')) {
    tab.addEventListener('click', () => openTab(tab.getAttribute('aria-controls')));
  }

  function syncSettings() {
    $('#scuro').checked = document.documentElement.dataset.theme !== 'light';
    $('#schede').checked = getBool(LS.schede, true);
    $('#ricorda').checked = getBool(LS.ricorda, true);
    $('#novita').checked = store.get(LS.novita) === '1';
    $('#mieion').hidden = MIEI == null;
    const sel = $('#lingua');
    if (sel) sel.value = lang;
  }

  $('#how').addEventListener('click', () => {
    document.body.classList.remove('sheet');
    const unseen = $('#how').classList.contains('nuovo');
    $('#about').showModal();
    openTab(unseen ? 'tab-log' : 'tab-info');
  });
  $('#impob').addEventListener('click', () => {
    document.body.classList.remove('sheet');
    syncSettings();
    $('#impo').showModal();
  });
  $('#agg .go').addEventListener('click', () => {
    $('#agg').hidden = true;
    if (!document.querySelector('dialog[open]')) $('#about').showModal();
    openTab('tab-log');
  });

  $('#scuro').addEventListener('change', () => {
    const dark = $('#scuro').checked;
    if (dark) { delete document.documentElement.dataset.theme; store.del(LS.tema); }
    else { document.documentElement.dataset.theme = 'light'; store.set(LS.tema, 'chiaro'); }
  });
  $('#schede').addEventListener('change', () => {
    if ($('#schede').checked) store.del(LS.schede); else store.set(LS.schede, '0');
    render();
  });
  $('#ricorda').addEventListener('change', () => {
    if ($('#ricorda').checked) store.del(LS.ricorda);
    else { store.set(LS.ricorda, '0'); store.del(LS.filtri); }
    saveFilters();
  });
  $('#novita').addEventListener('change', () => {
    if ($('#novita').checked) {
      store.set(LS.novita, '1');
      store.set(LS.ultima, String(Date.now() / 1000));
      newThreshold = 0;
    } else {
      store.del(LS.novita);
      store.del(LS.ultima);
      newThreshold = 0;
    }
    render();
  });
  $('#salvamiei').addEventListener('click', () => {
    MIEI = currentParams(false, false).toString();
    store.set(LS.miei, MIEI);
    $('#mieion').hidden = false;
    $('#mieimsg').textContent = t('settings.savedMark');
    setTimeout(() => { $('#mieimsg').textContent = ''; }, 2200);
    syncViewButtons();
    toast(t('toast.filtersSaved'));
  });
  $('#toglimiei').addEventListener('click', () => {
    MIEI = null;
    store.del(LS.miei);
    $('#mieion').hidden = true;
    $('#mieimsg').textContent = '';
    if (state.view === 'miei') state.view = 'selezione';
    syncViewButtons();
    toast(t('toast.filtersRemoved'));
  });
  $('#viste').addEventListener('click', () => {
    LETTE = new Set(DATA.items.map(i => i.id));
    store.set(LS.lette, JSON.stringify([...LETTE]));
    if (store.get(LS.novita) === '1') store.set(LS.ultima, String(Date.now() / 1000));
    newThreshold = 0;
    render();
    toast(t('toast.allSeen'));
  });
  $('#azzera').addEventListener('click', () => {
    if (!confirm(t('toast.confirmReset'))) return;
    PREFS = new Set(); LETTE = new Set(); MIEI = null;
    store.del(LS.pref); store.del(LS.lette); store.del(LS.miei);
    store.del(LS.filtri); store.del(LS.ultima);
    newThreshold = 0;
    syncControls(); syncSettings(); render();
    toast(t('toast.reset'));
  });

  /* ---------- lingua ---------- */
  $('#langbtn').addEventListener('click', () => setLanguage(lang === 'en' ? 'it' : 'en'));
  $('#lingua').addEventListener('change', e => setLanguage(e.target.value));

  /* ---------- tooltip ---------- */
  const tip = $('#tip');
  function showTip(el) {
    const text = el.dataset.tip;
    if (!text) return;
    tip.textContent = text;
    tip.classList.add('corto');
    tip.hidden = false;
    const r = el.getBoundingClientRect();
    const tr = tip.getBoundingClientRect();
    let left = r.left + r.width / 2 - tr.width / 2;
    left = Math.max(8, Math.min(left, innerWidth - tr.width - 8));
    let top = r.bottom + 8;
    if (top + tr.height > innerHeight - 8) top = r.top - tr.height - 8;
    tip.style.left = `${left}px`;
    tip.style.top = `${Math.max(8, top)}px`;
  }
  document.addEventListener('mouseover', e => {
    const el = e.target.closest('.q[data-tip]');
    if (el) showTip(el);
  });
  document.addEventListener('mouseout', e => {
    if (e.target.closest('.q[data-tip]')) tip.hidden = true;
  });
  document.addEventListener('focusin', e => {
    const el = e.target.closest('.q[data-tip]');
    if (el) showTip(el);
  });
  document.addEventListener('focusout', e => {
    if (e.target.closest('.q[data-tip]')) tip.hidden = true;
  });
  window.addEventListener('scroll', () => { tip.hidden = true; }, { passive: true });

  // rendi visibile lo stato "miei" anche se ricaricato da URL
  // (i filtri salvati sono applicati solo su richiesta del bottone)

})();
