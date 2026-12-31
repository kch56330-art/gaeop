/* =====================================================================
   가업지게차 실시간 동기화 게이트웨이 — LiveSync (v1, 2026-12-31 · v48)
   ---------------------------------------------------------------------
   모든 화면(홈 · 매출 · 사업성과 · 수입 · 지출 · 지원서류)은
     · 읽기  → LiveSync.getState() 하나만 읽어 그린다 (페이지별 병합 로직 없음)
     · 쓰기  → LiveSync.submitEdit(...) 하나로만 ✏️ 수정을 보낸다 (단일 큐)
   STATE = 정본 시드(각 화면 HTML에 임베드된 BASE_ROWS·SUEGEUM_ROWS·COST_ROWS·RECEIVABLES / assets/store.js)
           + Apps Script action=live 실시간 피드(스캔 자동판독 OCR · 수금/지출/배차추가 메모 · ✏️ 수정)
           + 이 기기 낙관(localStorage gaeop_edits_v1) 값
   서버가 느리거나 끊겨도 시드(정본)는 절대 깨지지 않는다(fail-safe).

   Apps Script(가업지게차 드라이브 자동저장 v13)가 주는 것:
     action=live&mins=2880 → { ok, now, ocr:[{fid,at,category,ocr}], memos:[{fid,folder,at,cat,title,body,staff}], edits:{k:{…}} }
     action=recent_support  → 지원서류 목록(11열 정보 info · 차량점검 veh)
     action=mark_edit       → ✏️ 수정 저장(edit_marks.json)
   ===================================================================== */
window.LiveSync = (function () {
  var WEBAPP = 'https://script.google.com/macros/s/AKfycbyDet1VqdOmR1R_-Yk6O0vJjzrXyD69w53pR9AjMVjBPe84aEZ-pwaR8mGYTaCjeBfm/exec';
  var TOKEN = 'gaeop-1258-8003';
  var EDITS_LS = 'gaeop_edits_v1';
  var CACHE_MS = 15000;          /* 같은 응답 15초 재사용 */
  var POLL_MS = 20000;           /* 화면이 보이는 동안 20초마다 조용히 확인 */
  var LIVE_MINS = 2880;          /* 최근 48시간 메모까지 */
  var PEOPLE = ['김차현', '권철오', '김영건'];
  var CLIENT_UNIT_PRICES = {"SB공영":80000,"건희건설":80000,"계룡건설산업":80000,"계명전기":80000,"금강호이스트":80000,"금해산업":80000,"네오이앤씨":80000,"넥스로지텍":100000,"다온산업":80000,"대광건영":50000,"대영유리":80000,"대윤기술공영":80000,"더에이알피":150000,"더원종합건설(15)":80000,"덕산피씨":80000,"동산이엔지":80000,"동양아이텔":80000,"동원세라믹":100000,"동화케이팅":80000,"디에스씨대성":80000,"리치하우스":100000,"명인건업":80000,"보노이엔지":100000,"보운건설":80000,"산들조경":80000,"삼보이엔씨":80000,"삼원건설":80000,"서한디앤씨":80000,"서한산업":80000,"선광이엔지":80000,"성원토건":80000,"세광플렌트":100000,"세영이엔지":100000,"스마일테크":80000,"신승에프앤티":80000,"신아산업개발":80000,"신의실업":80000,"에스엘테크":150000,"에스원안전":80000,"에이치와이":80000,"에이치케이":80000,"영이엔씨":80000,"오엔건설":80000,"와이에스테크":80000,"우림수피아":80000,"유광토건":80000,"이화건영":80000,"정원건설":80000,"제나컴퍼니":80000,"지오건설":70000,"지티일렉콘":80000,"진흥설비":80000,"천년건설":80000,"청우개발":70000,"탑이엔씨":80000,"포스코이앤씨":50000,"피티솔루션":80000,"한국지엔피":80000,"현금":80000,"더원종합건설(19)":80000};
  var DEFAULT_RATE = 80000;

  /* ─────────────────────────── 작은 도구 ─────────────────────────── */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function kstNow(offsetMin) {
    var d = new Date(Date.now() + 9 * 3600 * 1000 + (offsetMin || 0) * 60000);
    return d.getUTCFullYear() + '-' + pad2(d.getUTCMonth() + 1) + '-' + pad2(d.getUTCDate()) + ' ' + pad2(d.getUTCHours()) + ':' + pad2(d.getUTCMinutes());
  }
  function hhmmss() {
    var d = new Date(Date.now() + 9 * 3600 * 1000);
    return pad2(d.getUTCHours()) + ':' + pad2(d.getUTCMinutes()) + ':' + pad2(d.getUTCSeconds());
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (m) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m];
    });
  }
  function fmt(n) { return Math.round(Number(n) || 0).toLocaleString('ko-KR'); }
  function clone(o) { return JSON.parse(JSON.stringify(o == null ? null : o)); }
  function normName(s) { return String(s || '').replace(/\s+/g, '').replace(/[()\[\]\-·,./]/g, '').toLowerCase(); }
  function normWork(s) { return String(s || '').replace(/\s+/g, '').replace(/[·,ㆍ.]/g, '').toLowerCase(); }
  function normDate(s) {
    var m = /^(\d{4})[.\-\/](\d{1,2})[.\-\/](\d{1,2})/.exec(String(s || '').trim());
    if (!m) return '';
    return m[1] + '-' + pad2(+m[2]) + '-' + pad2(+m[3]);
  }
  function numOf(v) { if (v === null || v === undefined || v === '') return null; var n = Number(String(v).replace(/,/g, '')); return isNaN(n) ? null : n; }

  /* 같은 배차 건인가 — sales/index.html·dispatch 의 규칙 그대로 */
  function isSameDispatch(a, b) {
    if (String(a.date) !== String(b.date)) return false;
    if (a.worker && b.worker && String(a.worker) !== String(b.worker)) return false;
    var ca = normName(a.client), cb = normName(b.client);
    if (!ca || !cb) return false;
    if (!(ca === cb || ca.indexOf(cb) >= 0 || cb.indexOf(ca) >= 0)) return false;
    var wa = normWork(a.work), wb = normWork(b.work);
    if (!wa || !wb) return false;
    if (wa === wb) return true;
    var sh = Math.min(wa.length, wb.length), lg = Math.max(wa.length, wb.length);
    return sh / lg >= 0.6 && (wa.indexOf(wb) >= 0 || wb.indexOf(wa) >= 0);
  }
  /* OCR 판독값이 이미 배차일보(정본)에 반영돼 있는지 — 작업내용 한두 글자 틀린 것(상차→상하)까지 잡는다 */
  function findReflectedWork(workRows, row) {
    if (!row || !workRows || !workRows.length) return null;
    for (var i = 0; i < workRows.length; i++) {
      var b = workRows[i];
      if (b.live) continue;
      if (isSameDispatch(b, row)) return b;
    }
    for (var j = 0; j < workRows.length; j++) {
      var b2 = workRows[j];
      if (b2.live) continue;
      if (String(b2.date) !== String(row.date)) continue;
      var cb = normName(b2.client), cr = normName(row.client);
      if (!cb || !cr || !(cb === cr || cb.indexOf(cr) >= 0 || cr.indexOf(cb) >= 0)) continue;
      var ba = numOf(b2.amount), ra = numOf(row.amount);
      if (ba === null || ra === null || !ba || ba !== ra) continue;
      var bh = numOf(b2.hours), rh = numOf(row.hours);
      if (bh && rh && bh !== rh) continue;
      return b2;
    }
    return null;
  }

  /* "168만원" "240.000원" "80,000원" "5만 5천원" → 숫자 */
  function parseWon(text) {
    var s = String(text == null ? '' : text);
    var re, m;
    re = /([0-9][0-9,\.]*)\s*만\s*([0-9][0-9,\.]*)?\s*천?\s*원?/g;
    while ((m = re.exec(s))) {
      var n = Number(m[1].replace(/,/g, ''));
      if (!isNaN(n) && n > 0) {
        var add = 0;
        if (m[2]) { var k = Number(m[2].replace(/,/g, '')); if (!isNaN(k)) add = k * 1000; }
        return Math.round(n * 10000 + add);
      }
    }
    re = /([0-9][0-9,\.]*)\s*원/g;
    while ((m = re.exec(s))) {
      var n2 = Number(m[1].replace(/[,\.]/g, ''));
      if (!isNaN(n2) && n2 > 0) return Math.round(n2);
    }
    return null;
  }

  /* ─────────────────────────── 시드(정본) ─────────────────────────── */
  var SEED_KEYS = ['work', 'suegeum', 'cost', 'receivables', 'vehicles', 'support'];
  var SEED = {};            /* 페이지가 등록한 정본(복사본) */
  SEED_KEYS.forEach(function (k) { SEED[k] = []; });
  var SEED_META = null;

  function registerSeed(slices) {
    if (!slices) return;
    SEED_KEYS.forEach(function (k) {
      if (slices[k] && Object.prototype.toString.call(slices[k]) === '[object Array]' && !SEED[k].length) {
        SEED[k] = clone(slices[k]);
      }
    });
    if (slices.meta && !SEED_META) SEED_META = clone(slices.meta);
    STATE = null;
  }

  /* assets/store.js (window.GAEOP_STORE) — 화면에 시드가 없는 조각의 공용 정본 */
  function storeSlice(k) {
    var S = window.GAEOP_STORE;
    if (!S) return [];
    if (k === 'vehicles') return (S.vehicles || []);
    if (k === 'support') return (S.support || []);
    return S[k] || [];
  }

  /* ─────────────────────────── 서버 피드(실시간) ─────────────────────────── */
  var FEED = { ok: false, at: 0, ocr: [], memos: [], edits: {}, support: null, fails: 0 };
  var STATE = null;
  var OPTS = {};
  var LISTENERS = [];
  var waiters = [];
  var fetching = false;
  var LAST_OK = '';
  var STATUS = 'idle';   /* idle | checking | ok | stale | offline */
  var MOCK = null;       /* 테스트: window.GAEOP_LIVE_MOCK = {ocr:[…], memo:[…], edits:{…}} 또는 함수 */
  var DISABLED = false;  /* ?live=off → 서버 조회 없이 정본만 */
  try {
    var qs = new URLSearchParams(location.search);
    if (qs.get('live') === 'off') DISABLED = true;
  } catch (e0) {}

  function jsonp(params, done, timeoutMs) {
    if (window.GAEOP_LIVE_MOCK && typeof window.GAEOP_LIVE_MOCK === 'object') {
      /* 테스트용 모의 피드 — 실제 서버를 부르지 않는다 */
      var mk = window.GAEOP_LIVE_MOCK;
      setTimeout(function () { done({ ok: true, now: kstNow(), ocr: mk.ocr || [], memos: mk.memos || [], edits: mk.edits || {}, items: mk.items || [] }); }, 10);
      return;
    }
    var cbName = 'gaeopLive_' + Math.floor(Math.random() * 1e9);
    var script = document.createElement('script');
    var finished = false;
    var timer = setTimeout(function () { finish(null); }, timeoutMs || 15000);
    function finish(res) {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      try { delete window[cbName]; } catch (e) { window[cbName] = undefined; }
      if (script.parentNode) script.parentNode.removeChild(script);
      if (done) done(res);
    }
    window[cbName] = function (res) { finish(res); };
    script.onerror = function () { finish(null); };
    script.async = true;
    script.src = WEBAPP + '?token=' + encodeURIComponent(TOKEN) + '&cb=' + cbName + '&t=' + Date.now() + params;
    document.head.appendChild(script);
  }

  function flushWaiters() {
    var w = waiters; waiters = [];
    for (var i = 0; i < w.length; i++) { try { w[i](getState()); } catch (e) {} }
  }

  function refresh(force, cb) {
    if (cb) waiters.push(cb);
    if (DISABLED) { flushWaiters(); return; }
    if (fetching) return;
    if (!force && FEED.ok && (Date.now() - FEED.at) < CACHE_MS) { flushWaiters(); return; }
    fetching = true;
    setStatus(FEED.ok ? 'checking' : 'idle');
    var need = 1 + (OPTS.support ? 1 : 0);
    var left = need;
    function oneDone() {
      left -= 1;
      if (left > 0) return;
      fetching = false;
      STATE = null;
      setStatus(FEED.ok ? 'ok' : 'offline');
      updateBar();
      notify();
      flushWaiters();
    }
    jsonp('&action=live&mins=' + LIVE_MINS, function (res) {
      if (res && res.ok) {
        FEED.ok = true; FEED.at = Date.now(); FEED.fails = 0;
        FEED.ocr = res.ocr || []; FEED.memos = res.memos || []; FEED.edits = res.edits || {};
        LAST_OK = hhmmss();
      } else {
        FEED.fails += 1;    /* 실패해도 이전 FEED·정본 시드는 그대로 — fail-safe */
      }
      oneDone();
    }, 15000);
    if (OPTS.support) {
      jsonp('&action=recent_support&max=200', function (res) {
        if (res && res.ok) { FEED.support = res.items || []; FEED.ok = true; FEED.at = Date.now(); LAST_OK = hhmmss(); }
        oneDone();
      }, 15000);
    }
  }

  /* ─────────────────────────── ✏️ 수정 (단일 쓰기 큐) ─────────────────────────── */
  function readLocalEdits() {
    var o = null;
    try { o = JSON.parse(localStorage.getItem(EDITS_LS) || '{}'); } catch (e) { o = null; }
    if (!o || typeof o !== 'object') o = {};
    if (o.edits && typeof o.edits === 'object') o = o.edits;
    return o;
  }
  function writeLocalEdits(edits) { try { localStorage.setItem(EDITS_LS, JSON.stringify(edits)); } catch (e) {} }

  function sendMarkEdit(rec, undo, cb) {
    if (window.GAEOP_LIVE_MOCK) { if (cb) cb({ ok: true, test: true }); return; }
    var q = '&action=mark_edit'
      + '&k=' + encodeURIComponent(rec.k)
      + '&kind=' + encodeURIComponent(rec.kind || '')
      + '&at=' + encodeURIComponent(rec.at || '')
      + '&up=' + encodeURIComponent(rec.up || rec.at || '')
      + '&staff=' + encodeURIComponent(rec.staff || '')
      + '&title=' + encodeURIComponent(rec.title || '')
      + '&fid=' + encodeURIComponent(rec.fid || '')
      + '&fields=' + encodeURIComponent(JSON.stringify(rec.fields || {}))
      + (undo ? '&undo=1' : '');
    jsonp(q, function (res) { if (cb) cb(res); }, 15000);
  }

  /* ✏️ 수정 저장 — 6개 화면 모두 이 함수 하나로만 보낸다.
     kind: 'dispatch' | 'cost' | 'income' | 'work_sheet' | 'receipt' | 'memo' | 'support_doc'
     key : 서버 edit_marks.json 의 열쇠(k) — dispatch:r:r1856 · cost:t:… · income:t:… · work_sheet:f:<fid> … */
  function submitEdit(kind, key, meta, fields, cb) {
    meta = meta || {};
    var now = kstNow();
    var rec = { k: key, kind: kind, at: meta.at || now, up: meta.up || '', staff: meta.staff || '', title: meta.title || '', fid: meta.fid || '', fields: fields || {}, state: 'pending', updated: now, s: 0 };
    var local = readLocalEdits();
    local[key] = rec;
    writeLocalEdits(local);
    STATE = null;
    notify();
    sendMarkEdit(rec, false, function (res) {
      if (res && res.ok) {
        var cur = readLocalEdits();
        if (cur[key] && cur[key].updated === rec.updated) {
          cur[key].s = 1; cur[key].state = res.state || 'pending';
          if (res.ed && res.ed.updated) cur[key].updated = res.ed.updated;
          writeLocalEdits(cur);
          STATE = null;
          notify();
        }
      }
      if (cb) cb(res);
    });
    return rec;
  }
  function cancelEdit(key, cb) {
    var local = readLocalEdits();
    var rec = local[key];
    if (!rec) { if (cb) cb({ ok: true, missing: true }); return; }
    delete local[key];
    writeLocalEdits(local);
    STATE = null;
    notify();
    sendMarkEdit(rec, true, function (res) { if (cb) cb(res); });
  }
  /* records/pending.js(GaeopEdits)의 전송을 이 큐 하나로 넘긴다 — storage 형식이 같아 그대로 호환 */
  function markEditRaw(rec, undo, cb) { sendMarkEdit(rec, undo || false, cb); }

  /* ─────────────────────────── 상태 계산 (유일한 병합) ─────────────────────────── */
  function mergedEdits() {
    var remote = FEED.edits || {};
    var local = readLocalEdits();
    var E = {}, k;
    for (k in remote) if (Object.prototype.hasOwnProperty.call(remote, k)) E[k] = remote[k];
    for (k in local) {
      if (!Object.prototype.hasOwnProperty.call(local, k)) continue;
      var l = local[k]; if (!l || !l.fields) continue;
      var r = E[k];
      if (!r) { E[k] = l; continue; }
      if (l.s === 0) { E[k] = l; continue; }                                  /* 아직 서버에 못 보낸 낙관값 */
      if (l.updated && r.updated && String(l.updated) > String(r.updated)) E[k] = l;
    }
    return E;
  }

  function editsByKind(E) {
    var out = { dispatch: {}, work_sheet: {}, receipt: {}, memo: {}, support_doc: {}, cost: {}, income: {} };
    for (var k in E) {
      if (!Object.prototype.hasOwnProperty.call(E, k)) continue;
      var e = E[k]; if (!e) continue;
      if (e.kind === 'dispatch') { var id = String(e.k || '').replace(/^dispatch:r:/, ''); if (id) out.dispatch[id] = e; }
      else if (e.kind === 'work_sheet' || e.kind === 'receipt' || e.kind === 'memo' || e.kind === 'support_doc') { out[e.kind][k] = e; if (e.fid) out[e.kind]['f:' + e.fid] = e; }
      else if (e.kind === 'cost' || e.kind === 'income') out[e.kind][k] = e;
    }
    return out;
  }

  function split3(newAmt, old) {
    var vals = ['a', 'b', 'c'].map(function (k) { return Number(old[k]) || 0; });
    var tot = vals[0] + vals[1] + vals[2];
    if (tot <= 0) { vals[0] = vals[1] = vals[2] = 1; tot = 3; }
    var raw = vals.map(function (v) { return newAmt * v / tot; });
    var out = raw.map(function (x) { return Math.floor(x); });
    var rem = newAmt - (out[0] + out[1] + out[2]);
    var order = [0, 1, 2].sort(function (i, j) { return (raw[j] - out[j]) - (raw[i] - out[i]); });
    for (var i = 0; i < Math.max(0, rem); i++) out[order[i]] += 1;
    return out;
  }
  function costKey(r) { return 'cost:t:' + r.d + '|' + r.desc + '|' + (r.amt === null || r.amt === undefined ? '' : r.amt); }
  function incomeKey(r) { return 'income:t:' + r.d + '|' + r.co + '|' + r.mon + '|' + r.amt; }

  /* 공급받는자 정보(거래회사_정보.xlsx) 기준 단가 — 날짜 규칙: 청우개발 2026-12-31까지 70,000원, 2027-01-01부터 80,000원 */
  function unitPrice(client, date) {
    var key = normName(client);
    var names = Object.keys(CLIENT_UNIT_PRICES);
    for (var i = 0; i < names.length; i++) {
      var nk = normName(names[i]);
      if (nk === key || (key && (nk.indexOf(key) >= 0 || key.indexOf(nk) >= 0))) {
        var r = CLIENT_UNIT_PRICES[names[i]];
        if (names[i] === '청우개발' && String(date || '') >= '2027-01-01') return 80000;
        return r;
      }
    }
    return DEFAULT_RATE;
  }
  /* 금액 = 시간 × 공급받는자 단가 (작업확인서에 금액이 비어 있거나 거래처·시간을 바꾸면 즉시 다시 계산) */
  function autoAmount(client, hours, date) {
    var h = numOf(hours); if (h === null || !(h > 0) || !client) return null;
    return Math.round(h * unitPrice(client, date));
  }

  /* ── 메모 → 수금/지출/배차추가 ── */
  function parseCollectMemo(m) {
    var folder = String(m.folder || ''), cat = String(m.cat || '');
    if (!(folder === '수금메모' || cat === '수입')) return null;
    var body = String(m.body || ''), title = String(m.title || '').trim();
    var at = String(m.at || ''); var date = at.slice(0, 10);
    var mon = '', amt = null, co = title, by = String(m.staff || ''), note = '', mm;
    if ((mm = /수금일\s*[:：]\s*(\d{4}-\d{2}-\d{2})/.exec(body))) date = mm[1];
    if ((mm = /해당월\s*[:：]\s*([^\n]+)/.exec(body))) mon = mm[1].trim();
    if ((mm = /금액\s*[:：]\s*([^\n]+)/.exec(body))) amt = parseWon(mm[1]);
    if ((mm = /비고\s*[:：]\s*([^\n]*)/.exec(body))) note = mm[1].trim();
    if (/수금\s*$/.test(title)) {
      var tm = /^(.+?)\s+(\d{1,2}월)\s+([\d,]+)\s*원/.exec(title);
      if (tm) { co = tm[1].trim(); if (!mon) mon = tm[2]; if (!amt) amt = numOf(tm[3]); }
    }
    if (!amt) amt = parseWon(body) || parseWon(title);
    if (!amt) return null;
    if (!co || parseWon(co) || /^수입\b/.test(co)) {
      var head = String(body).split('/')[0].replace(/금액\s*[:：].*$/, '').trim();
      if (head) co = head;
    }
    co = co.replace(/\s*[\d,\.]+\s*원.*$/, '').replace(/\s*\d{1,2}월.*$/, '').trim();
    return { date: date, d: date.slice(5), co: co, mon: mon, by: by, amt: amt, note: note };
  }
  function parseExpenseMemo(m) {
    var folder = String(m.folder || ''), cat = String(m.cat || '');
    if (!(folder === '지출메모' || cat === '지출')) return null;
    var body = String(m.body || ''), title = String(m.title || '').trim();
    var at = String(m.at || ''); var date = at.slice(0, 10);
    var desc = title.replace(/^지출추가\s*/, '').trim(), amt = null, person = String(m.staff || ''), note = '', mm;
    if ((mm = /날짜\s*[:：]\s*(\d{4}-\d{2}-\d{2})/.exec(body))) date = mm[1];
    if ((mm = /내용\s*[:：]\s*([^\n]+)/.exec(body))) desc = mm[1].trim();
    if ((mm = /금액\s*[:：]\s*([^\n]+)/.exec(body))) amt = parseWon(mm[1]);
    if ((mm = /지출자\s*[:：]\s*([^\n]+)/.exec(body))) person = mm[1].trim();
    if ((mm = /비고\s*[:：]\s*([^\n]*)/.exec(body))) note = mm[1].trim();
    if (!amt) amt = parseWon(body) || parseWon(title);
    if (!amt) return null;
    return { date: date, d: date.slice(5), desc: desc || '지출', amt: amt, person: person, note: note };
  }
  function parseAddDispatchMemo(m) {
    var folder = String(m.folder || ''), title = String(m.title || ''), body = String(m.body || '');
    if (!(title.indexOf('배차추가_') === 0 || /구분\s*[:：]\s*배차추가/.test(body))) return null;
    function f(name) { var mm = new RegExp(name + '\\s*[:：]\\s*([^\\n]*)').exec(body); return mm ? mm[1].trim() : ''; }
    var date = normDate(f('날짜')) || String(m.at || '').slice(0, 10);
    var client = f('거래회사'), work = f('작업내용'), worker = f('작업자');
    if (!client && !work) return null;
    return {
      date: date, client: client || '미기재', work: work || '-',
      hours: numOf(f('시간')), amount: numOf(f('금액')), worker: worker || '', note: f('비고'), from: 'memo', fid: m.fid
    };
  }

  function applyWorkFields(base, f) {
    var out = base;
    ['date', 'client', 'work', 'worker', 'note'].forEach(function (k) { if (f[k] !== undefined && f[k] !== null && f[k] !== '') out[k] = f[k]; });
    if (f.hours !== undefined) out.hours = numOf(f.hours);
    if (f.amount !== undefined) out.amount = numOf(f.amount);
    return out;
  }

  function computeState() {
    var E = editsByKind(mergedEdits());
    var seed = {
      work: SEED.work.length ? SEED.work : storeSlice('work'),
      suegeum: SEED.suegeum.length ? SEED.suegeum : storeSlice('suegeum'),
      cost: SEED.cost.length ? SEED.cost : storeSlice('cost'),
      receivables: SEED.receivables.length ? SEED.receivables : storeSlice('receivables'),
      vehicles: SEED.vehicles.length ? SEED.vehicles : storeSlice('vehicles')
    };
    var workBase = clone(seed.work);
    var costBase = clone(seed.cost);
    var suegeumBase = clone(seed.suegeum);
    var recvBase = clone(seed.receivables);
    var vehicles = clone(seed.vehicles);
    /* 이 화면이 가진 정본 조각에 해당하는 실시간 항목만 합산한다(매출 화면은 작업일보만, 지출 화면은 비용만 …) */
    var hasWork = seed.work.length > 0, hasCost = seed.cost.length > 0, hasSue = seed.suegeum.length > 0, hasRecv = seed.receivables.length > 0;

    /* 이 화면의 달(정본의 마지막 작업일 기준 · 없으면 2026-12) */
    var month = SEED_META && SEED_META.month ? SEED_META.month : '';
    if (!month) {
      for (var wi = 0; wi < workBase.length; wi++) { var dm = String(workBase[wi].date || '').slice(0, 7); if (dm > month) month = dm; }
      if (!month) month = '2026-12';
    }

    /* ══ 1. 작업일보(work) ══ */
    var work = workBase;
    /* 1-① 작업확인서 OCR(판독됨) → 정본에 없으면 실시간 행, 있으면 그 행의 ✏️ 수정을 덮는다 */
    var ocrWork = hasWork ? (FEED.ocr || []).filter(function (o) { return o && o.category === 'work' && o.ocr; }) : [];
    var liveWorkCount = 0;
    var liveWorkSeen = [];
    for (var oi = 0; oi < ocrWork.length; oi++) {
      var o = ocrWork[oi], oc = o.ocr || {};
      var rawRow = {
        date: normDate(oc.date) || String(o.at || '').slice(0, 10),
        client: oc.client || '', work: oc.work || '',
        hours: numOf(oc.hours), amount: numOf(oc.amount), worker: oc.worker || '',
        note: [oc.note || '', oc.car ? ('차 ' + oc.car) : ''].filter(function (x) { return String(x).trim(); }).join(' · ')
      };
      var wEdit = E.work_sheet[o.fid ? ('f:' + o.fid) : ''] || null;
      var baseHit = findReflectedWork(work, rawRow);
      if (baseHit) {
        if (wEdit && wEdit.fields) {
          applyWorkFields(baseHit, wEdit.fields);
          baseHit.edited = true; baseHit.editState = wEdit.state || 'pending'; baseHit.editSummary = summaryOf(wEdit);
        }
        continue;
      }
      if (String(rawRow.date).slice(0, 7) !== month) continue;   /* 이번 달 표가 아님 — 다음 달 빌드 몫 */
      var row = applyWorkFields(clone(rawRow), wEdit ? wEdit.fields : {});
      if (wEdit && wEdit.fields) { row.edited = true; row.editState = wEdit.state || 'pending'; row.editSummary = summaryOf(wEdit); }
      if (row.amount === null && row.hours && row.client && row.client !== '현금') {
        row.amount = autoAmount(row.client, row.hours, row.date);
        row.amountAuto = true;
      }
      var dup = false;
      for (var lj = 0; lj < liveWorkSeen.length; lj++) { if (isSameDispatch(liveWorkSeen[lj], row)) { dup = true; break; } }
      if (dup) continue;
      liveWorkSeen.push(row);
      row.id = 'live:' + (o.fid || ('ocr' + oi));
      row.live = true; row.fid = o.fid || ''; row.ocrAt = o.at || '';
      work.push(row);
      liveWorkCount += 1;
    }
    /* 1-② ＋ 추가(배차추가) 메모 — 아직 정본에 없는 것만 */
    var memos = FEED.memos || [];
    var memosW = hasWork ? memos : [];
    for (var mi = 0; mi < memosW.length; mi++) {
      var addRow = parseAddDispatchMemo(memosW[mi]);
      if (!addRow) continue;
      if (String(addRow.date).slice(0, 7) !== month) continue;
      if (findReflectedWork(work, addRow)) continue;
      var mEdit = E.memo[memosW[mi].fid ? ('f:' + memosW[mi].fid) : ''] || null;
      if (mEdit && mEdit.fields) { /* 메모 수정은 곧 내용 수정 — 아래에서 다시 읽지 않고 그대로 둔다 */ }
      var d2 = false;
      for (var lk = 0; lk < liveWorkSeen.length; lk++) { if (isSameDispatch(liveWorkSeen[lk], addRow)) { d2 = true; break; } }
      if (d2) continue;
      liveWorkSeen.push(addRow);
      addRow.id = 'live:memo:' + (addRow.fid || mi);
      addRow.live = true;
      work.push(addRow);
      liveWorkCount += 1;
    }
    /* 1-③ 행 단위 ✏️ 수정(dispatch:r:<id>) — 정본·실시간 행 위에 덮는다 */
    for (var di = 0; di < work.length; di++) {
      var wr = work[di];
      var de = E.dispatch[wr.id] || (wr.fid && E.work_sheet['f:' + wr.fid]);
      if (de && de.fields) {
        applyWorkFields(wr, de.fields);
        wr.edited = true; wr.editState = de.state || 'pending'; wr.editSummary = summaryOf(de);
      }
    }
    work.sort(function (a, b) {
      if (a.date !== b.date) return String(a.date) < String(b.date) ? -1 : 1;
      if (!!a.live !== !!b.live) return a.live ? 1 : -1;
      return String(a.id) < String(b.id) ? -1 : (String(a.id) > String(b.id) ? 1 : 0);
    });

    /* ══ 2. 비용(cost) ══ */
    var cost = costBase;
    /* 2-① 행 단위(장부) ✏️ 수정 — kind 'cost', 원문 열쇠 cost:t:d|desc|amt */
    for (var ci = 0; ci < cost.length; ci++) {
      var cr = cost[ci];
      cr._key = costKey(cr);            /* ✏️ 수정 열쇠(원문 기준) — 화면이 이 값으로 수정을 연다 */
      var ce = E.cost[cr._key];
      if (!ce || !ce.fields) continue;
      var cf = ce.fields;
      if (cf.date) cr.d = String(cf.date).slice(5, 10);
      if (cf.desc !== undefined && cf.desc !== null) cr.desc = String(cf.desc);
      if (cf.amount !== undefined) cr.amt = (cf.amount === null || cf.amount === '') ? null : Number(cf.amount);
      if (cf.note !== undefined && cf.note !== null) cr.note = String(cf.note);
      var who = cf.person || (cr.a > 0 ? '김차현' : cr.b > 0 ? '권철오' : cr.c > 0 ? '김영건' : '');
      cr.a = cr.b = cr.c = 0;
      if (who) { var amtC = cr.amt === null ? 0 : Number(cr.amt); if (who === '김차현') cr.a = amtC; else if (who === '권철오') cr.b = amtC; else if (who === '김영건') cr.c = amtC; }
      cr.edited = true; cr.editState = ce.state || 'pending'; cr.editSummary = summaryOf(ce);
    }
    /* 2-② 영수증 OCR(판독됨) */
    var liveCostCount = 0;
    var costCounts = {};
    for (var ck = 0; ck < cost.length; ck++) {
      if (cost[ck].amt === null || cost[ck].amt === undefined) continue;
      var kk = cost[ck].d + '|' + Number(cost[ck].amt);
      costCounts[kk] = (costCounts[kk] || 0) + 1;
    }
    var ocrExp = hasCost ? (FEED.ocr || []).filter(function (o) { return o && o.category === 'expense' && o.ocr && o.source === 'upload'; }) : [];
    for (var ei = 0; ei < ocrExp.length; ei++) {
      var eo = ocrExp[ei], eoOcr = eo.ocr || {};
      var rawC = {
        date: normDate(eoOcr.date) || String(eo.at || '').slice(0, 10),
        merchant: eoOcr.vendor || '', detail: eoOcr.item || '',
        amount: numOf(eoOcr.amount), person: '', note: eoOcr.note || ''
      };
      var rEdit = E.receipt[eo.fid ? ('f:' + eo.fid) : ''] || null;
      var er = rEdit && rEdit.fields ? rEdit.fields : {};
      var rowC = {
        date: er.date || rawC.date, merchant: er.merchant || rawC.merchant, detail: er.detail || rawC.detail,
        amount: (er.amount !== undefined && er.amount !== null && er.amount !== '') ? Number(er.amount) : rawC.amount,
        person: er.person || '', note: er.note || rawC.note
      };
      var rkey = String(rawC.date).slice(5) + '|' + (rawC.amount === null ? '' : Number(rawC.amount));
      if (costCounts[rkey] > 0) {
        /* 이미 정본에 반영됨 — ✏️ 수정이 있으면 그 정본 행에 덮는다 */
        if (rEdit && rEdit.fields) {
          for (var cf2 = 0; cf2 < cost.length; cf2++) {
            if (String(cost[cf2].d) === String(rawC.date).slice(5) && Number(cost[cf2].amt) === Number(rawC.amount) && !cost[cf2]._rEdited) {
              var t2 = cost[cf2];
              if (er.date) t2.d = String(er.date).slice(5, 10);
              t2.desc = ((er.merchant || rawC.merchant) + ' ' + (er.detail || rawC.detail)).trim();
              if (er.amount !== undefined && er.amount !== null && er.amount !== '') t2.amt = Number(er.amount);
              if (er.note !== undefined && er.note !== null) t2.note = er.note;
              var pw = er.person || '';
              if (pw) { t2.a = t2.b = t2.c = 0; var amt3 = Number(t2.amt) || 0; if (pw === '김차현') t2.a = amt3; else if (pw === '권철오') t2.b = amt3; else if (pw === '김영건') t2.c = amt3; }
              t2.edited = true; t2.editState = rEdit.state || 'pending'; t2.editSummary = summaryOf(rEdit); t2._rEdited = true;
              break;
            }
          }
        }
        continue;
      }
      if (String(rowC.date).slice(0, 7) !== month) continue;
      if (rowC.amount === null) continue;
      var person = rowC.person || (PEOPLE.indexOf(String(eo.staff || '')) >= 0 ? eo.staff : '');
      var cRow = { d: String(rowC.date).slice(5), desc: (rowC.merchant + ' ' + rowC.detail).trim() || '영수증', amt: rowC.amount, a: 0, b: 0, c: 0, note: rowC.note || '' };
      if (person === '김차현') cRow.a = cRow.amt; else if (person === '권철오') cRow.b = cRow.amt; else if (person === '김영건') cRow.c = cRow.amt;
      cRow.id = 'live:rcpt:' + (eo.fid || ei); cRow.live = true; cRow.fid = eo.fid || '';
      cRow.ocrAt = eo.at || '';
      if (rEdit && rEdit.fields) { cRow.edited = true; cRow.editState = rEdit.state || 'pending'; cRow.editSummary = summaryOf(rEdit); }
      cost.push(cRow); liveCostCount += 1;
      costCounts[rkey] = (costCounts[rkey] || 0) + 1;
    }
    /* 2-③ 지출메모 → 실시간 비용 행 */
    var costPayCnt = {};
    for (var cp = 0; cp < cost.length; cp++) {
      var p3 = cost[cp].a > 0 ? '김차현' : cost[cp].b > 0 ? '권철오' : cost[cp].c > 0 ? '김영건' : '';
      var kp = cost[cp].d + '|' + (cost[cp].amt === null ? '' : Number(cost[cp].amt)) + '|' + p3;
      costPayCnt[kp] = (costPayCnt[kp] || 0) + 1;
    }
    var memosC = hasCost ? memos : [];
    for (var mmi = 0; mmi < memosC.length; mmi++) {
      var memoE = parseExpenseMemo(memosC[mmi]);
      if (!memoE) continue;
      var mEdit2 = E.memo[memosC[mmi].fid ? ('f:' + memosC[mmi].fid) : ''] || null;
      if (mEdit2 && mEdit2.fields) {
        var f2 = mEdit2.fields;
        if (f2.date) memoE.date = f2.date;
        if (f2.title) memoE.desc = String(f2.title).replace(/^지출추가\s*/, '');
        if (f2.amount !== undefined && f2.amount !== null && f2.amount !== '') memoE.amt = Number(f2.amount);
      }
      memoE.d = String(memoE.date).slice(5);
      var kpm = memoE.d + '|' + memoE.amt + '|' + memoE.person;
      if (costPayCnt[kpm] > 0) { costPayCnt[kpm] -= 1; continue; }   /* 이미 정본에 반영된 메모 */
      if (String(memoE.date).slice(0, 7) !== month) continue;
      var cRow2 = { d: memoE.d, desc: memoE.desc, amt: memoE.amt, a: 0, b: 0, c: 0, note: memoE.note || '지출메모' };
      if (memoE.person === '김차현') cRow2.a = cRow2.amt; else if (memoE.person === '권철오') cRow2.b = cRow2.amt; else if (memoE.person === '김영건') cRow2.c = cRow2.amt;
      cRow2.id = 'live:memo:' + (memosC[mmi].fid || mmi); cRow2.live = true; cRow2.fid = memosC[mmi].fid || '';
      if (mEdit2 && mEdit2.fields) { cRow2.edited = true; cRow2.editState = mEdit2.state || 'pending'; cRow2.editSummary = summaryOf(mEdit2); }
      cost.push(cRow2); liveCostCount += 1;
      costPayCnt[kpm] = 1;
    }
    cost.forEach(function (r) { delete r._rEdited; });
    cost.sort(function (a, b) { if (a.d !== b.d) return a.d < b.d ? -1 : 1; return 0; });

    /* ══ 3. 수금(suegeum) ══ */
    var suegeum = suegeumBase;
    /* 3-① 행 단위 ✏️ 수정 — kind 'income', 원문 열쇠 income:t:d|co|mon|amt */
    for (var si = 0; si < suegeum.length; si++) {
      var sr = suegeum[si];
      sr._key = incomeKey(sr);          /* ✏️ 수정 열쇠(원문 기준) */
      var se = E.income[sr._key];
      if (!se || !se.fields) continue;
      var sf = se.fields;
      if (sf.date) sr.d = String(sf.date).slice(5, 10);
      if (sf.co !== undefined && sf.co !== null) sr.co = String(sf.co);
      if (sf.mon !== undefined && sf.mon !== null) sr.mon = String(sf.mon);
      if (sf.by) sr.by = String(sf.by);
      if (sf.note !== undefined && sf.note !== null) sr.note = String(sf.note);
      if (sf.amount !== undefined && sf.amount !== null && sf.amount !== '') {
        var amtS = Math.round(Number(sf.amount));
        if (amtS !== Number(sr.amt)) { var sp = split3(amtS, sr); sr.amt = amtS; sr.a = sp[0]; sr.b = sp[1]; sr.c = sp[2]; }
      }
      sr.edited = true; sr.editState = se.state || 'pending'; sr.editSummary = summaryOf(se);
    }
    /* 최신 배분 비율(실시간 수금 행의 a:b:c 나눔용) */
    var ratioRow = null;
    for (var ri = suegeum.length - 1; ri >= 0; ri--) { if (Number(suegeum[ri].amt) > 0) { ratioRow = suegeum[ri]; break; } }
    var sCnt = {};
    for (var sc = 0; sc < suegeum.length; sc++) {
      var sk = suegeum[sc].d + '|' + normName(suegeum[sc].co) + '|' + Number(suegeum[sc].amt) + '|' + String(suegeum[sc].by || '');
      sCnt[sk] = (sCnt[sk] || 0) + 1;
    }
    var liveSuegeumCount = 0;
    var liveCollects = [];
    var memosS = hasSue ? memos : [];
    for (var cmi = 0; cmi < memosS.length; cmi++) {
      var col = parseCollectMemo(memosS[cmi]);
      if (!col) continue;
      var mEdit3 = E.memo[memosS[cmi].fid ? ('f:' + memosS[cmi].fid) : ''] || null;
      if (mEdit3 && mEdit3.fields) {
        var f3 = mEdit3.fields;
        if (f3.date) col.date = f3.date;
        if (f3.title) col.co = String(f3.title);
        if (f3.amount !== undefined && f3.amount !== null && f3.amount !== '') col.amt = Number(f3.amount);
        if (f3.body) { var bm = /해당월\s*[:：]\s*([^\n]+)/.exec(String(f3.body)); if (bm) col.mon = bm[1].trim(); }
      }
      col.d = String(col.date).slice(5);
      var kS = col.d + '|' + normName(col.co) + '|' + col.amt + '|' + String(col.by || '');
      if (sCnt[kS] > 0) { sCnt[kS] -= 1; continue; }     /* 이미 정본에 반영된 수금 메모 */
      if (String(col.date).slice(0, 7) !== month) continue;
      var sRow = { d: col.d, co: col.co, mon: col.mon || '', by: col.by || '', amt: col.amt, a: 0, b: 0, c: 0, note: col.note || '' };
      if (ratioRow && Number(ratioRow.amt) > 0) {
        var q = split3(col.amt, { a: Math.round(ratioRow.amt * ratioRow.a / ratioRow.amt), b: Math.round(ratioRow.amt * ratioRow.b / ratioRow.amt), c: Math.round(ratioRow.amt * ratioRow.c / ratioRow.amt) });
        sRow.a = q[0]; sRow.b = q[1]; sRow.c = q[2];
      } else { var q2 = split3(col.amt, {}); sRow.a = q2[0]; sRow.b = q2[1]; sRow.c = q2[2]; }
      sRow.id = 'live:memo:' + (memosS[cmi].fid || cmi); sRow.live = true; sRow.fid = memosS[cmi].fid || '';
      if (mEdit3 && mEdit3.fields) { sRow.edited = true; sRow.editState = mEdit3.state || 'pending'; sRow.editSummary = summaryOf(mEdit3); }
      suegeum.push(sRow); liveSuegeumCount += 1;
      liveCollects.push({ col: col, row: sRow });
      sCnt[kS] = 1;
    }

    /* ══ 4. 미수(receivables) — 실시간 수금만큼 그 자리에서 줄인다 ══ */
    var receivables = recvBase;
    for (var li = 0; hasRecv && li < liveCollects.length; li++) {
      var lc = liveCollects[li].col;
      var cli = null, cn = normName(lc.co);
      for (var rj = 0; rj < receivables.length; rj++) {
        var rn = normName(receivables[rj].name);
        if (rn && cn && (rn === cn || rn.indexOf(cn) >= 0 || cn.indexOf(rn) >= 0)) { cli = receivables[rj]; break; }
      }
      if (!cli) continue;
      var leftAmt = lc.amt;
      var monNum = parseInt(String(lc.mon || '').replace(/[^0-9]/g, ''), 10) || 0;
      var rows = cli.rows || [];
      /* 해당월을 알면 그 달부터, 모르면 오래된 달부터 */
      var order = rows.map(function (r, i) { return { r: r, i: i }; });
      order.sort(function (x, y) { return x.r.m - y.r.m; });
      if (monNum) order.sort(function (x, y) { return (x.r.m === monNum ? 0 : 1) - (y.r.m === monNum ? 0 : 1) || x.r.m - y.r.m; });
      for (var ok = 0; ok < order.length && leftAmt > 0; ok++) {
        var rr = order[ok].r;
        var cut = Math.min(Number(rr.amount) || 0, leftAmt);
        if (cut > 0) { rr.amount = (Number(rr.amount) || 0) - cut; rr.livePaid = (rr.livePaid || 0) + cut; leftAmt -= cut; cli.liveChanged = true; }
      }
      var nt = 0; rows.forEach(function (r) { nt += Number(r.amount) || 0; });
      cli.total = nt;
    }

    /* ══ 5. 지원서류·보유차량 (support.html) ══ */
    var support = null;
    if (FEED.support) {
      support = FEED.support.map(function (it) { return supportView(it, E.support_doc); });
    }
    for (var vi = 0; vi < vehicles.length; vi++) { vehicles[vi] = vehicleView(vehicles[vi], E.support_doc, FEED.support); }

    /* ══ 6. 요약 숫자(홈 카드·상태줄) ══ */
    var wHours = 0, wAmount = 0;
    work.forEach(function (r) { wHours += Number(r.hours) || 0; wAmount += Number(r.amount) || 0; });
    var sTotal = 0; suegeum.forEach(function (r) { sTotal += Number(r.amt) || 0; });
    var cTotal = 0, cCount = 0; cost.forEach(function (r) { var a = Number(r.amt) || 0; cTotal += a; if (a) cCount += 1; });
    var rTotal = 0, rClients = 0, rRows = 0;
    receivables.forEach(function (c) { rTotal += Number(c.total) || 0; if (c.total > 0) rClients += 1; rRows += (c.rows || []).length; });

    return {
      checkedAt: LAST_OK, ok: FEED.ok, month: month, edits: mergedEdits(),
      work: work, cost: cost, suegeum: suegeum, receivables: receivables,
      support: support, vehicles: vehicles,
      stats: {
        workCount: work.length, workHours: Math.round(wHours * 10) / 10, workAmount: wAmount, liveWork: liveWorkCount,
        suegeumCount: suegeum.length, suegeumTotal: sTotal, liveSuegeum: liveSuegeumCount,
        costCount: cost.length, costTotal: cTotal, costPaid: cCount, liveCost: liveCostCount,
        receivableTotal: rTotal, receivableClients: rClients, receivableRows: rRows,
        liveTotal: liveWorkCount + liveSuegeumCount + liveCostCount
      }
    };

  }

  function summaryOf(e) {
    if (!e || !e.fields) return '';
    var f = e.fields, p = [];
    if (e.kind === 'work_sheet' || e.kind === 'dispatch') {
      if (f.date) p.push(String(f.date).slice(5).replace('-', '/'));
      if (f.client) p.push(f.client);
      if (f.hours) p.push(f.hours + '시간');
      if (f.amount) p.push(fmt(f.amount) + '원');
      if (f.worker) p.push(f.worker);
    } else if (e.kind === 'receipt') {
      if (f.merchant) p.push(f.merchant);
      if (f.amount) p.push(fmt(f.amount) + '원');
      if (f.person) p.push(f.person);
    } else if (e.kind === 'cost' || e.kind === 'income' || e.kind === 'memo') {
      if (f.title || f.desc) p.push(f.title || f.desc);
      if (f.amount) p.push(fmt(f.amount) + '원');
    } else if (e.kind === 'support_doc') {
      if (f.gubun) p.push(f.gubun);
      if (f.subtype) p.push(f.subtype);
      if (f.bizName) p.push(f.bizName);
      if (f.expiry) p.push('예정 ' + f.expiry);
      if (f.oil) p.push(f.oil);
    }
    return p.join(' · ');
  }

  /* 지원서류 한 건의 표시값 — 정본(info·veh) 위에 ✏️ 수정값(support_doc:f:<fid>)을 덮는다 */
  function supportView(it, supEdits) {
    var info = it.info || {}, veh = it.veh || {};
    var base = {
      subtype: it.subtype || '', gubun: info.gubun || '', bizName: info.bizName || '', bizNo: info.bizNo || '',
      ceo: info.ceo || '', addr: info.addr || '', bizType: info.bizType || '', item: info.item || '',
      licenseNo: info.licenseNo || '', issue: info.issue || '', expiry: info.expiry || veh['다음예정'] || '',
      oil: veh['오일종류'] || info.oil || '', email: info.email || '',
      contactTel: info.contactTel || info.tel || '', officeTel: info.officeTel || '',
      note: (info.note && String(info.note).trim()) ? String(info.note).trim() : (it.note || ''),
      edited: false, editState: '', editSummary: ''
    };
    var e = (it.fid && supEdits['f:' + it.fid]) || null;
    if (e && e.fields) {
      var f = e.fields;
      ['subtype', 'gubun', 'bizName', 'bizNo', 'ceo', 'addr', 'bizType', 'item', 'licenseNo', 'issue', 'expiry', 'oil', 'email', 'contactTel', 'officeTel', 'note'].forEach(function (k) {
        if (f[k] !== undefined && f[k] !== null && f[k] !== '') base[k] = f[k];
      });
      if (!base.contactTel && f.tel) base.contactTel = f.tel;
      base.edited = true; base.editState = e.state || 'pending'; base.editSummary = summaryOf(e);
    }
    return { item: it, view: base };
  }

  /* 보유차량 정리표 — 차량등록증 ✏️ 수정·최근 차량점검(veh)을 그 자리에서 반영 */
  function vehicleView(v, supEdits, supportItems) {
    var out = clone(v);
    var plateDigits = String(out.plate || '').replace(/[^0-9]/g, '').slice(-4);
    function match(txt) {
      var t = String(txt || '').replace(/\s+/g, '');
      if (!t) return false;
      var d = t.replace(/[^0-9]/g, '');
      return (plateDigits && d && d.slice(-4) === plateDigits) || (plateDigits && t.indexOf(plateDigits) >= 0);
    }
    var next = '', oil = '', memo = '';
    /* ① 최근 차량점검 메모(veh) */
    if (supportItems) {
      for (var i = 0; i < supportItems.length; i++) {
        var it = supportItems[i]; if (!it || it.subtype !== '차량등록증') continue;
        var vh = it.veh || {};
        var who = vh['차량'] || (it.info && it.info.bizName) || it.title || '';
        if (!match(who) && !match(it.file)) continue;
        if (vh['다음예정']) next = vh['다음예정'];
        if (vh['오일종류']) oil = vh['오일종류'];
        if (vh['메모']) memo = vh['메모'];
      }
    }
    /* ② ✏️ 수정(support_doc 차량등록증) — 최우선 */
    for (var k in supEdits) {
      if (!Object.prototype.hasOwnProperty.call(supEdits, k)) continue;
      var e = supEdits[k]; if (!e || !e.fields) continue;
      var f = e.fields;
      var isVeh = f.subtype === '차량등록증' || !f.subtype;
      if (!isVeh) continue;
      if (!match(f.bizName) && !match(e.title)) continue;
      if (f.expiry) next = f.expiry;
      if (f.oil) oil = f.oil;
      if (f.note) memo = f.note;
    }
    var bits = [];
    if (next) bits.push('엔진오일 다음 ' + next);
    if (oil) bits.push(oil);
    if (memo) bits.push(memo);
    if (bits.length) out.note = bits.join(' · ');
    return out;
  }

  /* ─────────────────────────── 이벤트·상태줄 ─────────────────────────── */
  function getState() {
    if (!STATE) { try { STATE = computeState(); } catch (e) { STATE = { checkedAt: LAST_OK, ok: FEED.ok, edits: {}, work: clone(SEED.work), cost: clone(SEED.cost), suegeum: clone(SEED.suegeum), receivables: clone(SEED.receivables), support: null, vehicles: clone(SEED.vehicles), stats: { workCount: SEED.work.length, workHours: 0, workAmount: 0, liveWork: 0, suegeumCount: 0, suegeumTotal: 0, liveSuegeum: 0, costCount: 0, costTotal: 0, liveCost: 0, receivableTotal: 0, liveTotal: 0 } }; } }
    return STATE;
  }
  function invalidate() { STATE = null; }
  function onChange(fn) { if (typeof fn === 'function') LISTENERS.push(fn); }
  function notify() {
    var st = getState();
    for (var i = 0; i < LISTENERS.length; i++) { try { LISTENERS[i](st); } catch (e) { if (window.console && console.warn) console.warn('LiveSync listener', e); } }
    updateBar();
  }

  var barEl = null;
  function injectCss() {
    if (document.getElementById('gaeopLiveCss')) return;
    var st = document.createElement('style');
    st.id = 'gaeopLiveCss';
    st.textContent = '#gaeopLiveBar{display:flex;align-items:center;justify-content:center;gap:6px;flex-wrap:wrap;padding:3px 10px;font-size:11.5px;font-weight:800;line-height:1.5;letter-spacing:-.01em;background:#0f2942;color:#e2f7ea;border-bottom:1px solid #0b1f33;}'
      + '#gaeopLiveBar.off{background:#7f1d1d;color:#fee2e2;}#gaeopLiveBar.wait{background:#78350f;color:#fef3c7;}'
      + '#gaeopLiveBar .lb-live{background:#16a34a;color:#fff;border-radius:999px;padding:0 7px;font-size:10.5px;}'
      + '#gaeopLiveBar .lb-at{font-weight:700;opacity:.85;}'
      + 'tr.live td, .card.live, .cost-row.live{background:#f0fdf4 !important;}'
      + '.flag.live{display:inline-block;background:#dcfce7;color:#15803d;border:1px solid #86efac;border-radius:999px;padding:0 6px;font-size:10.5px;font-weight:800;margin-right:3px;}';
    document.head.appendChild(st);
  }
  function mountBar() {
    if (barEl || !document.body) return;
    injectCss();
    barEl = document.createElement('div');
    barEl.id = 'gaeopLiveBar';
    barEl.setAttribute('role', 'status');
    barEl.setAttribute('aria-live', 'polite');
    document.body.insertBefore(barEl, document.body.firstChild);
    updateBar();
  }
  function setStatus(s) { STATUS = s; }
  function updateBar() {
    if (!barEl) return;
    var st = null; try { st = STATE; } catch (e) {}
    var live = st && st.stats ? st.stats.liveTotal || 0 : 0;
    var cls = '', label = '';
    if (DISABLED) { cls = 'off'; label = '⚪ 실시간 꺼짐 · 정본(빌드) 기준'; }
    else if (STATUS === 'ok') { cls = ''; label = '🟢 실시간 반영 ON'; }
    else if (STATUS === 'checking') { cls = ''; label = '🟢 실시간 반영 ON'; }
    else if (FEED.ok) { cls = 'wait'; label = '🟡 서버 확인 지연 · 직전 실시간 값 유지'; }
    else if (STATUS === 'offline') { cls = 'off'; label = '🔴 서버 연결 안 됨 · 정본(빌드) 기준 표시'; }
    else { cls = ''; label = '🟡 실시간 확인 중…'; }
    barEl.className = cls;
    var at = LAST_OK ? ('마지막 확인 ' + LAST_OK) : (STATUS === 'offline' ? '연결 재시도 중' : '확인 중…');
    barEl.innerHTML = esc(label) + ' <span class="lb-at">· ' + esc(at) + '</span>'
      + (live > 0 ? ' <span class="lb-live">⚡ 실시간 반영 ' + live + '건 · 엑셀 동기화 대기</span>' : '');
  }

  var pollTimer = null;
  function schedule() {
    if (pollTimer) clearTimeout(pollTimer);
    pollTimer = setTimeout(function () {
      if (document.hidden) { schedule(); return; }
      refresh(false);
      schedule();
    }, POLL_MS);
  }

  function start(opts) {
    OPTS = opts || {};
    if (OPTS.seed) registerSeed(OPTS.seed);
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountBar); else mountBar();
    window.addEventListener('pageshow', function () { refresh(true); });
    document.addEventListener('visibilitychange', function () { if (!document.hidden) refresh(false); });
    refresh(true);
    schedule();
  }

  return {
    WEBAPP: WEBAPP, TOKEN: TOKEN, PEOPLE: PEOPLE, CLIENT_UNIT_PRICES: CLIENT_UNIT_PRICES, unitPrice: unitPrice, autoAmount: autoAmount,
    registerSeed: registerSeed, getState: getState, invalidate: invalidate,
    onChange: onChange, refresh: refresh, start: start,
    submitEdit: submitEdit, cancelEdit: cancelEdit, markEditRaw: markEditRaw,
    readLocalEdits: readLocalEdits, writeLocalEdits: writeLocalEdits,
    parseWon: parseWon, isSameDispatch: isSameDispatch, findReflectedWork: findReflectedWork,
    kstNow: kstNow, fmt: fmt, esc: esc
  };
})();
