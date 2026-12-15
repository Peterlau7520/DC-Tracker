// ---------------------------------------------------------------------------
// Where the data comes from. Edit these lines if you move or rename the file.
// ---------------------------------------------------------------------------
const DATA_URL = 'data/dc_tracker.xlsx';
// Optional: read live from Google Sheets instead. Publish each sheet to the web
// as CSV (see README.md) and paste the two links here. Leave them '' to use DATA_URL.
const STATES_CSV_URL = '';
const SITES_CSV_URL = '';
const SETTINGS_CSV_URL = ''; // optional; the "Data as of" date

// ---------------------------------------------------------------------------
// A small stand-in for the dashboard runtime: named calculations over the two
// tables, and drawings that re-render whenever the data changes.
// ---------------------------------------------------------------------------
(function () {
  const TIERS = {
    'statewide pause': 'pause', pause: 'pause',
    'statewide permit conditions': 'conditions', 'permit conditions': 'conditions', conditions: 'conditions',
    'cost rules': 'cost', cost: 'cost',
    'incentive cutbacks': 'incentives', incentives: 'incentives',
    'no statewide restriction': 'none', none: 'none', '': 'none'
  };
  const TIER_LABELS = {pause: 'Statewide pause', conditions: 'Statewide permit conditions', cost: 'Cost rules', incentives: 'Incentive cutbacks', none: 'No statewide restriction'};
  const INCENTIVES = ['Available', 'Trimmed or conditioned', 'Paused', 'Repealed', 'None'];
  const RATINGS = ['Unfriendly', 'Neutral', 'Friendly', 'Not covered'];

  const STATE_COLS = {
    'State': 'state', 'Abbr': 'abbr', 'Statewide action': 'tier_label', 'In force statewide': 'statewide_detail',
    'Tax incentive': 'incentive_status', 'Tax incentive note': 'incentive_note', 'Brownstein rating': 'bhfs_rating',
    'Brownstein moratorium flag': 'bhfs_moratorium', 'Brownstein updated': 'bhfs_updated', 'Brownstein take': 'bhfs_take',
    'Local restrictions': 'local_count', 'Notable local actions': 'local_detail', 'Sources': 'sources'
  };
  const SITE_COLS = {
    'Site': 'site', 'Owner': 'owner', 'Customers': 'customers', 'Project': 'project', 'City': 'city', 'State': 'state',
    'Country': 'country', 'Latitude': 'lat', 'Longitude': 'lon', 'Facility power now (MW)': 'power_now_mw', 'Facility power by end of 2027 (MW)': 'power_2027_mw',
    'Planned facility power (MW)': 'power_planned_mw', 'Planned by': 'planned_by', 'Stage': 'stage', 'Status now': 'status_now',
    'Status at last milestone': 'status_planned', 'Local action scope': 'local_scope', 'Local action note': 'local_note',
    'Local action source': 'local_source', 'Location note': 'location_note'
  };
  // Older workbooks named the facility power columns without "facility"
  const SITE_ALIASES = {'Power now (MW)': 'Facility power now (MW)', 'Power by end of 2027 (MW)': 'Facility power by end of 2027 (MW)', 'Planned power (MW)': 'Planned facility power (MW)'};
  // Optional columns: read when present, no warning when missing
  const SITE_OPT = {
    'IT power now (MW)': 'it_now_mw', 'IT power by end of 2027 (MW)': 'it_2027_mw', 'Planned IT power (MW)': 'it_planned_mw',
    'Reported IT power (MW)': 'rep_it_mw', 'Reported gross power (MW)': 'rep_gross_mw', 'Reported gross power basis': 'rep_basis',
    'Reported power note': 'rep_note', 'Reported power source': 'rep_source'
  };

  const store = {status: 'loading', tables: {}};
  const calcs = {};
  const draws = new Map();
  let cache = new Map();
  let drawErrors = [];

  function get(name) {
    if (name in store.tables) return store.tables[name];
    if (cache.has(name)) return cache.get(name);
    const c = calcs[name];
    if (!c) throw new Error('No data called ' + name);
    const v = c.fn(...c.inputs.map(get));
    cache.set(name, v);
    return v;
  }
  function run(name) {
    const fn = draws.get(name);
    if (!fn) return;
    document.querySelectorAll(`[data-draw="${name}"]`).forEach((el) => {
      try { fn(el); } catch (e) { console.error(`Drawing "${name}" failed`, e); drawErrors.push(name); }
    });
  }
  function runAll() {
    drawErrors = [];
    draws.forEach((fn, name) => run(name));
    if (drawErrors.length) addWarnings([`Part of the page couldn't draw (${[...new Set(drawErrors)].join(', ')}). The browser console has details.`]);
  }

  window.dash = {
    colors: ['var(--dcm-c0)', 'var(--dcm-c1)', 'var(--dcm-c2)'],
    calc(name, spec) { calcs[name] = spec; },
    data(name) {
      if (store.status !== 'ok') return {status: store.status};
      try { return {status: 'ok', data: get(name)}; } catch (e) { console.error(e); return {status: 'error'}; }
    },
    draw(name, fn) { if (fn) draws.set(name, fn); run(name); },
    // Recompute every calculation and redraw, for page state that calculations read (e.g. the owner filter)
    refresh() { cache = new Map(); runAll(); }
  };

  // ---- reading the workbook ----
  const str = (v) => (v === null || v === undefined ? '' : String(v)).trim();
  const num = (v) => {
    if (typeof v === 'number') return v;
    const s = str(v).replace(/[,\s]/g, '');
    return s === '' ? NaN : Number(s);
  };
  function isoDate(v) {
    if (v === '' || v === null || v === undefined) return '';
    if (typeof v === 'number' && window.XLSX) return XLSX.SSF.format('yyyy-mm-dd', v);
    if (v instanceof Date) return v.toISOString().slice(0, 10);
    const s = str(v);
    let m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/);
    if (m) return `${m[1]}-${m[2].padStart(2, '0')}-${m[3].padStart(2, '0')}`;
    m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/); // US m/d/yyyy
    if (m) return `${m[3]}-${m[1].padStart(2, '0')}-${m[2].padStart(2, '0')}`;
    return null; // not a date we understand
  }
  function rename(rows, cols) {
    return rows.map((raw) => {
      const o = {};
      Object.keys(raw).forEach((k) => { const f = cols[String(k).trim()]; if (f) o[f] = raw[k]; });
      return o;
    });
  }
  function missingHeaders(rows, cols, sheet) {
    if (!rows.length) return [];
    const have = new Set(Object.keys(rows[0]).map((k) => String(k).trim()));
    const miss = Object.keys(cols).filter((h) => !have.has(h));
    return miss.length ? [`${sheet} sheet: couldn't find the column${miss.length > 1 ? 's' : ''} ${miss.map((h) => `"${h}"`).join(', ')}. Check the header row.`] : [];
  }

  function cleanStates(rawRows) {
    const warn = missingHeaders(rawRows, STATE_COLS, 'States');
    const known = new Set((window.DCM_US ? window.DCM_US.states : []).map((s) => s.abbr));
    const seen = new Set();
    const out = [];
    rename(rawRows, STATE_COLS).forEach((r, i) => {
      const row = i + 2;
      const abbr = str(r.abbr).toUpperCase();
      const name = str(r.state);
      if (!abbr && !name) return; // blank row
      const where = `States row ${row}${name ? ` (${name})` : ''}`;
      if (!abbr) { warn.push(`${where}: no Abbr, so it's left out.`); return; }
      if (seen.has(abbr)) { warn.push(`${where}: ${abbr} appears twice; the second row is ignored.`); return; }
      seen.add(abbr);
      if (!known.has(abbr)) warn.push(`${where}: "${abbr}" isn't a state code the map knows, so it won't appear on the map.`);
      const label = str(r.tier_label);
      let tier = TIERS[label.toLowerCase()];
      if (!tier) { warn.push(`${where}: Statewide action "${label}" isn't one of the five groups; treated as No statewide restriction.`); tier = 'none'; }
      const inc = str(r.incentive_status);
      if (inc && !INCENTIVES.includes(inc)) warn.push(`${where}: Tax incentive "${inc}" isn't one of ${INCENTIVES.join(', ')}.`);
      const rating = str(r.bhfs_rating) || 'Not covered';
      if (!RATINGS.includes(rating)) warn.push(`${where}: Brownstein rating "${rating}" isn't one of ${RATINGS.join(', ')}.`);
      let local = num(r.local_count);
      if (str(r.local_count) === '') local = 0;
      else if (!Number.isFinite(local)) { warn.push(`${where}: Local restrictions "${str(r.local_count)}" isn't a number; shown as 0.`); local = 0; }
      const updated = isoDate(r.bhfs_updated);
      if (updated === null) warn.push(`${where}: Brownstein updated "${str(r.bhfs_updated)}" isn't a date (use yyyy-mm-dd).`);
      const links = str(r.sources).split(/[\n|]+/).map((s) => s.trim()).filter(Boolean);
      const bad = links.filter((u) => !/^https:\/\//.test(u));
      if (bad.length) warn.push(`${where}: ${bad.length} source${bad.length > 1 ? 's don’t' : ' doesn’t'} start with https:// and won't be linked.`);
      out.push({
        state: name || abbr, abbr, tier, tier_label: TIER_LABELS[tier],
        statewide_detail: str(r.statewide_detail), incentive_status: inc || 'None', incentive_note: str(r.incentive_note),
        bhfs_rating: rating, bhfs_moratorium: str(r.bhfs_moratorium), bhfs_updated: updated || '', bhfs_take: str(r.bhfs_take),
        local_count: Math.round(local), local_detail: str(r.local_detail), sources: links.join('|')
      });
    });
    return {rows: out, warn};
  }

  function cleanSites(rawRows, stateRows) {
    rawRows = rawRows.map((raw) => {
      const o = {};
      Object.keys(raw).forEach((k) => { o[SITE_ALIASES[String(k).trim()] || k] = raw[k]; });
      return o;
    });
    const warn = missingHeaders(rawRows, SITE_COLS, 'AI data centers');
    const opt = rename(rawRows, SITE_OPT);
    const stateCodes = new Set(stateRows.map((s) => s.abbr));
    const seen = new Set();
    const out = [];
    rename(rawRows, SITE_COLS).forEach((r, i) => {
      const x = opt[i];
      const optNum = (v) => { const n = num(v); return Number.isFinite(n) ? n : ''; };
      const row = i + 2;
      const site = str(r.site);
      if (!site) return;
      const where = `AI data centers row ${row} (${site})`;
      if (seen.has(site)) warn.push(`${where}: another row has the same site name; give each site a distinct name.`);
      seen.add(site);
      const country = str(r.country) || 'United States';
      const us = country === 'United States';
      const state = us ? str(r.state).toUpperCase() : str(r.state);
      if (us && !stateCodes.has(state)) warn.push(`${where}: State "${state}" isn't on the States sheet, so the site has no statewide action.`);
      const lat = num(r.lat), lon = num(r.lon);
      const hasXY = Number.isFinite(lat) && Number.isFinite(lon);
      if (us && !hasXY) warn.push(`${where}: Latitude/Longitude missing or not numbers, so it's left off the map.`);
      else if (us && (lat < 17 || lat > 72 || lon > -64 || lon < -180)) warn.push(`${where}: Latitude ${lat}, Longitude ${lon} is outside the US (is the minus sign on Longitude?).`);
      let now = num(r.power_now_mw);
      if (str(r.power_now_mw) === '') now = 0;
      else if (!Number.isFinite(now)) { warn.push(`${where}: Power now "${str(r.power_now_mw)}" isn't a number; counted as 0.`); now = 0; }
      let planned = num(r.power_planned_mw);
      if (str(r.power_planned_mw) === '') planned = now;
      else if (!Number.isFinite(planned)) { warn.push(`${where}: Planned power "${str(r.power_planned_mw)}" isn't a number; treated as built out.`); planned = now; }
      if (planned < now) warn.push(`${where}: Planned power is below Power now; nothing is counted as still to come.`);
      const future = Math.max(0, planned - now);
      let p27 = num(r.power_2027_mw);
      if (str(r.power_2027_mw) === '') p27 = '';
      else if (!Number.isFinite(p27)) { warn.push(`${where}: Power by end of 2027 "${str(r.power_2027_mw)}" isn't a number; using Planned by instead.`); p27 = ''; }
      else if (p27 < now || p27 > Math.max(planned, now)) warn.push(`${where}: Power by end of 2027 should sit between Power now and Planned power; it's been clamped to that range.`);
      const by = isoDate(r.planned_by);
      if (by === null) warn.push(`${where}: Planned by "${str(r.planned_by)}" isn't a date (use yyyy-mm-dd).`);
      else if (future > 0 && !by) warn.push(`${where}: capacity still to come but no Planned by date, so it's missing from the by-year chart.`);
      out.push({
        site, owner: str(r.owner) || 'Not named', customers: str(r.customers) || 'Not named', project: str(r.project),
        city: str(r.city), state, country, lat: hasXY ? lat : '', lon: hasXY ? lon : '',
        power_now_mw: now, power_2027_mw: p27, power_planned_mw: Math.max(planned, now), future_mw: future, planned_by: by || '',
        stage: str(r.stage), status_now: str(r.status_now), status_planned: str(r.status_planned),
        local_scope: str(r.local_scope), local_note: str(r.local_note), local_source: str(r.local_source), location_note: str(r.location_note),
        it_now_mw: optNum(x.it_now_mw), it_2027_mw: optNum(x.it_2027_mw), it_planned_mw: optNum(x.it_planned_mw),
        rep_it_mw: optNum(x.rep_it_mw), rep_gross_mw: optNum(x.rep_gross_mw), rep_basis: str(x.rep_basis), rep_note: str(x.rep_note), rep_source: str(x.rep_source)
      });
    });
    return {rows: out, warn};
  }

  // Company-wide figures an owner has disclosed (optional sheet)
  function cleanCompanies(rows) {
    const out = [], warn = [];
    (rows || []).forEach((r, i) => {
      const owner = str(r.Owner), figure = str(r.Figure);
      if (!owner || !figure) return;
      const mw = num(r.MW);
      if (!Number.isFinite(mw)) { warn.push(`Company figures row ${i + 2} (${owner}): MW "${str(r.MW)}" isn't a number; skipped.`); return; }
      const asOf = isoDate(r['As of']);
      if (asOf === null) warn.push(`Company figures row ${i + 2} (${owner}): As of "${str(r['As of'])}" isn't a date (use yyyy-mm-dd).`);
      out.push({row: i + 2, owner, figure, mw, scope: str(r.Scope), basis: str(r.Basis), as_of: asOf || '', reported: str(r['Reported in']), source: str(r.Source), note: str(r.Note)});
    });
    return {rows: out, warn};
  }

  function readSettings(rows) {
    const s = {};
    rows.forEach((r) => { const k = str(r.Setting); if (k) s[k] = r.Value; });
    return s;
  }

  function sheetRows(wb, name) {
    const key = wb.SheetNames.find((n) => n.trim().toLowerCase() === name.toLowerCase());
    return key ? XLSX.utils.sheet_to_json(wb.Sheets[key], {defval: '', raw: true}) : null;
  }

  function apply(parts, label) {
    const warn = [];
    if (!parts.states) throw new Error('there is no sheet called "States"');
    const st = cleanStates(parts.states);
    warn.push(...st.warn);
    let si = {rows: [], warn: []};
    if (parts.sites) si = cleanSites(parts.sites, st.rows);
    else warn.push('No "AI data centers" sheet found, so the map has no data center circles and the capacity section is empty.');
    warn.push(...si.warn);
    if (!st.rows.length) throw new Error('the States sheet has no rows with an Abbr');
    const co = cleanCompanies(parts.companies);
    warn.push(...co.warn);
    store.tables = {states: st.rows, epoch_sites: si.rows, company_figures: co.rows};
    store.status = 'ok';
    cache = new Map();
    const settings = readSettings(parts.settings || []);
    const asof = isoDate(settings['Data as of']);
    store.tables.data_as_of = [{date: asof || ''}];
    if (asof) {
      const t = d3.utcParse('%Y-%m-%d')(asof);
      document.querySelectorAll('#dcm-asof').forEach((el) => { el.textContent = 'As of ' + d3.utcFormat('%B %-d, %Y')(t); });
    }
    setStatus(`Showing ${label}: ${st.rows.length} states, ${si.rows.length} AI data centers. Loaded ${new Date().toLocaleTimeString([], {hour: 'numeric', minute: '2-digit'})}.`);
    setWarnings(warn);
    runAll();
  }

  // ---- UI around the loader ----
  const $ = (id) => document.getElementById(id);
  function setStatus(text) { $('ld-status').textContent = text; }
  let currentWarnings = [];
  function setWarnings(list) { currentWarnings = list.slice(); renderWarnings(); }
  function addWarnings(list) { currentWarnings = currentWarnings.concat(list); renderWarnings(); }
  function renderWarnings() {
    const box = $('ld-warn');
    const ul = $('ld-warn-list');
    ul.replaceChildren();
    const shown = currentWarnings.slice(0, 40);
    shown.forEach((w) => { const li = document.createElement('li'); li.textContent = w; ul.appendChild(li); });
    if (currentWarnings.length > shown.length) { const li = document.createElement('li'); li.textContent = `…and ${currentWarnings.length - shown.length} more.`; ul.appendChild(li); }
    $('ld-warn-n').textContent = currentWarnings.length === 1 ? '1 thing in the spreadsheet needs a look' : `${currentWarnings.length} things in the spreadsheet need a look`;
    box.hidden = currentWarnings.length === 0;
  }
  function fail(msg) {
    setStatus(msg);
    if (!store.tables.states) { store.status = 'empty'; runAll(); }
  }

  let source = 'url';
  async function loadFromUrl() {
    source = 'url';
    setStatus('Loading…');
    try {
      if (STATES_CSV_URL) {
        const get = async (u) => { const res = await fetch(u, {cache: 'no-store'}); if (!res.ok) throw new Error(`${u} returned ${res.status}`); return res.text(); };
        const csvRows = (text) => { const wb = XLSX.read(text, {type: 'string', raw: true}); return XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], {defval: '', raw: true}); };
        const [a, b, c] = await Promise.all([get(STATES_CSV_URL), SITES_CSV_URL ? get(SITES_CSV_URL) : null, SETTINGS_CSV_URL ? get(SETTINGS_CSV_URL) : null]);
        apply({states: csvRows(a), sites: b ? csvRows(b) : null, settings: c ? csvRows(c) : null}, 'the published Google Sheet');
        return;
      }
      const res = await fetch(DATA_URL, {cache: 'no-store'});
      if (!res.ok) throw new Error(`${DATA_URL} returned ${res.status}`);
      const wb = XLSX.read(new Uint8Array(await res.arrayBuffer()), {type: 'array'});
      apply({states: sheetRows(wb, 'States'), sites: sheetRows(wb, 'AI data centers'), settings: sheetRows(wb, 'Settings'), companies: sheetRows(wb, 'Company figures')}, DATA_URL);
      $('ld-pick').hidden = true;
    } catch (e) {
      console.warn(e);
      const blocked = location.protocol === 'file:' || e instanceof TypeError;
      $('ld-pick').hidden = false;
      $('ld-pick-why').textContent = blocked
        ? `This page couldn't read ${DATA_URL} on its own. Browsers block that when a page is opened straight from your disk. Pick the spreadsheet below or drop it on this box, or open the page through the local server described in README.md.`
        : `Couldn't load the data (${e.message}). Pick the spreadsheet below or drop it on this box.`;
      fail(store.tables.states ? 'Reload failed; still showing the last data loaded.' : 'No data loaded yet.');
    }
  }
  function loadFromFile(file) {
    source = 'file';
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const wb = XLSX.read(new Uint8Array(reader.result), {type: 'array'});
        apply({states: sheetRows(wb, 'States'), sites: sheetRows(wb, 'AI data centers'), settings: sheetRows(wb, 'Settings'), companies: sheetRows(wb, 'Company figures')}, file.name);
        $('ld-pick').hidden = true;
      } catch (e) { fail(`Couldn't read ${file.name}: ${e.message}`); }
    };
    reader.onerror = () => fail(`Couldn't read ${file.name}. If you just saved it, pick it again.`);
    reader.readAsArrayBuffer(file);
  }

  document.addEventListener('DOMContentLoaded', () => {
    $('ld-reload').addEventListener('click', () => {
      if (source === 'file') { $('ld-file').value = ''; $('ld-pick').hidden = false; $('ld-file').click(); } else loadFromUrl();
    });
    $('ld-file').addEventListener('change', (e) => { if (e.target.files[0]) loadFromFile(e.target.files[0]); });
    const pick = $('ld-pick');
    ['dragenter', 'dragover'].forEach((t) => pick.addEventListener(t, (e) => { e.preventDefault(); pick.classList.add('is-drag'); }));
    ['dragleave', 'drop'].forEach((t) => pick.addEventListener(t, (e) => { e.preventDefault(); pick.classList.remove('is-drag'); }));
    pick.addEventListener('drop', (e) => { const f = e.dataTransfer.files[0]; if (f) loadFromFile(f); });
    // Redraw sized charts when the page width changes
    let lastW = document.documentElement.clientWidth, t = null;
    window.addEventListener('resize', () => {
      clearTimeout(t);
      t = setTimeout(() => { const w = document.documentElement.clientWidth; if (w !== lastW) { lastW = w; runAll(); } }, 150);
    });
    runAll();
    loadFromUrl();
  });
})();
