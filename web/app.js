/* starcore dashboard。純 HTML/CSS/JS，不需要建置。
 * 資料格式見 docs/DEVELOPMENT.md「網站資料」；介面文字在 i18n.js；推薦程度、來源與標籤的文字來自 data/tags.json。
 * 路由、返回還原、主題、搜尋的做法與 starstrata 相同。 */
'use strict';

/* =====================================================================
 * 設定與語言
 * ===================================================================== */
const DATA_BASE = 'data/';
const SKELETON_DELAY = 150;    // 載入超過這個毫秒數才顯示骨架，避免閃爍
const RECENT_DAYS = 30;        // 「近 30 天新增」：本地日期的今天與前 29 天
const RELATED_MAX = 3;         // 相關文章最多幾篇
const PAGE_SIZE = 24;          // 卡片檢視一開始與每次載入更多時多顯示的篇數；列表檢視加倍
const AUTO_LOAD_BATCHES = 4;   // 捲到底自動載入到這麼多批為止，之後只用按鈕，頁尾才捲得到
const MAX_RESULTS = 8;         // 搜尋下拉最多幾筆
const STATUS_TAGS = new Set(['beta', 'experimental']); // 狀態標籤不拿來算「相關」
const VIEWS = ['cards', 'list'];
const VIEW_KEY = 'starcore-view';
// 檢視方式是個人偏好，存在瀏覽器，不寫進網址
let listView = 'cards';
try { const v = localStorage.getItem(VIEW_KEY); if (VIEWS.includes(v)) listView = v; } catch (e) {}
const pageSize = () => listView === 'list' ? PAGE_SIZE * 2 : PAGE_SIZE;

// 語言由產生器依 site.locale 寫入的 <html lang> 決定
const LOCALE = document.documentElement.lang.toLowerCase().startsWith('en') ? 'en' : 'zh-TW';
const DICT = window.I18N[LOCALE];
const t = (key, vars = {}) => (DICT[key] ?? key).replace(/\{(\w+)\}/g, (_, n) => (vars[n] ?? ''));

function applyStaticText() {
  document.documentElement.lang = t('html.lang');
  document.querySelectorAll('[data-i18n]').forEach(e => { e.textContent = t(e.dataset.i18n); });
  document.querySelectorAll('[data-i18n-aria]').forEach(e => e.setAttribute('aria-label', t(e.dataset.i18nAria)));
  document.querySelectorAll('[data-i18n-placeholder]').forEach(e => e.setAttribute('placeholder', t(e.dataset.i18nPlaceholder)));
}

/* =====================================================================
 * 資料讀取
 * ===================================================================== */
const cache = new Map();

function fetchJSON(path) {
  const url = DATA_BASE + path.split('/').map(encodeURIComponent).join('/') + '.json';
  return fetch(url, { cache: 'no-cache' }).then(r => {
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
  });
}
function getData(path) {
  if (cache.has(path)) return cache.get(path);
  const p = fetchJSON(path);
  cache.set(path, p);
  p.catch(() => cache.delete(path)); // 失敗不快取，重試時重新讀取
  return p;
}
// 每一頁都需要的三份資料
const loadBase = () => Promise.all([getData('meta'), getData('articles'), getData('tags')]);

/* =====================================================================
 * 常數與工具
 * ===================================================================== */
const LANG_COLORS = { Python: 'var(--lang-python)', TypeScript: 'var(--lang-typescript)', JavaScript: 'var(--lang-javascript)', Java: 'var(--lang-java)', Go: 'var(--lang-go)', Rust: 'var(--lang-rust)', Shell: 'var(--lang-shell)', C: 'var(--lang-c)', 'C++': 'var(--lang-cpp)', HTML: 'var(--lang-html)' };
const SORTS = ['new', 'rating', 'stars'];

const $ = (s, r = document) => r.querySelector(s);
const fmt = n => Number(n).toLocaleString('en-US');
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const DAY = 86400000;
const toMs = d => Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10));
// YYYY-MM-DD 距離瀏覽器本地的今天幾天；未來的日期是負數
function daysAgo(d) {
  const now = new Date();
  return (Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - toMs(d)) / DAY;
}
const articleHref = repo => '#/a/' + repo.split('/').map(encodeURIComponent).join('/');
const ghUrl = repo => 'https://github.com/' + repo.split('/').map(encodeURIComponent).join('/');
// base 是 meta.starstrata_url，結尾一定是 /；路由與 starstrata 的 repo 詳細頁一致。
const starstrataUrl = (base, repo) => base + '#/repo/' + repo.split('/').map(encodeURIComponent).join('/');
const sep = () => t('summary.sep');
function fmtTime(iso, tz) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
    .formatToParts(new Date(iso)).map(x => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day} ${p.hour}:${p.minute}`;
}
const langHtml = lang => lang
  ? `<span class="lang"><i class="dot" style="--c:${LANG_COLORS[lang] || 'var(--muted)'}"></i>${esc(lang)}</span>`
  : `<span class="lang">${t('card.noLang')}</span>`;

const ICON = {
  star: '<svg class="icon" width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2.5l2.9 6.2 6.6.7-5 4.5 1.4 6.6L12 17.2l-5.9 3.3 1.4-6.6-5-4.5 6.6-.7z"/></svg>',
  back: '<svg class="icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>',
  x: '<svg class="icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
  tag: '<svg class="icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12V4a1 1 0 0 1 1-1h8l9 9-9 9z"/><circle cx="8" cy="8" r="1.5" fill="currentColor"/></svg>',
  warn: '<svg class="icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17.5v.01"/></svg>',
  github: '<svg class="icon" width="18" height="18" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"/></svg>',
  auto: '<svg class="icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor" stroke="none"/></svg>',
  light: '<svg class="icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
  dark: '<svg class="icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11z"/></svg>'
};

/* ===== 詞彙：推薦程度、來源、標籤（來自 data/tags.json） ===== */
let VOCAB = null;
function setVocab(tags) {
  if (VOCAB) return;
  const en = LOCALE === 'en';
  VOCAB = {
    ratings: tags.ratings.map((r, i) => ({ ...r, rank: i, name: en ? r.label_en : r.label, desc: en ? r.desc_en : r.desc })),
    sources: Object.fromEntries(tags.sources.map(s => [s.key, en ? s.label_en : s.label])),
    tagInfo: Object.fromEntries(tags.categories.flatMap(c => c.tags.map(x => [x.tag, { cat: c.key, desc: en ? x.desc_en : x.desc }]))),
    categories: tags.categories
  };
  VOCAB.rating = Object.fromEntries(VOCAB.ratings.map(r => [r.key, r]));
}
function ratingHtml(key) {
  const r = VOCAB.rating[key];
  if (!r) return '';
  const n = VOCAB.ratings.length;
  const pips = Array.from({ length: n }, (_, i) => `<i class="${i < n - r.rank ? 'on' : ''}"></i>`).join('');
  return `<span class="rating ${esc(key)}" title="${esc(r.desc)}"><span class="pips" aria-hidden="true">${pips}</span><span aria-hidden="true">${esc(r.name)}</span><span class="sr">${esc(t('rating.sr', { label: r.name }))}</span></span>`;
}
const tagTitle = tag => VOCAB.tagInfo[tag]?.desc || '';

/* =====================================================================
 * 路由與歷史紀錄
 * history.state 存 { id, from }；捲動位置、點過的連結、標籤面板開合、已顯示篇數存在 entryStore[id]，
 * 並寫進 sessionStorage，重新整理也能還原。
 * ===================================================================== */
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
const STORE_KEY = 'starcore-entries';
let entryStore = {};
try { entryStore = JSON.parse(sessionStorage.getItem(STORE_KEY) || '{}'); } catch (e) {}
const saveStore = () => { try { sessionStorage.setItem(STORE_KEY, JSON.stringify(entryStore)); } catch (e) {} };
const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const entry = () => (entryStore[history.state?.id] ||= {});
let lastScrollY = 0;
let currentRoute = null;
let prevEntryId = null;

// 列表的篩選寫在網址：#/?tags=react,ai&rating=must&recent=30&archived=1&sort=stars（預設值不寫）
// 不認得的路徑（含沒有 repo 的 #/a/）視為沒有條件的列表，viewList 再把網址改成 #/。
function parseRoute(hash = location.hash) {
  const raw = hash.replace(/^#\/?/, '');
  const qi = raw.indexOf('?');
  const path = (qi < 0 ? raw : raw.slice(0, qi)).replace(/\/+$/, '');
  if (path.startsWith('a/')) {
    let repo;
    try { repo = path.slice(2).split('/').map(decodeURIComponent).join('/'); } catch (e) { repo = path.slice(2); }
    return { name: 'article', repo, hash };
  }
  if (path === 'tags') return { name: 'tags', hash };
  const q = new URLSearchParams(path === '' && qi >= 0 ? raw.slice(qi + 1) : '');
  const tags = (q.get('tags') || '').split(',').map(s => s.trim()).filter(Boolean);
  return {
    name: 'list',
    tags: [...new Set(tags)],
    rating: q.get('rating') || 'all',
    // 只認得這兩個值；其他值視為沒有這個條件，viewList 再把網址改回乾淨的寫法
    recent: q.get('recent') === String(RECENT_DAYS),
    archived: q.get('archived') === '1',
    sort: SORTS.includes(q.get('sort')) ? q.get('sort') : 'new',
    hash
  };
}
function listHash(r) {
  const q = new URLSearchParams();
  if (r.tags.length) q.set('tags', r.tags.join(','));
  if (r.rating !== 'all') q.set('rating', r.rating);
  if (r.recent) q.set('recent', String(RECENT_DAYS));
  if (r.archived) q.set('archived', '1');
  if (r.sort !== 'new') q.set('sort', r.sort);
  const s = q.toString().replace(/%2C/g, ',');
  return '#/' + (s ? '?' + s : '');
}
function routeLabel(r) {
  if (r.name === 'article') return r.title || r.repo;
  if (r.name === 'list') {
    const parts = listConditions(r);
    if (parts.length) return LOCALE === 'en' ? `${t('route.list')} (${parts.join(' · ')})` : `${t('route.list')}（${parts.join('・')}）`;
  }
  return t('route.' + r.name);
}
function listConditions(r) {
  const parts = [];
  if (r.rating !== 'all' && VOCAB && Object.hasOwn(VOCAB.rating, r.rating)) parts.push(VOCAB.rating[r.rating].name);
  if (r.recent) parts.push(t('filter.recent'));
  if (r.archived) parts.push(t('filter.archived'));
  parts.push(...r.tags);
  return parts;
}

/* =====================================================================
 * 共用區塊
 * ===================================================================== */
let META = null;
function renderHeader(meta) {
  $('#hdrInfo').innerHTML = meta.count ? esc(t('hdr.info', { date: '\u0000' })).replace('\u0000', `<time datetime="${esc(meta.latest)}">${esc(meta.latest)}</time>`) : esc(t('hdr.infoEmpty'));
}
function renderTabs(route, meta) {
  const cur = route.name === 'tags' ? 'tags' : 'list';
  $('#tabs').innerHTML = ['list', 'tags'].map(k => {
    const badge = k === 'list' && meta?.count ? `<span class="badge">${fmt(meta.count)}</span>` : '';
    // 文章頁屬於收藏文章分頁：標成選中，但不是這一頁本身，不加 aria-current
    const inArticle = k === cur && route.name === 'article';
    return `<a class="tab${inArticle ? ' is-on' : ''}" href="${k === 'list' ? '#/' : '#/tags'}"${k === cur && !inArticle ? ' aria-current="page"' : ''}>${t('route.' + k)}${badge}</a>`;
  }).join('');
}

/* ===== 卡片 ===== */
function cardHtml(a, route) {
  const sel = new Set(route?.tags || []);
  const m = a.repo_meta || {};
  const flags = [
    m.archived ? `<span class="flag archived" title="${esc(t('flag.archivedTitle'))}">${t('flag.archived')}</span>` : '',
    a.trending ? `<span class="flag trending" title="${esc(t('flag.trendingTitle'))}">${t('flag.trending')}</span>` : ''
  ].join('');
  return `<li><article class="card" data-repo="${esc(a.repo)}">
    <div class="c-top">${ratingHtml(a.rating)}${m.missing ? '' : langHtml(m.language)}${m.stars != null ? `<span class="stars">${ICON.star}<span aria-hidden="true">${fmt(m.stars)}</span><span class="sr">${esc(t('stars.sr', { n: fmt(m.stars) }))}</span></span>` : ''}${flags ? `<span class="flags">${flags}</span>` : ''}</div>
    <h3 class="name"><a href="${articleHref(a.repo)}">${esc(a.title)}</a></h3>
    <div class="repo-name">${esc(a.repo)}</div>
    <p class="sum">${esc(a.summary)}</p>
    <ul class="tags" aria-label="${t('card.tags')}">${a.tags.map(tag => `<li><button type="button" class="tag" data-tag="${esc(tag)}" aria-pressed="${sel.has(tag)}" title="${esc(tagTitle(tag))}"><span aria-hidden="true">#</span>${esc(tag)}<span class="sr">${esc(t('card.filterTag', { tag }))}</span></button></li>`).join('')}</ul>
    <p class="c-foot">${esc(t('card.discovered', { date: '\u0000' })).replace('\u0000', `<span class="mono">${esc(a.discovered)}</span>`)}${esc(sep())}${esc(t('card.source', { src: VOCAB.sources[a.source] || a.source }))}</p>
  </article></li>`;
}

// 列表檢視的一列。標籤只取前 2 個：欄寬放不下更多
function rowHtml(a, route) {
  const sel = new Set(route?.tags || []);
  const m = a.repo_meta || {};
  const flags = [
    m.archived ? `<span class="flag archived" title="${esc(t('flag.archivedTitle'))}">${t('flag.archived')}</span>` : '',
    a.trending ? `<span class="flag trending" title="${esc(t('flag.trendingTitle'))}">${t('flag.trending')}</span>` : ''
  ].join('');
  return `<li><article class="row" data-repo="${esc(a.repo)}">
    <div class="r-rate">${ratingHtml(a.rating)}</div>
    <div class="r-main"><h3 class="name"><a href="${articleHref(a.repo)}">${esc(a.title)}</a></h3><div class="repo-name">${esc(a.repo)}</div>${flags ? `<span class="flags">${flags}</span>` : ''}</div>
    <p class="sum">${esc(a.summary)}</p>
    <ul class="tags" aria-label="${t('card.tags')}">${a.tags.slice(0, 2).map(tag => `<li><button type="button" class="tag" data-tag="${esc(tag)}" aria-pressed="${sel.has(tag)}" title="${esc(tagTitle(tag))}"><span aria-hidden="true">#</span>${esc(tag)}<span class="sr">${esc(t('card.filterTag', { tag }))}</span></button></li>`).join('')}</ul>
    <span class="r-stars">${m.stars != null ? `<span class="stars">${ICON.star}<span aria-hidden="true">${fmt(m.stars)}</span><span class="sr">${esc(t('stars.sr', { n: fmt(m.stars) }))}</span></span>` : ''}</span>
    <span class="r-date"><span aria-hidden="true">${esc(a.discovered)}</span><span class="sr">${esc(t('card.discovered', { date: a.discovered }))}</span></span>
  </article></li>`;
}
const itemHtml = (a, route) => listView === 'list' ? rowHtml(a, route) : cardHtml(a, route);

// pageTitle：狀態佔滿整頁時為 true，標題改用可接收焦點的頁面 h2
function emptyHtml(kind, title, text, action = '', pageTitle = false) {
  // 插圖：error 是錯開的斷層；filter 只有地層；其他在地層上加一截岩芯。
  const G = ['#fde68a', '#fbbf24', '#f59e0b', '#b45309'];
  const art = kind === 'error'
    ? `<path d="M0 50 L58 47 L58 55 L0 58 Z" fill="${G[0]}"/><path d="M0 58 L58 55 L58 63 L0 66 Z" fill="${G[1]}"/><path d="M0 66 L58 63 L58 71 L0 73 Z" fill="${G[2]}"/><path d="M0 73 L58 71 L58 80 L0 80 Z" fill="${G[3]}"/>`
      + `<path d="M62 39 L120 36 L120 44 L62 47 Z" fill="${G[0]}"/><path d="M62 47 L120 44 L120 52 L62 55 Z" fill="${G[1]}"/><path d="M62 55 L120 52 L120 60 L62 63 Z" fill="${G[2]}"/><path d="M62 63 L120 60 L120 80 L62 80 Z" fill="${G[3]}"/>`
      + '<path d="M60 30 L57 52 L63 60 L59 80" stroke="#fef3c7" stroke-width="2" fill="none"/>'
    : `<path d="M0 58 L120 52 L120 80 L0 80 Z" fill="${G[2]}"/><path d="M0 66 L120 62 L120 80 L0 80 Z" fill="${G[3]}"/>`
      + (kind === 'filter' ? '' : `<rect x="44" y="22" width="22" height="9" fill="${G[0]}"/><rect x="44" y="31" width="22" height="9" fill="${G[1]}"/><rect x="44" y="40" width="22" height="9" fill="${G[2]}"/><rect x="44" y="49" width="22" height="9" fill="${G[3]}"/><ellipse cx="55" cy="22" rx="11" ry="3.5" fill="#fef3c7"/>`)
      + '<polygon points="96,10 98.6,17 106,17.4 100.2,22 102.2,29.2 96,25 89.8,29.2 91.8,22 86,17.4 93.4,17" fill="#fbbf24"/>';
  return `<div class="empty" role="status">
    <svg width="120" height="80" viewBox="0 0 120 80" aria-hidden="true"><rect width="120" height="80" rx="10" fill="#0f172a"/>${art}</svg>
    ${pageTitle ? `<h2 tabindex="-1">${title}</h2>` : `<h3>${title}</h3>`}<p>${text}</p>${action}</div>`;
}
const errorHtml = () => emptyHtml('error', t('error.title'), t('error.text'), `<button type="button" class="btn" data-retry>${t('error.retry')}</button>`, true);

/* ===== 載入骨架 ===== */
const skCards = n => `<ol class="grid" aria-hidden="true">${Array.from({ length: n }, () => `<li><div class="card sk-card">
  <span class="sk w50"></span><span class="sk h24 w70"></span><span class="sk w90"></span><span class="sk w70"></span></div></li>`).join('')}</ol>`;
const skRows = n => `<ol class="rows" aria-hidden="true">${'<li><div class="row sk-row"><span class="sk w70"></span><span class="sk w90"></span></div></li>'.repeat(n)}</ol>`;
function skeletonHtml(route) {
  if (route.name === 'article') return `<div class="sk-article" aria-hidden="true"><span class="sk h28 w50"></span><span class="sk w70"></span><span class="sk w90"></span><span class="sk w90"></span><span class="sk w70"></span></div>`;
  const items = route.name === 'list' && listView === 'list' ? skRows(10) : skCards(6);
  return `<div class="kpis" aria-hidden="true">${'<div class="kpi"><span class="sk w50"></span><span class="sk h24 w30"></span></div>'.repeat(4)}</div><div class="sk-gap"></div>${items}`;
}

/* =====================================================================
 * 頁面
 * ===================================================================== */
const hasAll = (a, tags) => tags.every(x => a.tags.includes(x));
const isRecent = a => { const d = daysAgo(a.discovered); return d >= 0 && d < RECENT_DAYS; };
// 標籤以外的條件：推薦程度、近 30 天、已封存
const matchesBase = (a, route) => (route.rating === 'all' || a.rating === route.rating)
  && (!route.recent || isRecent(a)) && (!route.archived || a.repo_meta?.archived === true);
function filterItems(items, route) {
  return items.filter(a => matchesBase(a, route) && hasAll(a, route.tags));
}
function sortItems(items, sort) {
  const byNew = (a, b) => b.discovered.localeCompare(a.discovered) || a.repo.localeCompare(b.repo);
  if (sort === 'rating') return [...items].sort((a, b) => (VOCAB.rating[a.rating]?.rank ?? 9) - (VOCAB.rating[b.rating]?.rank ?? 9) || byNew(a, b));
  if (sort === 'stars') return [...items].sort((a, b) => (b.repo_meta?.stars ?? -1) - (a.repo_meta?.stars ?? -1) || byNew(a, b));
  return [...items].sort(byNew);
}

// 數字是連到對應列表的連結；0 篇時不做成連結
function kpisHtml(meta, items) {
  const list = { tags: [], rating: 'all', recent: false, archived: false, sort: 'new' };
  const value = (n, route, sr) => {
    const text = fmt(n);
    return n ? `<a class="kpi-link" href="${listHash({ ...list, ...route })}">${text}<span class="sr">${sr}</span></a>` : text;
  };
  return `<dl class="kpis" aria-label="${t('kpis.label')}">
    <div class="kpi"><dt>${t('kpi.count')}</dt><dd>${value(meta.count, {}, t('kpi.countLink'))}</dd></div>
    <div class="kpi"><dt>${t('kpi.must')}</dt><dd class="acc">${value(meta.ratings?.must ?? 0, { rating: 'must' }, t('kpi.mustLink'))}</dd></div>
    <div class="kpi"><dt>${t('kpi.recent')}</dt><dd>${value(items.filter(isRecent).length, { recent: true }, t('kpi.recentLink'))}</dd></div>
    <div class="kpi"><dt>${t('kpi.archived')}</dt><dd class="${meta.archived ? 'warn' : ''}">${value(meta.archived, { archived: true }, t('kpi.archivedLink'))}</dd></div>
  </dl>`;
}

function tagPanelHtml(items, route) {
  // 計數：在目前標籤以外的條件與已選標籤之下，再加上這個標籤會剩幾篇
  const base = items.filter(a => matchesBase(a, route));
  const cats = VOCAB.categories.map(c => {
    const chips = c.tags.map(x => {
      const on = route.tags.includes(x.tag);
      const n = base.filter(a => hasAll(a, on ? route.tags : [...route.tags, x.tag])).length;
      return `<button type="button" class="tchip" data-tag="${esc(x.tag)}" aria-pressed="${on}" title="${esc(LOCALE === 'en' ? x.desc_en : x.desc)}"${!on && !n ? ' disabled' : ''}>${esc(x.tag)}<span class="n">${fmt(n)}</span></button>`;
    }).join('');
    return `<div class="tp-cat" role="group" aria-labelledby="tpc-${esc(c.key)}"><h3 id="tpc-${esc(c.key)}">${esc(LOCALE === 'en' ? c.label_en : c.label)}</h3><div class="tp-tags">${chips}</div></div>`;
  }).join('');
  const open = !!entry().tagPanel;
  return `<section class="inset tag-panel" id="tagPanel" aria-label="${t('filter.panel')}"${open ? '' : ' hidden'}>${cats}
    <p class="tp-note">${t('filter.and')}</p>
    <div class="tp-foot"><button type="button" class="btn" data-tagpanel="close">${t('filter.tagsDone')}</button></div></section>`;
}

function filtersHtml(items, route) {
  const ratings = [{ key: 'all', name: t('filter.all') }, ...VOCAB.ratings];
  const seg = ratings.map(r => `<button type="button" data-rating="${esc(r.key)}" aria-pressed="${route.rating === r.key}">${esc(r.name)}</button>`).join('');
  const sorts = SORTS.map(s => `<button type="button" data-sort="${s}" aria-pressed="${route.sort === s}">${t('sort.' + s)}</button>`).join('');
  const views = VIEWS.map(v => `<button type="button" data-view="${v}" aria-pressed="${listView === v}">${t('view.' + v)}</button>`).join('');
  const open = !!entry().tagPanel;
  const condNames = { recent: t('filter.recent'), archived: t('filter.archived') };
  const conds = Object.keys(condNames).filter(k => route[k]).map(k => {
    const name = condNames[k];
    return `<button type="button" class="sel-tag" data-cond="${k}" aria-label="${esc(t('filter.removeCond', { name }))}">${esc(name)}${ICON.x}</button>`;
  }).join('');
  const selected = conds + route.tags.map(tag => `<button type="button" class="sel-tag" data-tag="${esc(tag)}" aria-label="${esc(t('filter.remove', { tag }))}">#${esc(tag)}${ICON.x}</button>`).join('');
  const clear = route.tags.length || route.rating !== 'all' || route.recent || route.archived ? `<button type="button" class="tag-btn" data-clear>${t('filter.clear')}</button>` : '';
  return `<div class="head-foot filters" id="filters">
      <div class="f-group"><span class="f-label" id="fRating">${t('filter.rating')}</span><div class="seg" role="group" aria-labelledby="fRating">${seg}</div></div>
      <div class="f-group"><button type="button" class="tag-btn" data-tagpanel="toggle" aria-expanded="${open}" aria-controls="tagPanel">${ICON.tag}${t('filter.tagsOpen')}${route.tags.length ? `<span class="badge">${route.tags.length}</span>` : ''}</button>
        <div class="selected">${selected}${clear}</div></div>
      <div class="f-right"><div class="f-group"><span class="f-label" id="fView">${t('filter.view')}</span><div class="seg" role="group" aria-labelledby="fView">${views}</div></div>
        <div class="f-group"><span class="f-label" id="fSort">${t('filter.sort')}</span><div class="seg" role="group" aria-labelledby="fSort">${sorts}</div></div></div>
      ${tagPanelHtml(items, route)}
    </div>`;
}

// 篩選列在桌面吸頂，不能包在標題的容器裡；三塊由 CSS 畫成同一張卡。
function headHtml({ title, desc = '', filters = '', tail = '' }) {
  const foot = filters || tail;
  return `<div class="head${foot ? ' has-foot' : ''}"><h2 tabindex="-1">${title}</h2>${desc ? `<p class="head-desc">${desc}</p>` : ''}</div>`
    + (foot ? `${filters}<div class="head-tail">${tail}</div>` : '');
}

const listMoreHtml = (shown, total) => shown < total
  ? `<p class="list-status">${esc(t('list.progress', { shown: fmt(shown), n: fmt(total) }))}</p><button type="button" class="btn" id="moreBtn">${esc(t('list.more', { n: fmt(total - shown) }))}</button>`
  : `<p class="list-status">${esc(t('list.allShown', { n: fmt(total) }))}</p>`;

// 新的項目接在清單後面，不重繪已顯示的項目，鍵盤焦點與捲動位置不受影響。
// 按鈕給螢幕閱讀器與鍵盤使用：瀏覽模式移動閱讀位置時不一定捲動頁面，自動載入不一定會觸發。
let moreIO = null;
let loadMore = null;
function watchMore(more) {
  loadMore = null;
  const list = $('#listItems'), box = $('#listMore');
  if (!list || !box) return;
  loadMore = (n = pageSize()) => {
    const from = list.children.length;
    if (from >= more.items.length) return false;
    const batch = more.items.slice(from, from + n);
    list.insertAdjacentHTML('beforeend', batch.map(a => itemHtml(a, more.route)).join(''));
    const shown = from + batch.length;
    entry().listShown = shown;
    box.innerHTML = listMoreHtml(shown, more.items.length);
    $('#live').textContent = box.querySelector('.list-status').textContent;
    return true;
  };
  if (!('IntersectionObserver' in window)) return;
  const io = new IntersectionObserver(records => {
    if (!records.some(r => r.isIntersecting) || document.activeElement?.id === 'moreBtn') return;
    // 上限以目前的檢視計算：返回還原的篇數可能是另一種檢視的批次，最後一批只補到上限
    const room = pageSize() * AUTO_LOAD_BATCHES - list.children.length;
    if (room <= 0 || !loadMore(Math.min(pageSize(), room))) { io.disconnect(); return; }
    // 接上後按鈕仍在範圍內時不會再觸發，重新觀察以取得新的初始判定
    io.unobserve(box);
    io.observe(box);
  }, { rootMargin: '0px 0px 400px 0px' });
  moreIO = io;
  io.observe(box);
}

async function viewList(route, meta, all) {
  // 網址裡不存在的標籤或推薦程度直接忽略，並把網址改回乾淨的寫法
  route.tags = route.tags.filter(x => Object.hasOwn(VOCAB.tagInfo, x));
  if (route.rating !== 'all' && !Object.hasOwn(VOCAB.rating, route.rating)) route.rating = 'all';
  // 讀取資料期間網址已換成別頁時不改
  if (location.hash === route.hash && listHash(route) !== route.hash) history.replaceState(history.state, '', listHash(route));
  const head = { title: t('list.title'), desc: t('list.desc') };
  if (!all.length) return kpisHtml(meta, all) + headHtml(head) + emptyHtml('quiet', t('empty.zero'), t('empty.zeroText'));
  const list = sortItems(filterItems(all, route), route.sort);
  const cond = listConditions(route);
  const count = esc(t('summary', { cond: cond.length ? cond.join(sep()) + sep() : '', n: '\u0000' }) + t('summary.by.' + route.sort)).replace('\u0000', `<b class="mono">${fmt(list.length)}</b>`);
  const summary = `<p class="head-count summary-line">${count}</p>`;
  // entry().listShown 是返回時要還原的已顯示篇數；0 或沒有值表示一批
  const shown = list.slice(0, entry().listShown || pageSize());
  route.more = { items: list, route };
  const status = list.length > pageSize() ? `<div class="list-more" id="listMore">${listMoreHtml(shown.length, list.length)}</div>` : '';
  const body = list.length
    ? `<ol class="${listView === 'list' ? 'rows' : 'grid'}" id="listItems" aria-label="${t('list.label')}">${shown.map(a => itemHtml(a, route)).join('')}</ol>${status}`
    : emptyHtml('filter', t('empty.none'), t('empty.noneText'), `<button type="button" class="btn" data-clear>${t('filter.clear')}</button>`);
  return kpisHtml(meta, all) + headHtml({ ...head, filters: filtersHtml(all, route), tail: summary }) + body;
}

async function viewTags(route, meta, all, tags) {
  const en = LOCALE === 'en';
  const n = tags.categories.reduce((sum, c) => sum + c.tags.length, 0);
  const count = esc(t('tags.summary', { cats: '\u0000', n: '\u0001' })).replace('\u0000', `<b class="mono">${fmt(tags.categories.length)}</b>`).replace('\u0001', `<b class="mono">${fmt(n)}</b>`);
  return headHtml({ title: t('tags.title'), desc: t('tags.desc'), tail: `<p class="head-count">${count}</p>` })
    + tags.categories.map(c => `<section class="block tag-cat" aria-labelledby="tc-${esc(c.key)}">
      <div class="block-head"><h3 id="tc-${esc(c.key)}">${esc(en ? c.label_en : c.label)}${c.required ? `<small>${t('tags.required')}</small>` : ''}</h3></div>
      <ul class="tag-list">${c.tags.map(x => `<li class="tag-card${x.count ? '' : ' zero'}"><div class="tc-top"><a href="${listHash({ tags: [x.tag], rating: 'all', sort: 'new' })}"><span aria-hidden="true">#</span>${esc(x.tag)}</a>
        <span class="n">${x.count ? esc(t('tags.count', { n: fmt(x.count) })) : t('tags.zero')}</span></div><p>${esc(en ? x.desc_en : x.desc)}</p></li>`).join('')}</ul></section>`).join('');
}

// cls：頁面上的返回按鈕用 back；文章頁固定列裡的那一份用 a-mini-back，兩者行為相同
function backHtml(cls = 'back') {
  const from = history.state?.from;
  if (from) {
    const label = from.label;
    const s = LOCALE === 'en' || /^[A-Za-z0-9#]/.test(label) ? ' ' : '';
    return `<button type="button" class="btn ${cls}" data-back>${ICON.back}<span>${esc(t('article.back', { sep: s, label }))}</span></button>`;
  }
  return `<a class="btn ${cls}" href="#/">${ICON.back}<span>${t('article.toList')}</span></a>`;
}

async function viewArticle(route, meta, all) {
  const a = all.find(x => x.repo.toLowerCase() === route.repo.toLowerCase());
  if (!a) return backHtml() + emptyHtml('quiet', t('article.notFound'), t('article.notFoundText', { name: `<b>${esc(route.repo)}</b>` }), `<a class="btn" href="#/">${t('article.toList')}</a>`, true);
  route.title = a.title;
  const doc = await getData('articles/' + a.repo);
  const m = a.repo_meta || {};
  const tz = meta.timezone || 'Asia/Taipei';
  const ext = (href, text) => `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${text}<span class="sr">${t('newTab')}</span></a>`;
  const info = [
    [t('article.discovered'), `<time class="mono" datetime="${esc(a.discovered)}">${esc(a.discovered)}</time>`],
    [t('article.github'), ext(ghUrl(a.repo), esc(a.repo))],
    a.homepage ? [t('article.homepage'), ext(a.homepage, esc(a.homepage.replace(/^https:\/\//, '').replace(/\/$/, '')))] : null,
    [t('article.source'), a.source_url ? ext(a.source_url, esc(VOCAB.sources[a.source] || a.source)) : esc(VOCAB.sources[a.source] || a.source)],
    a.in_starstrata && meta.starstrata_url ? [t('article.starstrata'), ext(starstrataUrl(meta.starstrata_url, a.repo), t('article.starstrataLink'))] : null
  ].filter(Boolean).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('');
  const unknown = `<span class="unk">${t('article.unknown')}</span>`;
  const repoCard = m.missing
    ? `<section class="panel repo-card" aria-labelledby="rcT"><h3 id="rcT">${t('article.repo')}</h3><p class="rc-missing">${t('article.repoMissing')}</p></section>`
    : `<section class="panel repo-card" aria-labelledby="rcT"><h3 id="rcT">${t('article.repo')}</h3><dl>
        <dt>${t('article.stars')}</dt><dd>${m.stars != null ? fmt(m.stars) : unknown}</dd>
        <dt>${t('article.language')}</dt><dd>${m.language ? esc(m.language) : unknown}</dd>
        <dt>${t('article.license')}</dt><dd>${m.license ? esc(m.license) : unknown}</dd>
        <dt>${t('article.pushed')}</dt><dd class="mono">${m.pushed_at ? esc(m.pushed_at.slice(0, 10)) : unknown}</dd>
        <dt>${t('article.status')}</dt><dd class="${m.archived ? 'warn' : ''}">${m.archived ? t('article.statusArchived') : t('article.statusActive')}</dd></dl>
        ${meta.repo_meta_at ? `<p class="rc-foot">${esc(t('article.repoAt', { time: fmtTime(meta.repo_meta_at, tz) }))}</p>` : ''}
        <a class="btn" href="${esc(ghUrl(a.repo))}" target="_blank" rel="noopener noreferrer">${ICON.github}${t('article.openGithub')}<span class="sr">${t('newTab')}</span></a></section>`;
  const toc = doc.toc.length ? `<nav class="panel toc a-toc" aria-labelledby="tocT"><h3 id="tocT">${t('article.toc')}</h3><ol>${doc.toc.map(x => `<li><a href="#${esc(x.id)}" data-toc="${esc(x.id)}">${esc(x.text)}</a></li>`).join('')}</ol></nav>` : '';
  // 相關文章：共同標籤多的在前，不計狀態標籤
  const key = new Set(a.tags.filter(x => !STATUS_TAGS.has(x)));
  const related = all.filter(x => x !== a).map(x => ({ x, n: x.tags.filter(y => key.has(y)).length })).filter(r => r.n >= 2)
    .sort((p, q) => q.n - p.n || (VOCAB.rating[p.x.rating]?.rank ?? 9) - (VOCAB.rating[q.x.rating]?.rank ?? 9) || q.x.discovered.localeCompare(p.x.discovered)).slice(0, RELATED_MAX).map(r => r.x);
  const flags = [
    m.archived ? `<span class="flag archived" title="${esc(t('flag.archivedTitle'))}">${t('flag.archived')}</span>` : '',
    a.trending ? `<span class="flag trending" title="${esc(t('flag.trendingTitle'))}">${t('flag.trending')}</span>` : ''
  ].join('');
  return `<div class="a-page">${backHtml()}
    <div class="a-mini" hidden><div class="a-mini-in">${backHtml('a-mini-back')}<span class="a-mini-title">${esc(a.title)}</span></div></div>
    <div class="a-layout">
        <header class="card-box a-head">
          <div class="a-head-main">
            <h2 tabindex="-1">${esc(a.title)}</h2>
            <p class="a-sum">${esc(a.summary)}</p>
            <div class="a-badges">${ratingHtml(a.rating)}${flags}</div>
            <ul class="tags a-tags" aria-label="${t('card.tags')}">${a.tags.map(tag => `<li><a class="tag" href="${listHash({ tags: [tag], rating: 'all', sort: 'new' })}" title="${esc(tagTitle(tag))}"><span aria-hidden="true">#</span>${esc(tag)}</a></li>`).join('')}</ul>
            ${m.archived ? `<div class="inset archived-note" role="note">${ICON.warn}<p>${t('article.archivedNote')}</p></div>` : ''}
          </div>
          <dl class="info" aria-label="${t('article.info')}">${info}</dl>
        </header>
        <aside class="a-side">${repoCard}</aside>
        ${toc}
        <div class="card-box md" lang="zh-Hant">${doc.html}</div>
    </div>
    ${related.length ? `<section class="related" aria-labelledby="relT"><div class="block"><div class="block-head"><h3 id="relT">${t('article.related')}</h3><p>${t('related.desc')}</p></div></div><ol class="grid">${related.map(x => cardHtml(x, null)).join('')}</ol></section>` : ''}</div>`;
}

/* ===== 目錄：捲動時標出目前所在的段落 ===== */
let tocObserver = null;
let syncToc = null;
function watchToc() {
  tocObserver?.disconnect();
  syncToc = null;
  const links = [...document.querySelectorAll('[data-toc]')];
  if (!links.length) return;
  const ids = links.map(l => l.dataset.toc);
  const visible = new Map();
  const mark = cur => { if (cur) links.forEach(l => l.setAttribute('aria-current', String(l.dataset.toc === cur))); };
  // 判斷範圍是吸頂列下緣，到其下可見高度的前 40%
  const top = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--sticky-h')) || 80;
  const bottom = Math.round((innerHeight - top) * 0.6);
  // 判斷範圍裡沒有標題時，標已捲過判斷範圍下緣的最後一段；還沒捲到第一段時標第一段
  const passed = () => ids.filter(id => (document.getElementById(id)?.getBoundingClientRect().top ?? Infinity) < innerHeight - bottom).at(-1) ?? ids[0];
  tocObserver = new IntersectionObserver(es => {
    es.forEach(e => visible.set(e.target.id, e.isIntersecting));
    if (!atPageBottom()) mark(ids.find(id => visible.get(id)) ?? passed());
  }, { rootMargin: `-${top}px 0px -${bottom}px 0px` });
  ids.forEach(id => { const h = document.getElementById(id); if (h) tocObserver.observe(h); });
  mark(passed());
  // 捲到頁底時，最後幾段太短，標題到不了判斷範圍：改標標題已進入畫面的最後一段
  syncToc = () => {
    if (!atPageBottom()) return;
    mark(ids.filter(id => (document.getElementById(id)?.getBoundingClientRect().top ?? Infinity) < innerHeight).at(-1));
  };
}
const atPageBottom = () => innerHeight + scrollY >= document.documentElement.scrollHeight - 2;

/* =====================================================================
 * 繪製流程
 * mode：'new' 新頁面（捲到頂、焦點移到標題）｜'restore' 返回（還原捲動與焦點）｜
 *       'update' 同一頁更新（保留捲動）｜'init' 第一次載入
 * ===================================================================== */
let renderToken = 0;
// #live 念過「載入中」：畫完時要接著念「已載入」
let loadingAnnounced = false;
function announceLoading() {
  $('#live').textContent = t('live.loading');
  loadingAnnounced = true;
}
async function render(mode = 'update') {
  const token = ++renderToken;
  const route = parseRoute();
  currentRoute = route;
  moreIO?.disconnect();
  moreIO = null;
  const view = $('#view');
  renderTabs(route, META);

  const skTimer = setTimeout(() => {
    if (token !== renderToken) return;
    view.innerHTML = skeletonHtml(route);
    view.setAttribute('aria-busy', 'true');
    announceLoading();
    afterPaint(mode, route, true);
  }, SKELETON_DELAY);

  try {
    const [meta, articles, tags] = await loadBase();
    if (token !== renderToken) return;
    META = meta;
    setVocab(tags);
    const fn = { list: viewList, tags: viewTags, article: viewArticle }[route.name];
    const html = await fn(route, meta, articles.items, tags);
    if (token !== renderToken) return;
    clearTimeout(skTimer);
    renderHeader(meta);
    renderTabs(route, meta);
    view.innerHTML = html;
    view.removeAttribute('aria-busy');
    if (loadingAnnounced) $('#live').textContent = t('live.loaded');
    loadingAnnounced = false;
    moreIO?.disconnect();
    moreIO = null;
    if (route.more) watchMore(route.more);
  } catch (e) {
    if (token !== renderToken) return;
    clearTimeout(skTimer);
    console.error(e);
    view.innerHTML = (route.name === 'article' ? backHtml() : '') + errorHtml();
    view.removeAttribute('aria-busy');
    $('#live').textContent = t('live.failed');
    loadingAnnounced = false;
  }
  document.title = (route.name === 'article' ? routeLabel(route) : t('route.' + route.name)) + t('title.suffix');
  measureSticky();
  watchToc();
  afterPaint(mode, route, false);
}

function afterPaint(mode, route, isSkeleton) {
  const view = $('#view');
  if (mode === 'restore') {
    if (isSkeleton) return;
    const st = entry();
    window.scrollTo(0, st.scrollY || 0);
    const target = st.focusHref && [...view.querySelectorAll('a[href]')].find(a => a.getAttribute('href') === st.focusHref);
    if (target) target.focus({ preventScroll: true });
    requestAnimationFrame(() => window.scrollTo(0, st.scrollY || 0));
  } else if (mode === 'new') {
    window.scrollTo(0, 0);
    if (!isSkeleton) view.querySelector('h2')?.focus({ preventScroll: true });
  } else if (mode === 'init' && !isSkeleton && entry().scrollY) {
    window.scrollTo(0, entry().scrollY);
  }
}

/* ===== 吸頂高度 ===== */
function measureSticky() {
  const subnav = $('#subnav');
  const subH = getComputedStyle(subnav).position === 'sticky' ? subnav.offsetHeight : 0;
  const filters = $('#filters');
  const desktop = matchMedia('(min-width: 721px)').matches;
  const root = document.documentElement;
  // 文章頁的固定列是 fixed，不佔版面；捲動定位仍要讓出它的高度
  const miniH = $('.a-mini') && desktop ? parseFloat(getComputedStyle(root).getPropertyValue('--mini-h')) : 0;
  const tp = filters?.querySelector('#tagPanel');
  const filterH = filters && desktop ? filters.offsetHeight - (tp && !tp.hidden ? tp.offsetHeight : 0) : 0;
  root.style.setProperty('--tabs-h', subH + 'px');
  root.style.setProperty('--sticky-h', (subH + filterH + miniH + 8) + 'px');
  updateStuck();
}
function updateStuck() {
  // 文章頁：標題捲出畫面之後才顯示固定列
  const mini = $('.a-mini');
  if (mini) mini.hidden = !(matchMedia('(min-width: 721px)').matches && $('.a-head h2').getBoundingClientRect().bottom <= 0);
  const f = $('#filters');
  if (!f) return;
  const top = parseFloat(getComputedStyle(f).top) || 0;
  f.classList.toggle('is-stuck', getComputedStyle(f).position === 'sticky' && f.getBoundingClientRect().top <= top + 0.5 && window.scrollY > 0);
}
window.addEventListener('resize', () => { measureSticky(); watchToc(); });

/* =====================================================================
 * 導覽事件
 * ===================================================================== */
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#/"]');
  if (a && !e.defaultPrevented && !e.metaKey && !e.ctrlKey && !e.shiftKey && e.button === 0) entry().focusHref = a.getAttribute('href');
}, true);

// 頁面內的 #段落 連結（目錄、文章內文）：只捲動到段落，不改變 hash 路由
document.addEventListener('click', e => {
  const a = e.target.closest('#view a[href^="#"]:not([href^="#/"])');
  if (!a) return;
  e.preventDefault();
  let id = a.dataset.toc;
  if (id === undefined) {
    id = a.getAttribute('href').slice(1);
    try { id = decodeURIComponent(id); } catch (err) {}
  }
  const h = document.getElementById(id);
  if (h) { h.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
});
// 跳到主要內容：#main 不是路由，只移動焦點
$('.skip').addEventListener('click', e => { e.preventDefault(); $('#main').focus(); });

let scrollTick = false;
window.addEventListener('scroll', () => {
  lastScrollY = window.scrollY;
  if (!scrollTick) { scrollTick = true; requestAnimationFrame(() => { scrollTick = false; updateStuck(); syncToc?.(); }); }
}, { passive: true });

window.addEventListener('hashchange', e => {
  if (prevEntryId) (entryStore[prevEntryId] ||= {}).scrollY = lastScrollY;
  const prevRoute = parseRoute(new URL(e.oldURL).hash);
  if (currentRoute?.name === 'article' && prevRoute.name === 'article' && currentRoute.title) prevRoute.title = currentRoute.title;
  if (!history.state?.id) {
    history.replaceState({ id: newId(), from: { hash: prevRoute.hash, label: routeLabel(prevRoute) } }, '');
    prevEntryId = history.state.id;
    saveStore();
    render('new');
  } else {
    prevEntryId = history.state.id;
    render('restore');
  }
});
window.addEventListener('pagehide', () => { entry().scrollY = window.scrollY; saveStore(); });
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') { entry().scrollY = window.scrollY; saveStore(); } });

// 列表頁：篩選寫進網址，不新增歷史紀錄；其他頁：開一個新的列表頁。
// focusSel 的元素不在畫面上（例如那張卡片不在第一批）時，焦點改到「選擇標籤」
function updateList(change, focusSel) {
  const r = currentRoute.name === 'list' ? { ...currentRoute, tags: [...currentRoute.tags] } : parseRoute('#/');
  change(r);
  if (currentRoute.name !== 'list') { location.hash = listHash(r); return; }
  entry().listShown = 0;
  scrollToListTop();
  history.replaceState(history.state, '', listHash(r));
  render('update').then(() => ($(focusSel) || $('[data-tagpanel="toggle"]'))?.focus({ preventScroll: true }));
}
// 捲到清單開頭：篩選列停在吸頂的位置。還沒捲過這個位置時不動
function scrollToListTop() {
  const f = $('#filters');
  if (!f) return;
  // 吸頂中的元素量到的是吸頂後的位置，暫時取消吸頂才量得到它在版面上的位置
  f.style.position = 'static';
  const y = f.getBoundingClientRect().top + window.scrollY - (parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--tabs-h')) || 0);
  f.style.position = '';
  if (window.scrollY > y) window.scrollTo(0, y);
}
function setTagPanel(open) {
  entry().tagPanel = open;
  $('#tagPanel').hidden = !open;
  const toggle = $('[data-tagpanel="toggle"]');
  toggle.setAttribute('aria-expanded', String(open));
  if (open) $('#tagPanel .tchip:not(:disabled)')?.focus({ preventScroll: true });
  else toggle.focus({ preventScroll: true });
  measureSticky();
}

document.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b || b.disabled) return;
  if (b.dataset.rating) {
    updateList(r => { r.rating = b.dataset.rating; }, `[data-rating="${CSS.escape(b.dataset.rating)}"]`);
  } else if (b.dataset.sort) {
    updateList(r => { r.sort = b.dataset.sort; }, `[data-sort="${b.dataset.sort}"]`);
  } else if (b.dataset.view) {
    if (b.dataset.view === listView) return;
    listView = b.dataset.view;
    try { localStorage.setItem(VIEW_KEY, listView); } catch (e) {}
    entry().listShown = 0;
    render('update').then(() => { scrollToListTop(); $(`[data-view="${listView}"]`)?.focus({ preventScroll: true }); });
  } else if (b.dataset.tag) {
    const tag = b.dataset.tag, inPanel = !!b.closest('#tagPanel'), item = b.closest('.card, .row');
    updateList(r => { r.tags = r.tags.includes(tag) ? r.tags.filter(x => x !== tag) : [...r.tags, tag]; },
      inPanel ? `#tagPanel [data-tag="${CSS.escape(tag)}"]`
        : item ? `[data-repo="${CSS.escape(item.dataset.repo)}"] [data-tag="${CSS.escape(tag)}"]` : '[data-tagpanel="toggle"]');
  } else if (b.id === 'moreBtn' && loadMore) {
    const first = $('#listItems').children.length;
    loadMore();
    $('#listItems').children[first]?.querySelector('.name a')?.focus();
  } else if (b.dataset.cond) {
    updateList(r => { r[b.dataset.cond] = false; }, '[data-tagpanel="toggle"]');
  } else if (b.hasAttribute('data-clear')) {
    updateList(r => { r.tags = []; r.rating = 'all'; r.recent = false; r.archived = false; }, '[data-rating="all"]');
  } else if (b.dataset.tagpanel) {
    setTagPanel(b.dataset.tagpanel === 'toggle' ? !entry().tagPanel : false);
  } else if (b.hasAttribute('data-back')) {
    history.back();
  } else if (b.hasAttribute('data-retry')) {
    announceLoading();
    render('update').then(() => $('#view h2')?.focus({ preventScroll: true }));
  }
});
// 焦點在標籤面板或篩選列時，Esc 才關閉面板；搜尋框的 Esc 只關搜尋下拉
document.addEventListener('keydown', e => {
  const tp = $('#tagPanel'), el = document.activeElement;
  if (e.key === 'Escape' && tp && !tp.hidden && (tp.contains(el) || $('#filters').contains(el))) setTagPanel(false);
});

/* =====================================================================
 * 主題：跟隨系統 → 淺色 → 深色
 * ===================================================================== */
const THEMES = ['auto', 'light', 'dark'];
let theme = 'auto';
try { const v = localStorage.getItem('starcore-theme'); if (THEMES.includes(v)) theme = v; } catch (e) {}
function applyTheme() {
  if (theme === 'auto') document.documentElement.removeAttribute('data-theme');
  else document.documentElement.setAttribute('data-theme', theme);
  const name = t('theme.' + theme);
  const btn = $('#themeBtn');
  btn.innerHTML = ICON[theme] + `<span class="sr">${esc(t('theme.label', { name }))}</span>`;
  btn.title = t('theme.title', { name });
}
$('#themeBtn').addEventListener('click', () => {
  document.documentElement.classList.add('no-transition');
  requestAnimationFrame(() => requestAnimationFrame(() => document.documentElement.classList.remove('no-transition')));
  theme = THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length];
  try { theme === 'auto' ? localStorage.removeItem('starcore-theme') : localStorage.setItem('starcore-theme', theme); } catch (e) {}
  applyTheme();
  $('#live').textContent = t('theme.label', { name: t('theme.' + theme) });
});

/* =====================================================================
 * 搜尋：比對標題、repo、摘要、標籤與內文；內文在 search.json，搜尋框第一次取得焦點時才下載
 * ===================================================================== */
const q = $('#q'), panel = $('#qPanel'), listEl = $('#qList'), foot = $('#qFoot');
let idxState = 'idle', idxRows = null, results = [], active = -1;
let bodyFailed = false;  // search.json 讀不到：照常搜尋，只是不比對內文
let dismissed = false;   // 下拉選單被 Esc 關閉，輸入或重新聚焦前不自動打開
function loadIndex() {
  if (idxState === 'loading' || idxState === 'ready') return;
  idxState = 'loading';
  // 格式不對的 search.json 也算讀不到；移出快取，重試時才會重新下載
  const body = getData('search').then(s => new Map(s.items.map(x => [x.repo, String(x.text)])))
    .catch(() => { cache.delete('search'); return null; });
  Promise.all([getData('articles'), getData('tags'), body]).then(([d, tags, texts]) => {
    setVocab(tags);
    idxRows = d.items.map(a => {
      const raw = texts?.get(a.repo) || '';
      return { a, raw, title: a.title.toLowerCase(), repo: a.repo.toLowerCase(), sum: a.summary.toLowerCase(), text: raw.toLowerCase() };
    });
    bodyFailed = !texts;
    idxState = 'ready';
  }).catch(() => { idxState = 'error'; }).then(() => {
    // 讀取期間焦點離開或按了 Esc 時，不重新打開下拉選單
    if (document.activeElement === q && !dismissed && q.value.trim()) updateSearch();
  });
}
// 在原字串上不分大小寫地找 term。toLowerCase 會改變部分字元的長度（例如 İ），小寫字串的位置不能拿來切原字串。
const findTerm = (text, term) => new RegExp(term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'iu').exec(text);
function markText(text, term) {
  const m = findTerm(text, term);
  if (!m) return esc(text);
  return esc(text.slice(0, m.index)) + '<mark>' + esc(m[0]) + '</mark>' + esc(text.slice(m.index + m[0].length));
}
function snippet(text, term) {
  const start = Math.max(0, (findTerm(text, term)?.index ?? 0) - 24);
  return (start > 0 ? '…' : '') + markText(text.slice(start, start + 90), term);
}
function openPanel() { panel.hidden = false; q.setAttribute('aria-expanded', 'true'); }
function updateSearch() {
  const raw = q.value.trim(), term = raw.toLowerCase().replace(/^#/, '');
  if (!term) { closeSearch(); return; }
  results = []; active = -1;
  if (idxState !== 'ready') {
    listEl.innerHTML = '';
    foot.innerHTML = idxState === 'error'
      ? `<div class="dd-empty"><span>${t('search.failed')}</span><button type="button" class="btn" id="qRetry">${t('error.retry')}</button></div>`
      : `<div class="dd-empty">${t('search.loading')}</div>`;
    if (idxState === 'idle') loadIndex();
    openPanel(); syncActive();
    return;
  }
  // 排序：標題或 repo 開頭 > 標題或 repo 包含 > 標籤完全相同 > 摘要包含 > 內文包含；同級依推薦程度、再依發現日期
  const scored = [];
  for (const r of idxRows) {
    let score = -1, snip = '';
    if (r.title.startsWith(term) || r.repo.split('/')[1].startsWith(term)) score = 0;
    else if (r.title.includes(term) || r.repo.includes(term)) score = 1;
    else if (r.a.tags.includes(term)) { score = 2; snip = '#' + esc(term); }
    else if (r.sum.includes(term)) { score = 3; snip = snippet(r.a.summary, term); }
    else if (term.length >= 2 && r.text.includes(term)) { score = 4; snip = snippet(r.raw, term); }
    if (score >= 0) scored.push({ r, score, snip });
  }
  scored.sort((x, y) => x.score - y.score || (VOCAB.rating[x.r.a.rating]?.rank ?? 9) - (VOCAB.rating[y.r.a.rating]?.rank ?? 9) || y.r.a.discovered.localeCompare(x.r.a.discovered));
  results = scored.slice(0, MAX_RESULTS);
  active = results.length ? 0 : -1;
  listEl.innerHTML = results.map(({ r, snip }, i) => `<li class="dd-item" role="option" id="opt${i}" aria-selected="${i === active}" data-repo="${esc(r.a.repo)}">
      <span class="dd-name">${markText(r.a.title, term)}</span>${ratingHtml(r.a.rating)}
      <span class="dd-repo">${markText(r.a.repo, term)}</span>${snip ? `<span class="dd-snip">${snip}</span>` : ''}</li>`).join('');
  foot.innerHTML = (!results.length
    ? `<div class="dd-empty">${esc(t('search.none', { q: raw }))}</div>`
    : `<div class="dd-foot">${t('search.count', { n: fmt(scored.length) })}${scored.length > MAX_RESULTS ? t('search.first', { m: MAX_RESULTS }) : ''}${t('search.hint')}</div>`)
    + (bodyFailed ? `<div class="dd-note"><span>${t('search.bodyFailed')}</span><button type="button" class="btn" id="qRetry">${t('error.retry')}</button></div>` : '');
  openPanel(); syncActive();
  $('#live').textContent = results.length ? t('search.live', { n: scored.length }) : t('search.liveNone');
}
function syncActive() {
  listEl.querySelectorAll('.dd-item').forEach((li, i) => li.setAttribute('aria-selected', i === active));
  if (active >= 0) { q.setAttribute('aria-activedescendant', 'opt' + active); $('#opt' + active).scrollIntoView({ block: 'nearest' }); }
  else q.removeAttribute('aria-activedescendant');
}
function closeSearch() { panel.hidden = true; q.setAttribute('aria-expanded', 'false'); q.removeAttribute('aria-activedescendant'); active = -1; }
function openArticle(repo) { closeSearch(); q.value = ''; q.blur(); location.hash = articleHref(repo); }

q.addEventListener('focus', () => { dismissed = false; loadIndex(); if (q.value.trim()) updateSearch(); });
q.addEventListener('input', () => { dismissed = false; updateSearch(); });
q.addEventListener('keydown', e => {
  if (e.key === 'ArrowDown' && results.length) { active = (active + 1) % results.length; syncActive(); e.preventDefault(); }
  else if (e.key === 'ArrowUp' && results.length) { active = (active - 1 + results.length) % results.length; syncActive(); e.preventDefault(); }
  else if (e.key === 'Enter' && active >= 0) { openArticle(results[active].r.a.repo); e.preventDefault(); }
  else if (e.key === 'Escape') { dismissed = true; if (!panel.hidden) closeSearch(); else { q.value = ''; q.blur(); } }
});
panel.addEventListener('mousedown', e => {
  const li = e.target.closest('.dd-item');
  if (li) { e.preventDefault(); openArticle(li.dataset.repo); return; }
  if (e.target.closest('#qRetry')) e.preventDefault(); // 焦點留在搜尋框
});
// 用 click 而不是 mousedown，鍵盤操作按鈕時也會觸發。
panel.addEventListener('click', e => {
  if (e.target.closest('#qRetry')) { idxState = 'idle'; loadIndex(); updateSearch(); q.focus(); }
});
listEl.addEventListener('mousemove', e => { const li = e.target.closest('.dd-item'); if (li) { active = [...listEl.children].indexOf(li); syncActive(); } });
document.addEventListener('mousedown', e => { if (!e.target.closest('.search')) closeSearch(); });
$('.search').addEventListener('focusout', e => { if (!e.currentTarget.contains(e.relatedTarget)) closeSearch(); });
document.addEventListener('keydown', e => {
  if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName) && !document.activeElement.isContentEditable) { e.preventDefault(); q.focus(); }
});

/* =====================================================================
 * 啟動
 * ===================================================================== */
applyStaticText();
applyTheme();
if (!history.state?.id) history.replaceState({ id: newId(), from: null }, '');
prevEntryId = history.state.id;
render('init');
