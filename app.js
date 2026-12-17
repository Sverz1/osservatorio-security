/* Osservatorio Security — logica client, senza dipendenze.
   I dati arrivano da data.js (window.OBS_DATA); tutto lo stato utente resta in localStorage. */
(() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const DATA = window.OBS_DATA;
  if (!DATA) { console.error('Osservatorio Security: data.js mancante'); return; }

  document.documentElement.classList.remove('nojs');

  /* ---------- storage sicuro ---------- */
  const LS = {
    tema: 'obs.tema', schede: 'obs.schede', ricorda: 'obs.ricorda', novita: 'obs.novita',
    filtri: 'obs.filtri', miei: 'obs.miei', pref: 'obs.pref', lette: 'obs.lette',
    visto: 'obs.visto', letto: 'obs.letto', visite: 'obs.visite', ultima: 'obs.ultimaVisita'
  };
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, String(v)); } catch {} },
    del(k) { try { localStorage.removeItem(k); } catch {} },
    json(k, def) { try { const v = localStorage.getItem(k); return v == null ? def : JSON.parse(v); } catch { return def; } }
  };
  const getBool = (k, def) => { const v = store.get(k); return v == null ? def : v !== '0'; };

  /* ---------- indici ---------- */
  const byId = new Map(DATA.items.map(i => [i.id, i]));
  const CATS = new Map(DATA.categories.map(c => [c.id, c]));
  const GENRES = new Map(DATA.genres.map(g => [g.id, g]));
  const SOURCES = new Map(DATA.sources.map(s => [s.id, s]));
  const STORIES = new Map(DATA.stories.map(s => [s.id, s]));
  const ALL = {
    cat: DATA.categories.map(c => c.id),
    tipo: DATA.genres.map(g => g.id),
    fonte: DATA.sources.map(s => s.id)
  };
  const PAGE = 24;

  /* ---------- stato ---------- */
  let PREFS = new Set(store.json(LS.pref, []));
  let LETTE = new Set(store.json(LS.lette, []));
  let MIEI = store.get(LS.miei);           // stringa query salvata, oppure null
  let newThreshold = 0;                    // epoch (secondi) della visita precedente
  let moreLock = false;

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
  const shortDate = d => { const dt = dateObj(d); return `${dt.getUTCDate()} ${MESI[dt.getUTCMonth()]}`; };
  const longDate = d => new Intl.DateTimeFormat('it-IT', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' }).format(dateObj(d));
  const longDateYear = d => new Intl.DateTimeFormat('it-IT', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(dateObj(d));
  const monthLabel = ym => { const [y, m] = ym.split('-'); return `${MESI_LONG[+m - 1] || m} ${y}`; };
  const newTab = () => getBool(LS.schede, true);
  const tabAttrs = () => newTab() ? ' target="_blank" rel="noopener"' : '';
  const remembering = () => getBool(LS.ricorda, true);

  function sinceLabel(epoch) {
    const diff = Math.max(0, Math.floor(Date.now() / 1000 - epoch));
    const m = Math.floor(diff / 60), h = Math.floor(m / 60);
    if (m < 60) return 'da meno di un\'ora';
    if (h < 48) return `da ${h} ${h === 1 ? 'ora' : 'ore'}`;
    return `da ${Math.floor(h / 24)} giorni`;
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
      it.title, it.why, it.note || '', (it.cve || []).join(' '),
      CATS.get(it.cat)?.label, GENRES.get(it.genre)?.label, src?.name,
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
      `<label><input type="radio" name="periodo" value="" checked> Sempre <span class="n"></span></label>` +
      `<label><input type="radio" name="periodo" value="7g"> Ultimi 7 giorni <span class="n"></span></label>` +
      monthsAvailable.map(ym => `<label><input type="radio" name="periodo" value="${ym}"> ${esc(monthLabel(ym))} <span class="n"></span></label>`).join('');

    // categorie
    $('#cat-list').innerHTML = ALL.cat.map(id => {
      const c = CATS.get(id);
      return `<label data-val="${id}"><input type="checkbox" name="cat" value="${id}" checked> <span class="cat"><svg class="ic" aria-hidden="true"><use href="#${c.icon}"/></svg>${esc(c.label)}</span> <span class="n">0</span></label>`;
    }).join('');

    // generi
    $('#tipo-list').innerHTML = ALL.tipo.map(id => {
      const g = GENRES.get(id);
      return `<label data-val="${id}"><input type="checkbox" name="tipo" value="${id}" checked> <span class="cat"><svg class="ic" aria-hidden="true"><use href="#${g.icon}"/></svg>${esc(g.label)}</span> <span class="n">0</span></label>`;
    }).join('');

    buildSourceList();
  }

  function sourceOrder() {
    const counts = new Map(ALL.fonte.map(id => [id, 0]));
    for (const it of DATA.items) counts.set(it.source, (counts.get(it.source) || 0) + 1);
    const ids = [...ALL.fonte];
    if (state.sortFonte === 'az') {
      ids.sort((a, b) => (SOURCES.get(a)?.name || a).localeCompare(SOURCES.get(b)?.name || b, 'it'));
    } else {
      ids.sort((a, b) => (counts.get(b) - counts.get(a)) || (SOURCES.get(a)?.name || a).localeCompare(SOURCES.get(b)?.name || b, 'it'));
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
      if (b.dataset.v === 'miei') {
        b.classList.toggle('vuoto', MIEI == null);
        b.title = MIEI == null ? 'I miei filtri: si impostano nelle impostazioni' : 'I miei filtri';
      }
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
    sh.title = state.soloHot ? 'Mostra tutte le notizie' : 'Mostra solo queste';
    syncViewButtons();
    $('#sortFonte').textContent = state.sortFonte === 'az' ? 'A-Z' : 'per numero';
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
    const g = GENRES.get(genreId);
    const title = `${g ? g.label + ' · ' : ''}${s ? s.name : sourceId}`;
    return `<span class="src" title="${esc(title)}"><span class="logo-mono">${esc(s ? s.badge : '?')}</span></span>`;
  }
  function catSpan(catId, cls = '') {
    const c = CATS.get(catId) || { label: catId, icon: 'i-altro' };
    return `<span class="cat${cls ? ' ' + cls : ''}"><svg class="ic" aria-hidden="true"><use href="#${c.icon}"/></svg>${esc(c.label)}</span>`;
  }
  function favButton(it, cls = '') {
    const on = PREFS.has(it.id);
    const t = on ? 'Togli dai preferiti' : 'Aggiungi ai preferiti';
    return `<button type="button" class="fav${cls ? ' ' + cls : ''}" data-k="${it.id}" aria-pressed="${on}" title="${t}" aria-label="${t}"><svg class="ic" aria-hidden="true"><use href="#i-cuore"/></svg></button>`;
  }
  function noteHtml(it) {
    if (!it.note) return '';
    return `<div class="nota" data-k="${it.id}"><span class="nx"><b>Osservatore</b>${esc(it.note)}</span><button type="button" class="vt">continua ›</button></div>`;
  }
  function pocHtml(it) {
    const p = it.poc;
    if (!p) return '';
    if (p.available) {
      let title;
      if (p.kind === 'source') title = 'PoC indicata nella fonte';
      else if (p.kind === 'link') title = 'Link a una PoC nella fonte';
      else {
        const repo = p.repo ? ' — ' + p.repo : '';
        const n = p.count > 1 ? ` (${p.count} repository)` : '';
        title = `PoC pubblica${p.cve ? ' per ' + p.cve : ''}${n}${repo}`;
      }
      const n = p.count > 1 ? ` ×${p.count}` : '';
      const url = p.url || it.url;
      return `<a class="poc on ext" href="${esc(safeUrl(url))}"${tabAttrs()} title="${esc(title)}" aria-label="${esc(title)}"><svg class="ic" aria-hidden="true"><use href="#i-bolt"/></svg>PoC${esc(n)}</a>`;
    }
    return `<span class="poc no" title="Nessuna PoC pubblica trovata su PoC-in-GitHub al momento dell'aggiornamento">PoC –</span>`;
  }
  function refsHtml(it, opts = {}) {
    const refs = (it.refs || []).slice(0, 4);
    let out = catSpan(it.cat, 'mcat');
    if (!opts.noStoryLink && it.story && (STORIES.get(it.story)?.items.length || 0) >= 2) {
      out += `<button type="button" class="vic-va" data-story="${it.story}">↪ Vai alla vicenda</button>`;
    }
    const seenURLs = new Set();
    const uniqRefs = refs.filter(r => { const u = safeUrl(r.url); if (seenURLs.has(u)) return false; seenURLs.add(u); return true; });
    const primary = uniqRefs.shift();
    if (primary) {
      out += `<span class="fonte-lbl">Fonte:</span> <a class="ext" href="${esc(safeUrl(primary.url))}"${tabAttrs()}>${esc(primary.label)}</a>`;
    }
    if (uniqRefs.length) {
      out += ' · ' + uniqRefs.map(r => `<a class="ext" href="${esc(safeUrl(r.url))}"${tabAttrs()}>${esc(r.label)}</a>`).join(' · ');
    }
    out += pocHtml(it);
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
    return `<div class="prevs">` +
      `<button type="button" class="linkbtn tutte ph" data-story="${st.id}"><svg class="ic" aria-hidden="true"><use href="#i-pin"/></svg>La vicenda <span style="color:var(--muted);font-weight:400">· ${members.length} notizie</span></button>` +
      rows.map(m => `<div class="prev"><time datetime="${m.date}">${shortDate(m.date)}</time>${srcSpan(m.source, m.genre)}<a class="pt" href="#n-${m.id}" data-k="${m.id}" data-story="${st.id}">${esc(m.title)}</a></div>`).join('') +
      (more > 0 ? `<button type="button" class="linkbtn tutte piu" data-story="${st.id}">…altre ${more} ${more === 1 ? 'notizia' : 'notizie'}…</button>` : '') +
      `</div>`;
  }

  function renderItem(it, opts = {}) {
    const cls = ['it'];
    if (it.hot) cls.push('k-hot');
    if (it.scartata) cls.push('k-fuori');
    if (PREFS.has(it.id)) cls.push('fav-on');
    if (opts.newIds && opts.newIds.has(it.id)) cls.push('new');
    const stitle = `${GENRES.get(it.genre)?.label || it.genre} · ${SOURCES.get(it.source)?.name || it.source}`;
    const link = safeUrl(it.url);
    return `<div class="${cls.join(' ')}" id="n-${it.id}" data-k="${it.id}" data-d="${it.date}" data-a="${it.added}">` +
      `<time datetime="${it.date}" title="${esc(longDateYear(it.date))}">${shortDate(it.date)}${favButton(it)}</time>` +
      `<div class="body">` +
        `<h3><a class="ext" href="${esc(link)}"${tabAttrs()}><span class="src" title="${esc(stitle)}"><span class="logo-mono">${esc(SOURCES.get(it.source)?.badge || '?')}</span></span><span class="ttl">${esc(it.title)}</span></a><span class="marks">${catSpan(it.cat)}</span></h3>` +
        `<div class="why">${it.why ? `<p>${esc(it.why)}</p>` : ''}${noteHtml(it)}</div>` +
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
        html += `<div class="nvsep">Nuove dalla tua ultima visita</div>`;
        sepDone = true;
      }
      html += renderItem(it, { newIds: newSet });
    }
    const list = $('#list');
    list.innerHTML = html;
    requestAnimationFrame(measureNotes);

    const remaining = listItems.length - visible.length;
    const more = $('#more');
    if (remaining > 0) {
      more.hidden = false;
      more.textContent = `Mostra altre ${Math.min(PAGE, remaining)} notizie (${remaining} rimaste)`;
    } else {
      more.hidden = true;
    }
    $('#none').hidden = listItems.length > 0;
    $('#none').textContent = (breakingVisible && listItems.length === 0)
      ? 'Nessun\'altra notizia con questi filtri. Le Breaking restano in cima.'
      : 'Nessuna notizia con questi filtri.';
    $('#count').textContent = `${listItems.length} ${listItems.length === 1 ? 'notizia' : 'notizie'}${state.q ? ` per “${state.q}”` : ''}`;
  }

  /* ---------- timeline ---------- */
  let timelineDays = [];
  function renderTimeline(listItems) {
    const tl = $('#tl');
    const tk = tl.querySelector('.tk');
    const counts = new Map();
    const hots = new Set();
    for (const it of listItems) {
      counts.set(it.date, (counts.get(it.date) || 0) + 1);
      if (it.hot) hots.add(it.date);
    }
    const dates = [...counts.keys()].sort();
    if (dates.length < 2) { tl.hidden = true; timelineDays = []; return; }
    const allDays = [];
    const d = dateObj(dates[0]);
    const end = dateObj(dates[dates.length - 1]);
    while (d <= end) {
      allDays.push(d.toISOString().slice(0, 10));
      d.setUTCDate(d.getUTCDate() + 1);
    }
    allDays.reverse();
    timelineDays = allDays;
    const n = allDays.length;
    tk.innerHTML = allDays.map((date, i) => {
      const dt = dateObj(date);
      const count = counts.get(date) || 0;
      const dow = dt.getUTCDay(), day = dt.getUTCDate(), month = dt.getUTCMonth() + 1;
      const cls = [];
      if (i === 0 || (month === 1 && day === 1)) cls.push('y');
      else if (day === 1) cls.push('m');
      else if (dow === 1) cls.push('w');
      if (count === 0) cls.push('zero');
      if (hots.has(date)) cls.push('hot');
      const top = n <= 1 ? 0 : (i / (n - 1)) * 100;
      return `<i class="${cls.join(' ')}" style="top:${top}%" data-date="${date}" data-count="${count}"></i>`;
    }).join('');
    tl.style.height = Math.max(240, Math.min(520, window.innerHeight * 0.52)) + 'px';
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
  function openTab(id) {
    for (const t of $$('.tabs button')) {
      const on = t.getAttribute('aria-controls') === id;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      const pane = document.getElementById(t.getAttribute('aria-controls'));
      if (pane) pane.classList.toggle('off', !on);
      if (on) $('#ptitle').textContent = t.textContent;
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
    return `<div class="${cls.join(' ')}" data-k="${it.id}" id="sfi-${it.id}">` +
      `<time datetime="${it.date}" title="${esc(longDateYear(it.date))}">${shortDate(it.date)}${favButton(it)}</time>` +
      `<h4><span>${srcSpan(it.source, it.genre)}<a class="ext" href="${esc(link)}"${tabAttrs()}>${esc(it.title)}</a></span><span class="marks">${catSpan(it.cat)}</span></h4>` +
      (it.why ? `<p>${esc(it.why)}</p>` : '') +
      (it.note ? `<div class="nota"><span class="nx"><b>Osservatore</b>${esc(it.note)}</span></div>` : '') +
      refsHtml(it, { noStoryLink: true }) +
      `</div>`;
  }

  function openStory(sid, focusId) {
    const st = STORIES.get(sid);
    if (!st) return;
    const members = st.items.map(id => byId.get(id)).filter(Boolean);
    if (!members.length) return;
    $('#story-title').textContent = st.label || '';
    $('#story-body').innerHTML =
      `<div class="fsec"><svg class="ic" aria-hidden="true"><use href="#i-pin"/></svg>${esc(st.label || 'La vicenda')} <span style="color:var(--muted);font-weight:400">· ${members.length} notizie</span></div>` +
      members.map(renderStoryItem).join('');
    const dlg = $('#storyd');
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
    $('#nota-text').textContent = it.note;
    $('#notad').showModal();
  }

  function toggleFav(id) {
    if (!id || !byId.has(id)) return;
    if (PREFS.has(id)) PREFS.delete(id); else PREFS.add(id);
    store.set(LS.pref, JSON.stringify([...PREFS]));
    const on = PREFS.has(id);
    for (const b of $$(`.fav[data-k="${id}"]`)) {
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      const t = on ? 'Togli dai preferiti' : 'Aggiungi ai preferiti';
      b.title = t; b.setAttribute('aria-label', t);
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

  /* ---------- inizializzazione stato ---------- */
  buildFilters();

  const params = new URLSearchParams(location.search);
  if (params.toString()) {
    applyParams(params);
  } else if (remembering()) {
    const saved = store.get(LS.filtri);
    if (saved) applyParams(new URLSearchParams(saved));
  }
  if (MIEI != null) {
    // se l'URL non dice altro, non forziamo i "miei filtri": si attivano dal bottone
  }
  syncControls();

  // novità: base = ultima visita precedente; poi aggiorniamo l'ora
  const novitaOn = store.get(LS.novita) === '1';
  const prevVisit = parseFloat(store.get(LS.ultima) || '0');
  if (novitaOn && prevVisit > 0) newThreshold = prevVisit;
  if (novitaOn) store.set(LS.ultima, String(Date.now() / 1000));

  // contatore visite locale
  const visits = (parseInt(store.get(LS.visite) || '0', 10) || 0) + 1;
  store.set(LS.visite, String(visits));
  const vtxt = visits === 1 ? '1 volta' : `${visits} volte`;
  if ($('#visite')) $('#visite').textContent = vtxt;
  if ($('#visite2')) $('#visite2').textContent = vtxt;

  // etichette statiche
  const selectedCount = DATA.items.filter(i => !i.scartata).length;
  const hotCount = DATA.items.filter(i => i.hot && !i.scartata).length;
  const scartateCount = DATA.items.filter(i => i.scartata).length;
  const pocCount = DATA.items.filter(i => i.poc && i.poc.available && !i.scartata).length;
  $('#tot').textContent = String(DATA.items.length);
  $('#totSel').textContent = String(selectedCount);
  $('#hotCount').textContent = String(hotCount);
  $('#totSc').textContent = String(scartateCount);
  if ($('#totPoc')) $('#totPoc').textContent = String(pocCount);
  const upd = $('#upd');
  upd.append(' ' + (DATA.generatedLabel || ''));
  $('#foot').innerHTML = `Osservatorio Security — ${DATA.items.length} notizie da ${DATA.sources.length} fonti pubbliche · Ultimo aggiornamento ${esc(DATA.generatedLabel || '')} · Progetto indipendente, non affiliato alle fonti citate.`;

  // contesto nuovo/vecchio visitatore
  const seenBefore = store.get(LS.visto) === '1';
  if (!seenBefore) {
    store.set(LS.visto, '1');
    store.set(LS.letto, DATA.changelogVersion);
  } else if (store.get(LS.letto) !== DATA.changelogVersion) {
    $('#how').classList.add('nuovo');
  }

  render();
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
        toast('Salva prima i filtri attuali nelle impostazioni.');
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

  /* ---------- eventi: schede dinamiche ---------- */
  document.addEventListener('click', e => {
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
  const tlTip = tl.querySelector('.tt');
  tl.addEventListener('mousemove', e => {
    const hit = timelineTick(e);
    if (!hit) return;
    const count = (window.__listItems || []).filter(it => it.date === hit.date).length;
    const label = new Intl.DateTimeFormat('it-IT', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' }).format(dateObj(hit.date));
    tlTip.innerHTML = `${esc(label)}<small>${count} ${count === 1 ? 'notizia' : 'notizie'}</small>`;
    tlTip.hidden = false;
    tlTip.style.top = `${hit.y}px`;
  });
  tl.addEventListener('mouseleave', () => { tlTip.hidden = true; });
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
    if (tl && !tl.hidden) tl.style.height = Math.max(240, Math.min(520, window.innerHeight * 0.52)) + 'px';
  });

  /* ---------- dialoghi: about, impostazioni, chiusura fuori ---------- */
  for (const dlg of $$('dialog')) {
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  }

  for (const t of $$('.tabs button')) {
    t.addEventListener('click', () => openTab(t.getAttribute('aria-controls')));
  }

  function syncSettings() {
    $('#scuro').checked = document.documentElement.dataset.theme !== 'light';
    $('#schede').checked = getBool(LS.schede, true);
    $('#ricorda').checked = getBool(LS.ricorda, true);
    $('#novita').checked = store.get(LS.novita) === '1';
    $('#mieion').hidden = MIEI == null;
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
    $('#mieimsg').textContent = ' salvati ✓';
    setTimeout(() => { $('#mieimsg').textContent = ''; }, 2200);
    syncViewButtons();
    toast('Filtri attuali salvati.');
  });
  $('#toglimiei').addEventListener('click', () => {
    MIEI = null;
    store.del(LS.miei);
    $('#mieion').hidden = true;
    $('#mieimsg').textContent = '';
    if (state.view === 'miei') state.view = 'selezione';
    syncViewButtons();
    toast('Filtri salvati rimossi.');
  });
  $('#viste').addEventListener('click', () => {
    LETTE = new Set(DATA.items.map(i => i.id));
    store.set(LS.lette, JSON.stringify([...LETTE]));
    if (store.get(LS.novita) === '1') store.set(LS.ultima, String(Date.now() / 1000));
    newThreshold = 0;
    render();
    toast('Tutte le notizie sono segnate come viste.');
  });
  $('#azzera').addEventListener('click', () => {
    if (!confirm('Azzerare preferiti, notizie lette e filtri salvati? Le impostazioni restano.')) return;
    PREFS = new Set(); LETTE = new Set(); MIEI = null;
    store.del(LS.pref); store.del(LS.lette); store.del(LS.miei);
    store.del(LS.filtri); store.del(LS.ultima);
    newThreshold = 0;
    syncControls(); syncSettings(); render();
    toast('Preferiti, letti e filtri salvati azzerati.');
  });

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
