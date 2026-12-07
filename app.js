/* ─────────────────────────────────────────────────────────────────────────
   Global Digital Regulation Dataset — app.js
   ───────────────────────────────────────────────────────────────────────── */

'use strict';

/* ── State ──────────────────────────────────────────────────────────────── */
const state = {
  index:          [],       // [{name, slug, count, regional}]
  hideFlagged:    false,
  confirmedOnly:  false,
  countryCache:   {},       // slug → {country, policies:[…]}
  searchData:     null,     // [{id, country, slug, policy, translated, language, snippet}]
  searchLoaded:   false,
  currentCountry: null,     // slug
  currentPolicy:  null,     // policy object
  searchQuery:    '',
  scopeSlugs:     new Set(), // empty = all countries
};

/* ── DOM refs ────────────────────────────────────────────────────────────── */
const $ = id => document.getElementById(id);
const countryList   = $('country-list');
const regionalList  = $('regional-list');
const regionalLabel = $('regional-label');
const searchInput   = $('search-input');
const scopeWrap     = $('scope-wrap');
const scopeChips    = $('scope-chips');

/* ── Pane manager ────────────────────────────────────────────────────────── */
function showPane(id) {
  document.querySelectorAll('.pane').forEach(p => p.classList.remove('active'));
  document.getElementById(id).classList.add('active');
}

/* ── Methodology page ─────────────────────────────────────────────────── */
async function showMethods(e, anchor = '', page = 'methodology') {
  if (e && e.preventDefault) e.preventDefault();
  const el = $('methods-text');
  if (el.dataset.loaded !== page) {
    try {
      const r = await fetch(page + '.md');
      el.innerHTML = marked.parse(await r.text());
      el.querySelectorAll('h1, h2, h3').forEach(h => { h.id = slugify(h.textContent); });
      el.dataset.loaded = page;
    } catch { el.textContent = 'Could not load this page.'; }
  }
  document.querySelectorAll('#country-list li, #regional-list li, #about-list li, #proposal-list li').forEach(li =>
    li.classList.toggle('active', li.dataset.page === page && (li.dataset.anchor || '') === anchor));
  state.currentCountry = null;
  showPane('pane-methods');
  const target = anchor ? document.getElementById(anchor) : null;
  $('pane-methods').scrollTop = target ? target.offsetTop - 24 : 0;
}
document.querySelectorAll('#about-list li, #proposal-list li').forEach(li =>
  li.addEventListener('click', () => showMethods(null, li.dataset.anchor || '', li.dataset.page)));
$('welcome-methods-link').addEventListener('click', e => showMethods(e));

/* ── Text size (remembered between visits) ─────────────────────────────── */
const FONT_STEPS = [87.5, 100, 112.5, 125, 137.5, 150];   // % of the browser default
let fontStep = FONT_STEPS.indexOf(Number(localStorage.getItem('gdr-font-size')));
if (fontStep < 0) fontStep = 1;
function applyFontSize() {
  document.documentElement.style.fontSize = FONT_STEPS[fontStep] + '%';
  $('font-smaller').disabled = fontStep === 0;
  $('font-larger').disabled  = fontStep === FONT_STEPS.length - 1;
  try { localStorage.setItem('gdr-font-size', FONT_STEPS[fontStep]); } catch {}
}
$('font-smaller').addEventListener('click', () => { if (fontStep > 0) { fontStep--; applyFontSize(); } });
$('font-larger').addEventListener('click',  () => { if (fontStep < FONT_STEPS.length - 1) { fontStep++; applyFontSize(); } });
applyFontSize();

/* ── Confirmed-only filter ──────────────────────────────────────────────── */
$('confirmed-only').addEventListener('change', e => {
  state.confirmedOnly = e.target.checked;
  renderSidebar();
  if (state.currentCountry) loadCountry(state.currentCountry);
  if (typeof runSearch === 'function' && $('search-input').value.trim()) runSearch($('search-input').value);
});

/* ── Brand title → home ─────────────────────────────────────────────────── */
const brandTitle = $('brand-title');
brandTitle.addEventListener('click', goHome);
brandTitle.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') goHome(); });

function goHome() {
  state.currentCountry = null;
  state.currentPolicy  = null;
  searchInput.value    = '';
  state.searchQuery    = '';
  scopeWrap.hidden     = true;
  document.querySelectorAll('#country-list li, #regional-list li')
    .forEach(li => li.classList.remove('active'));
  showPane('pane-welcome');
}

/* ── Fetch helpers ───────────────────────────────────────────────────────── */
async function fetchJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`Failed to fetch ${url}: ${r.status}`);
  return r.json();
}

/* ── Slugify (matches build_site.py) ────────────────────────────────────── */
function slugify(s) {
  return s.toLowerCase()
    .replace(/[^\w\s-]/g, '')
    .replace(/[\s_-]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

/* ── Highlight search term in text ──────────────────────────────────────── */
function highlight(text, query) {
  if (!query || !text) return text || '';
  const esc = query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return text.replace(new RegExp(`(${esc})`, 'gi'), '<mark>$1</mark>');
}

/* ── Status tag HTML ─────────────────────────────────────────────────────── */
function sourceTag(cls) {
  const lab = { registry: 'Official registry', official: 'Official source', blacklist: 'Non-official source', unlisted: 'Unverified source' }[cls];
  return lab ? `<span class="pl-tag src-${cls}" title="Source class (see CLEANING.md)">${lab}</span>` : '';
}

function statusTag(status) {
  const cls = {
    ACTIVE:     'status-active',
    INACTIVE:   'status-inactive',
    INACCURATE: 'status-inaccurate',
  }[status] || '';
  return `<span class="pl-tag ${cls}">${status || '–'}</span>`;
}

/* ── Build sidebar country list ──────────────────────────────────────────── */
function renderSidebar(filter = '') {
  const q = filter.toLowerCase();
  const keep = c => (!q || c.name.toLowerCase().includes(q)) && (!state.confirmedOnly || c.confirmed);
  const countries  = state.index.filter(c => !c.regional && keep(c));
  const regionals  = state.index.filter(c =>  c.regional && keep(c));

  function makeItem(c) {
    const li = document.createElement('li');
    li.dataset.slug = c.slug;
    li.innerHTML = state.confirmedOnly
      ? `<span>${c.name}</span><span class="country-count"><span class="cc-confirmed">${c.confirmed}✓</span></span>`
      : `<span>${c.name}</span><span class="country-count">${c.confirmed ? `<span class="cc-confirmed" title="Confirmed by RAs">${c.confirmed}✓</span> ` : ''}${c.count}</span>`;
    if (c.slug === state.currentCountry) li.classList.add('active');
    li.addEventListener('click', () => loadCountry(c.slug));
    return li;
  }

  countryList.innerHTML = '';
  countries.forEach(c => countryList.appendChild(makeItem(c)));

  regionalList.innerHTML = '';
  regionals.forEach(c => regionalList.appendChild(makeItem(c)));
  regionalLabel.hidden = regionals.length === 0;
}

/* ── Welcome stats ───────────────────────────────────────────────────────── */
function renderWelcome() {
  const total      = state.index.reduce((n, c) => n + c.count, 0);
  const nCountries = state.index.length;
  $('wc-countries').textContent = nCountries;
  $('wc-policies').textContent  = total.toLocaleString();
  $('wm-countries').textContent = nCountries;
  $('wm-policies').textContent  = total.toLocaleString();
  $('wm-confirmed').textContent = state.index.reduce((n, c) => n + (c.confirmed || 0), 0).toLocaleString();

  if (state.searchLoaded) {
    const langs = new Set(state.searchData.map(r => r.language).filter(Boolean));
    $('wm-languages').textContent = langs.size;
  }
}

/* ── Load & display a country ────────────────────────────────────────────── */
async function loadCountry(slug) {
  document.querySelectorAll('#country-list li, #regional-list li').forEach(li => {
    li.classList.toggle('active', li.dataset.slug === slug);
  });

  state.currentCountry = slug;
  state.currentPolicy  = null;

  if (!state.countryCache[slug]) {
    try {
      state.countryCache[slug] = await fetchJSON(`data/countries/${slug}.json`);
    } catch (e) {
      console.error(e);
      return;
    }
  }

  const data = state.countryCache[slug];

  $('country-name').textContent = data.country;
  const langSet = new Set(data.policies.map(p => p.language).filter(Boolean));
  $('cm-count').textContent    = `${data.policies.length} ${data.policies.length === 1 ? 'policy' : 'policies'}`;
  $('cm-lang').textContent     = [...langSet].join(', ') || '—';
  $('btn-back-country').onclick = () => { state.currentCountry = null; showPane('pane-welcome'); };

  const ul = $('policy-list');
  ul.innerHTML = '';
  const hideBox = $('cm-hide-flagged');
  hideBox.checked = state.hideFlagged;
  hideBox.onchange = () => { state.hideFlagged = hideBox.checked; loadCountry(slug); };
  const nFlagged = data.policies.filter(p => (p.review_flags || []).length).length;
  if (nFlagged) $('cm-count').textContent += ` · ${nFlagged} flagged`;
  data.policies.forEach(p => {
    const flags = p.review_flags || [];
    if (state.hideFlagged && flags.length) return;
    if (state.confirmedOnly && !p.confirmed) return;
    const li = document.createElement('li');
    if (!p.confirmed) li.classList.add('unconfirmed');
    const translated = (p.translated && p.translated !== p.policy) ? p.translated : '';
    li.innerHTML = `
      <div class="pl-name">${escHtml(p.policy)}</div>
      ${translated ? `<div class="pl-translated">${escHtml(translated)}</div>` : ''}
      <div class="pl-meta">
        ${p.confirmed ? '<span class="pl-tag tag-confirmed">✓ Confirmed (RA)</span>' : '<span class="pl-tag">Automated search</span>'}
        ${p.language ? `<span class="pl-tag">${escHtml(p.language)}</span>` : ''}
        ${p.url_status ? statusTag(p.url_status) : ''}
        ${sourceTag(p.source_class)}
        ${p.domain ? `<span class="pl-tag">${escHtml(p.domain)}</span>` : ''}
        ${p.source_type === 'pdf'  ? '<span class="pl-tag tag-pdf">PDF</span>'  : ''}
        ${p.source_type === 'docx' ? '<span class="pl-tag tag-pdf">DOCX</span>' : ''}
        ${p.year ? `<span class="pl-tag">${p.year}</span>` : ''}
        ${(p.ra?.content || []).map(t => `<span class="pl-tag tag-code">${escHtml(t)}</span>`).join('')}
        ${flags.map(f => `<span class="pl-tag tag-flag">⚑ ${escHtml(f.replace(/_/g, ' '))}</span>`).join('')}
      </div>`;
    li.addEventListener('click', () => showPolicy(data.country, p));
    ul.appendChild(li);
  });

  showPane('pane-country');
}

/* ── Display a single policy ─────────────────────────────────────────────── */
async function showPolicy(countryName, p) {
  state.currentPolicy = p;

  $('policy-title').textContent        = p.policy;
  $('back-country-name').textContent   = countryName;
  $('pm-country').textContent          = countryName;
  $('pm-language').textContent         = p.language  || '—';
  $('pm-translated').textContent       = (p.translated && p.translated !== p.policy) ? p.translated : '—';
  $('pm-domain').textContent           = p.domain    || '—';
  $('pm-status').innerHTML             = p.confirmed ? '<span class="pl-tag tag-confirmed">✓ Confirmed (RA)</span> ' + (p.url_status ? statusTag(p.url_status) : '') : statusTag(p.url_status);
  renderRaCoding(p);

  const urlEl = $('pm-url');
  urlEl.href        = p.url || '#';
  urlEl.textContent = p.url || '—';

  $('btn-back-policy').onclick = () => showPane('pane-country');

  // ── Download buttons ─────────────────────────────────────────────────────
  const dlPdf = $('btn-download-pdf');
  const dlMd  = $('btn-download-md');

  // PDF button — always visible; greyed out when no embeddable PDF
  if (p.pdf_url) {
    dlPdf.href   = p.pdf_url;
    dlPdf.target = '_blank';
    dlPdf.rel    = 'noopener';
    dlPdf.removeAttribute('aria-disabled');
  } else {
    dlPdf.removeAttribute('href');
    dlPdf.setAttribute('aria-disabled', 'true');
  }

  // MD download — fetch as Blob so browser saves it immediately, never navigates
  if (p.has_text) {
    dlMd.hidden  = false;
    const mdPath = `data/policies/${p.id}.md`;
    const mdName = slugify(p.policy) + '.md';
    dlMd.onclick = async e => {
      e.preventDefault();
      try {
        const res  = await fetch(mdPath);
        const text = await res.text();
        const blob = new Blob([text], { type: 'text/markdown;charset=utf-8' });
        const url  = URL.createObjectURL(blob);
        const a    = Object.assign(document.createElement('a'), { href: url, download: mdName });
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      } catch (err) { console.error('MD download failed', err); }
    };
  } else {
    dlMd.hidden  = true;
    dlMd.onclick = null;
  }

  // ── PDF embed ────────────────────────────────────────────────────────────
  // Embed the PDF directly from its original URL (ACTIVE sources only).
  // Browsers handle PDF MIME type natively; if blocked by the server's
  // X-Frame-Options we surface a fallback "open in new tab" link.
  const pdfWrap    = $('pdf-embed-wrap');
  const pdfEmbed   = $('pdf-embed');
  const pdfOpenLnk = $('pdf-open-link');

  if (p.pdf_url) {
    pdfEmbed.src     = p.pdf_url;
    pdfOpenLnk.href  = p.pdf_url;
    pdfWrap.hidden   = false;
  } else {
    pdfEmbed.src   = '';
    pdfWrap.hidden = true;
  }

  showPane('pane-policy');

  // ── Policy text (markdown) ───────────────────────────────────────────────
  const textEl = $('policy-text');

  // If garbled encoding, show a warning instead of attempting to render
  if (p.garbled) {
    const urlNote = p.url
      ? ` The original document may be readable at <a href="${escHtml(p.url)}" target="_blank" rel="noopener">${escHtml(p.url)}</a>.`
      : '';
    textEl.innerHTML = `<p class="garbled-notice">⚠ This text appears to contain garbled characters, likely due to a legacy font encoding (e.g. Bijoy for Bengali). The extracted text is not readable as plain text.${urlNote}</p>`;
    return;
  }

  if (p.has_text && p.id) {
    textEl.innerHTML = '<p style="color:var(--text-3);font-style:italic">Loading…</p>';
    try {
      const r = await fetch(`data/policies/${p.id}.md`);
      if (r.ok) {
        const md = (await r.text()).replace(/^\uFEFF/, ''); // strip UTF-8 BOM if present
        textEl.innerHTML = marked.parse(md);
      } else {
        throw new Error('not found');
      }
    } catch {
      textEl.innerHTML = noTextNotice(p.url);
    }
  } else {
    textEl.innerHTML = noTextNotice(p.url);
  }
}

function renderRaCoding(p) {
  const el = $('ra-coding');
  const ra = p.ra;
  if (!ra) { el.hidden = true; el.innerHTML = ''; return; }
  const row = (k, v) => v ? `<tr><td class="mt-key">${k}</td><td>${v}</td></tr>` : '';
  const tags = list => (list || []).map(t => `<span class="pl-tag tag-code">${escHtml(t)}</span>`).join(' ');
  const fines = ra.fines === 'Yes' ? 'Yes' + (ra.fines_amount ? ` (${escHtml(ra.fines_amount)})` : '') : escHtml(ra.fines || '');
  el.innerHTML = `
    <h3>RA coding</h3>
    <table class="ra-table"><tbody>
      ${row('Year adopted', escHtml(ra.year || ''))}
      ${row('Adoption date', escHtml(ra.adopt_date || ''))}
      ${row('Entry into force', escHtml(ra.entry_into_force || ''))}
      ${row('Policy number', escHtml(ra.policy_no || ''))}
      ${row('Amends', ra.amend === 'Yes' ? escHtml(ra.name_amend_policy || 'Yes') : '')}
      ${row('Repealed', ra.repealed === 'Yes' ? escHtml(ra.date_repeal || 'Yes') : '')}
      ${row('English version', ra.url_en && ra.url_en.startsWith('http') ? `<a href="${escHtml(ra.url_en)}" target="_blank" rel="noopener">${escHtml(ra.url_en)}</a>` : '')}
      ${row('Legal instrument', tags(ra.instrument))}
      ${row('Content addressed', tags(ra.content))}
      ${row('Enforcement', tags(ra.enforcement))}
      ${row('Fines', fines)}
      ${row('Entity targeted', tags(ra.entity))}
      ${row('Technology targeted', tags(ra.technology))}
    </tbody></table>`;
  el.hidden = false;
}

function noTextNotice(url) {
  const urlNote = url
    ? ` View it at <a href="${escHtml(url)}" target="_blank" rel="noopener">${escHtml(url)}</a>.`
    : '';
  return `<p class="no-text-notice">Full text not available for this policy.${urlNote}</p>`;
}

/* ── Search ──────────────────────────────────────────────────────────────── */
async function ensureSearchLoaded() {
  if (state.searchLoaded) return;
  try {
    state.searchData = await fetchJSON('data/search.json');
    state.searchLoaded = true;
    renderWelcome(); // update language count now that we have data
  } catch (e) {
    console.error('Could not load search index', e);
  }
}

async function runSearch(query) {
  state.searchQuery = query;
  if (!query.trim()) {
    if (state.currentCountry) showPane('pane-country');
    else showPane('pane-welcome');
    scopeWrap.hidden = true;
    return;
  }

  scopeWrap.hidden = false;
  await ensureSearchLoaded();
  if (!state.searchLoaded) return;

  const q   = query.toLowerCase().trim();
  const all = state.scopeSlugs.size === 0;

  const matches = state.searchData.filter(r => {
    if (!all && !state.scopeSlugs.has(r.slug)) return false;
    if (state.confirmedOnly && !r.confirmed) return false;
    return (
      r.policy.toLowerCase().includes(q)    ||
      (r.translated || '').toLowerCase().includes(q) ||
      (r.country  || '').toLowerCase().includes(q)   ||
      (r.snippet  || '').toLowerCase().includes(q)
    );
  });

  // Group by country
  const byCountry = {};
  matches.forEach(r => {
    if (!byCountry[r.country]) byCountry[r.country] = [];
    byCountry[r.country].push(r);
  });

  $('search-query-display').textContent = `"${query}"`;
  $('search-result-count').textContent  =
    `${matches.length} result${matches.length !== 1 ? 's' : ''} in ${Object.keys(byCountry).length} ${Object.keys(byCountry).length !== 1 ? 'countries' : 'country'}`;

  const container = $('search-results');
  container.innerHTML = '';

  if (matches.length === 0) {
    container.innerHTML = '<p class="no-results">No policies found matching your query.</p>';
    showPane('pane-search');
    return;
  }

  Object.entries(byCountry)
    .sort(([a], [b]) => a.localeCompare(b))
    .forEach(([country, items]) => {
      const group = document.createElement('div');
      group.className = 'sr-group';
      group.innerHTML = `<div class="sr-group-name">${escHtml(country)} (${items.length})</div>`;

      items.forEach(r => {
        const translated = (r.translated && r.translated !== r.policy) ? r.translated : '';
        const div = document.createElement('div');
        div.className = 'sr-item' + (r.confirmed ? '' : ' unconfirmed');
        div.innerHTML = `
          <div class="sr-name">${r.confirmed ? '<span class="pl-tag tag-confirmed">✓</span> ' : ''}${highlight(escHtml(r.policy), query)}</div>
          ${translated ? `<div class="sr-translated">${highlight(escHtml(translated), query)}</div>` : ''}
          ${r.snippet ? `<div class="sr-snippet">${highlight(escHtml(r.snippet.replace(/\s+/g,' ')), query)}</div>` : ''}`;

        div.addEventListener('click', async () => {
          const slug = r.slug;
          if (!state.countryCache[slug]) {
            try {
              state.countryCache[slug] = await fetchJSON(`data/countries/${slug}.json`);
            } catch (e) { return; }
          }
          const countryData = state.countryCache[slug];
          const policy = countryData.policies.find(p => p.id === r.id);
          if (policy) {
            state.currentCountry = slug;
            document.querySelectorAll('#country-list li, #regional-list li').forEach(li => {
              li.classList.toggle('active', li.dataset.slug === slug);
            });
            $('country-name').textContent = countryData.country;
            showPolicy(countryData.country, policy);
          }
        });

        group.appendChild(div);
      });

      container.appendChild(group);
    });

  showPane('pane-search');
}

/* ── Search scope chips ──────────────────────────────────────────────────── */
function updateScopeChips() {
  [...scopeChips.querySelectorAll('.chip:not([data-scope="all"])')].forEach(c => c.remove());
  const allChip = scopeChips.querySelector('[data-scope="all"]');

  if (state.scopeSlugs.size === 0) {
    allChip.classList.add('active');
  } else {
    allChip.classList.remove('active');
    state.scopeSlugs.forEach(slug => {
      const name = state.index.find(c => c.slug === slug)?.name || slug;
      const chip = document.createElement('button');
      chip.className = 'chip active';
      chip.dataset.scope = slug;
      chip.innerHTML = `${escHtml(name)} <span class="chip-remove">×</span>`;
      chip.addEventListener('click', () => {
        state.scopeSlugs.delete(slug);
        updateScopeChips();
        runSearch(state.searchQuery);
      });
      scopeChips.appendChild(chip);
    });
  }
}

scopeChips.querySelector('[data-scope="all"]').addEventListener('click', () => {
  state.scopeSlugs.clear();
  updateScopeChips();
  if (state.searchQuery) runSearch(state.searchQuery);
});

/* ── HTML escape ─────────────────────────────────────────────────────────── */
function escHtml(s) {
  if (!s) return '';
  return String(s)
    .replace(/&/g,'&amp;')
    .replace(/</g,'&lt;')
    .replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;');
}

/* ── Search input handler ────────────────────────────────────────────────── */
let searchTimer;
searchInput.addEventListener('input', () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => runSearch(searchInput.value), 220);
});

/* ── Keyboard: Escape to clear search ───────────────────────────────────── */
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && state.searchQuery) {
    searchInput.value = '';
    runSearch('');
  }
});

/* ── Boot ────────────────────────────────────────────────────────────────── */
async function boot() {
  try {
    state.index = await fetchJSON('data/index.json');
  } catch (e) {
    console.error('Failed to load index.json', e);
    return;
  }

  renderSidebar();
  renderWelcome();
  showPane('pane-welcome');

  // Pre-load search index in background for language count
  ensureSearchLoaded();
}

boot();
