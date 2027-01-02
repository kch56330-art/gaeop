/*!
 * supabase_sync.js — 「우리회사현황판 미니」 Supabase 실시간 동기화 + 1인 1기기 인증 (초안 v1.0.0)
 * 파일: work/supabase_setup/supabase_sync.js
 *
 * ■ 붙이는 법 (index.html)
 *   <script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
 *   <script src="supabase_sync.js"></script>
 *   <script>
 *     SupabaseSync.init({ url: 'https://xxxx.supabase.co', anonKey: 'eyJ...' });
 *   </script>
 *
 *   - url/anonKey 가 비어 있거나 supabase-js 를 못 불러오면 → 기존과 똑같이 '로컬 모드'로 안전하게 돈다.
 *   - 로그인 전에도 앱은 전처럼 localStorage 로 동작한다. 로그인(초대코드/이메일)을 마치면
 *     ① 로컬에만 있던 fieldLedger:* 를 서버에 올리고(최초 마이그레이션)
 *     ② 서버 변경을 postgres_changes 로 받아 localStorage 에 반영한 뒤 window.render() 를 부른다.
 *
 * ■ 앱과의 연결점 (index.html 에 나중에 2줄만 추가)
 *   window.FieldLedgerBridge = { reload: function () { loadAll(); render(); } };   // 있으면 이걸 부름
 *   없으면 window.render() 를 부르고, 그것도 없으면 CustomEvent 'fieldLedger:remote' 를 쏜다.
 *
 * ■ localStorage 키 매핑 (storage_key = localStorage 키 그대로, 1:1)
 *   fieldLedger:scan:<id>        → kind 'scan'
 *   fieldLedger:work:|col:|client:|payround:|incSet:* → kind 'collection'
 *   fieldLedger:exp:|expSet:*    → kind 'expense'
 *   fieldLedger:driver:|staffMeta:* → kind 'staff'
 *   fieldLedger:attendance       → kind 'attendance'
 *   fieldLedger:stmt:|stmtNote:|docTables:|docCols|docSubs|scanSubs|stmtHeads|repHeads|tradeData:* → kind 'doc'
 *   fieldLedger:profile|jobType|companyType|incDistMode|salesColW|salesRowH|cellSplits → kind 'settings'
 *   ※ 기기에만 두는 것(동기화 안 함): deviceId·deviceName·lang·unlocked·staffPin·carePin·staffDetails:*·
 *     stmtPeriod·seeded·docSubsNamecard·lastSalesInputDate·sub:*·sync:*
 */
(function (root, factory) {
  var api = factory(root);
  if (typeof module === 'object' && module && module.exports) module.exports = api;
  if (root) root.SupabaseSync = api;
})(typeof window !== 'undefined' ? window : (typeof globalThis !== 'undefined' ? globalThis : this), function (global) {
  'use strict';

  var VERSION = '1.0.0-draft';
  var PFX = 'fieldLedger:';
  var STORAGE_BUCKET = 'company-files';

  var K_DEVICE = PFX + 'deviceId';           // 브리프 지정 키 — crypto.randomUUID() 영구 저장
  var K_DEVICE_MIRROR = 'flDeviceId';        // 데이터 초기화(포맷: fieldLedger:* 삭제)에도 살아남는 사본
  var K_DEVICE_NAME = PFX + 'deviceName';    // 사람이 붙인 기기 이름(선택)
  var K_PENDING = PFX + 'sync:pending';      // 아직 못 올린 키 대기열 { key: seq }
  var K_LAST_PULL = PFX + 'sync:lastPull:';  // + companyId
  var K_LAST_OK = PFX + 'sync:lastOk';

  /* ────────────────────────── 오류 문구(앱 토스트에 그대로 쓸 수 있게) ────────────────────────── */
  var ERR_TEXT = {
    not_configured: 'Supabase 주소·키가 아직 없어 이 기기에만 저장 중이에요.',
    no_library: 'Supabase 연결 프로그램을 불러오지 못했어요. 인터넷을 확인해 주세요.',
    not_authenticated: '로그인이 필요해요.',
    not_signed_in: '먼저 로그인해 주세요.',
    invalid_invite_code: '초대코드가 올바르지 않아요.',
    member_revoked: '사용이 중지된 구성원이에요. 사장님께 문의하세요.',
    device_mismatch: '이미 다른 폰에 등록된 초대코드예요. 폰을 바꾸셨다면 사장님이 기기를 초기화해야 해요.',
    device_already_in_use: '이 폰은 이미 다른 구성원으로 등록되어 있어요.',
    user_already_bound: '이미 다른 구성원에 연결된 로그인이에요. 앱을 정리한 뒤 다시 시도해 주세요.',
    owner_use_email_login: '사장님은 이메일로 로그인해 주세요.',
    owner_only: '사장님만 할 수 있어요.',
    cannot_reset_owner: '사장님 기기는 초기화할 수 없어요.',
    cannot_modify_owner: '사장님 정보는 바꾸거나 지울 수 없어요.',
    staff_limit_exceeded: '인원 제한을 넘었어요. 인원을 늘리거나 직원을 정리해 주세요.',
    staff_limit_below_current: '지금 인원보다 적게는 줄일 수 없어요.',
    already_has_company: '이미 회사가 등록되어 있어요.',
    company_name_required: '회사 이름을 넣어 주세요.',
    member_name_required: '직원 이름을 넣어 주세요.',
    invalid_phone: '전화번호 형식을 확인해 주세요.',
    invalid_dist_mode: '분배 방식을 다시 골라 주세요.',
    invalid_device_id: '기기 정보를 만들지 못했어요.',
    invalid_email: '이메일 주소를 확인해 주세요.',
    member_not_found: '구성원을 찾을 수 없어요.',
    anon_disabled: 'Supabase 설정에서 익명 로그인(Anonymous sign-ins)을 켜야 직원 초대가 돼요.',
    auth_failed: '로그인에 실패했어요. 인터넷을 확인해 주세요.',
    network: '인터넷 연결을 확인해 주세요.'
  };

  var RPC_CODES = [
    'device_mismatch', 'invalid_invite_code', 'member_revoked', 'owner_only', 'staff_limit_exceeded',
    'already_has_company', 'not_authenticated', 'invalid_device_id', 'owner_use_email_login',
    'device_already_in_use', 'user_already_bound', 'member_name_required', 'company_name_required',
    'member_not_found', 'invalid_phone', 'cannot_reset_owner', 'cannot_modify_owner',
    'staff_limit_below_current', 'invalid_dist_mode', 'cannot_move_member', 'company_not_found'
  ];

  /* ────────────────────────── 키 분류표 ────────────────────────── */
  var EXACT_KIND = {};
  EXACT_KIND[PFX + 'attendance'] = 'attendance';
  EXACT_KIND[PFX + 'docCols'] = 'doc';
  EXACT_KIND[PFX + 'docSubs'] = 'doc';
  EXACT_KIND[PFX + 'scanSubs'] = 'doc';
  EXACT_KIND[PFX + 'stmtHeads'] = 'doc';
  EXACT_KIND[PFX + 'repHeads'] = 'doc';
  EXACT_KIND[PFX + 'profile'] = 'settings';
  EXACT_KIND[PFX + 'jobType'] = 'settings';
  EXACT_KIND[PFX + 'companyType'] = 'settings';
  EXACT_KIND[PFX + 'incDistMode'] = 'settings';
  EXACT_KIND[PFX + 'salesColW'] = 'settings';
  EXACT_KIND[PFX + 'salesRowH'] = 'settings';
  EXACT_KIND[PFX + 'cellSplits'] = 'settings';

  var PREFIX_KIND = [
    [PFX + 'scan:', 'scan'],
    [PFX + 'work:', 'collection'],
    [PFX + 'col:', 'collection'],
    [PFX + 'client:', 'collection'],
    [PFX + 'payround:', 'collection'],
    [PFX + 'incSet:', 'collection'],
    [PFX + 'exp:', 'expense'],
    [PFX + 'expSet:', 'expense'],
    [PFX + 'driver:', 'staff'],
    [PFX + 'staffMeta:', 'staff'],
    [PFX + 'docTables:', 'doc'],
    [PFX + 'stmt:', 'doc'],
    [PFX + 'stmtNote:', 'doc'],
    [PFX + 'tradeData:', 'doc']
  ];

  var SKIP_EXACT = {};
  [
    PFX + 'deviceId', PFX + 'deviceName', PFX + 'lang', PFX + 'unlocked',
    PFX + 'staffPin', PFX + 'carePin', PFX + 'seeded', PFX + 'docSubsNamecard',
    PFX + 'lastSalesInputDate', PFX + 'stmtPeriod', PFX + 'scanReview'
  ].forEach(function (k) { SKIP_EXACT[k] = 1; });

  var SKIP_PREFIX = [
    PFX + 'staffDetails:',   // 주민번호 등 민감정보 — 앱 주석대로 '이 기기에만' 저장한다(서버 전송 금지)
    PFX + 'sub:',            // 구독 신청서 초안 — 기기 보관
    PFX + 'sync:',           // 동기화 자체 기록
    PFX + 'scanReview'       // 스캔 확인 대기열(sessionStorage 성격)
  ];

  function has(obj, k) { return Object.prototype.hasOwnProperty.call(obj, k); }

  /** localStorage 키 → ledger_records.kind (동기화 대상이 아니면 null) */
  function kindOf(key) {
    if (!key || typeof key !== 'string') return null;
    if (key.indexOf(PFX) !== 0) return null;
    if (has(SKIP_EXACT, key)) return null;
    for (var i = 0; i < SKIP_PREFIX.length; i++) {
      if (key.indexOf(SKIP_PREFIX[i]) === 0) return null;
    }
    if (has(EXACT_KIND, key)) return EXACT_KIND[key];
    for (var j = 0; j < PREFIX_KIND.length; j++) {
      if (key.indexOf(PREFIX_KIND[j][0]) === 0) return PREFIX_KIND[j][1];
    }
    return null;
  }

  /** localStorage 문자열 → jsonb payload.
   *  값이 JSON 객체·배열이면 그대로(jsonb 객체), 그 밖(평문·'1'·'1000' 같은 글자)은 문자열 그대로. */
  function encodePayload(raw) {
    if (raw == null) return null;
    var s = String(raw);
    try {
      var v = JSON.parse(s);
      if (v !== null && typeof v === 'object') return v;
    } catch (e) {}
    return s;
  }

  /** jsonb payload → localStorage 에 넣을 문자열 */
  function decodePayload(payload) {
    if (payload == null) return null;
    if (typeof payload === 'string') return payload;
    try { return JSON.stringify(payload); } catch (e) { return null; }
  }

  /* ────────────────────────── 상태 ────────────────────────── */
  var cfg = {
    url: '', anonKey: '',
    autoHook: true,
    onRemoteChange: null,
    onStatus: null,
    debounceMs: 400,
    pollMs: 30000,
    pageSize: 500
  };

  var client = null;
  var inited = false;
  var hooked = false;
  var globalEventsBound = false;
  var applyingRemote = false;
  var flushing = false;
  var flushAgain = false;
  var flushTimer = null;
  var retryTimer = null;
  var rtTimer = null;
  var rtRetry = 0;
  var channel = null;
  var resumeSeq = 0;

  var state = {
    mode: 'local',            // 'local' = 서버 없음(기존 로컬 모드) | 'cloud' = 서버 설정됨
    reason: '',               // local 인 이유: 'no_config' | 'no_library'
    signedIn: false,
    user: null,               // { id, email, anonymous }
    companyId: null,
    member: null,             // my_membership() 결과
    deviceId: '',
    deviceLabel: '',
    realtimeStatus: 'off',    // off | connecting | joined | error
    pendingCount: 0,
    lastError: null,
    lastPullAt: null,
    lastPushAt: null,
    lastRemoteAt: null
  };

  /* ────────────────────────── 작은 도우미 ────────────────────────── */
  function LS() { return global.localStorage || null; }

  function safeGet(k) {
    try { return LS().getItem(k); } catch (e) { return null; }
  }
  function safeSet(k, v) {
    try { LS().setItem(k, v); return true; } catch (e) { return false; }
  }

  function makeErr(code, extra) {
    var e = new Error(ERR_TEXT[code] || code);
    e.code = code;
    if (extra) e.detail = extra;
    return e;
  }

  function msgOf(err) {
    if (!err) return '';
    return String(err.message || err.error_description || err.msg || err.error || err);
  }

  function rpcError(err) {
    var raw = msgOf(err);
    var low = raw.toLowerCase();
    for (var i = 0; i < RPC_CODES.length; i++) {
      if (low.indexOf(RPC_CODES[i]) >= 0) return makeErr(RPC_CODES[i], raw);
    }
    if (low.indexOf('anonymous') >= 0) return makeErr('anon_disabled', raw);
    if (/failed to fetch|networkerror|fetch failed|load failed|timed? ?out|offline/.test(low)) return makeErr('network', raw);
    var e = new Error(raw || 'unknown_error');
    e.code = (err && err.code) || 'unknown';
    e.detail = raw;
    return e;
  }

  function normEmail(email) {
    var em = String(email == null ? '' : email).trim().toLowerCase();
    if (!em || em.indexOf('@') < 1 || em.indexOf('.', em.indexOf('@')) < 0) throw makeErr('invalid_email');
    return em;
  }

  function snapshot() {
    if (!state.deviceId) { try { state.deviceId = getDeviceId(); state.deviceLabel = getDeviceLabel(); } catch (e) {} }
    return {
      version: VERSION,
      mode: state.mode,
      reason: state.reason,
      signedIn: state.signedIn,
      user: state.user,
      companyId: state.companyId,
      member: state.member,
      online: isOnline(),
      realtime: state.realtimeStatus,
      deviceId: state.deviceId,
      deviceLabel: state.deviceLabel,
      pending: state.pendingCount,
      lastError: state.lastError,
      lastPullAt: state.lastPullAt,
      lastPushAt: state.lastPushAt,
      lastRemoteAt: state.lastRemoteAt
    };
  }

  function emit() {
    if (typeof cfg.onStatus !== 'function') return;
    try { cfg.onStatus(snapshot()); } catch (e) {}
  }

  function isOnline() {
    if (!client || state.mode !== 'cloud' || !state.signedIn || !state.companyId) return false;
    if (global.navigator && global.navigator.onLine === false) return false;
    return true;
  }

  /* ────────────────────────── 기기 ID ────────────────────────── */
  function newUuid() {
    try {
      if (global.crypto && typeof global.crypto.randomUUID === 'function') return global.crypto.randomUUID();
    } catch (e) {}
    var b = new Uint8Array(16);
    if (global.crypto && typeof global.crypto.getRandomValues === 'function') {
      global.crypto.getRandomValues(b);
    } else {
      for (var i = 0; i < 16; i++) b[i] = Math.floor(Math.random() * 256);
    }
    b[6] = (b[6] & 0x0f) | 0x40;
    b[8] = (b[8] & 0x3f) | 0x80;
    var h = [];
    for (var j = 0; j < 16; j++) h.push((b[j] + 256).toString(16).slice(1));
    return h.slice(0, 4).join('') + '-' + h.slice(4, 6).join('') + '-' + h.slice(6, 8).join('') +
           '-' + h.slice(8, 10).join('') + '-' + h.slice(10, 16).join('');
  }

  /** 기기 고유 ID — crypto.randomUUID() → fieldLedger:deviceId 에 영구 저장.
   *  '데이터 초기화(포맷)'가 fieldLedger:* 를 지워도 'flDeviceId' 사본으로 같은 기기를 유지한다. */
  function getDeviceId() {
    var v = '';
    try { v = safeGet(K_DEVICE) || ''; } catch (e0) { v = ''; }
    if (!v) v = safeGet(K_DEVICE_MIRROR) || '';
    if (!v) v = newUuid();
    if (safeGet(K_DEVICE) !== v) safeSet(K_DEVICE, v);
    if (safeGet(K_DEVICE_MIRROR) !== v) safeSet(K_DEVICE_MIRROR, v);
    state.deviceId = v;
    return v;
  }

  function defaultDeviceLabel() {
    var ua = (global.navigator && global.navigator.userAgent) || '';
    var os = /Android/i.test(ua) ? 'Android' : /iPhone|iPad|iPod/i.test(ua) ? 'iPhone' :
             /Windows/i.test(ua) ? 'PC(Windows)' : /Mac OS X|Macintosh/i.test(ua) ? 'Mac' : '기기';
    var br = '';
    if (/EdgA?\//i.test(ua)) br = 'Edge';
    else if (/CriOS\//i.test(ua)) br = 'Chrome';
    else if (/Chrome\//i.test(ua)) br = 'Chrome';
    else if (/Safari\//i.test(ua)) br = 'Safari';
    return br ? os + ' · ' + br : os;
  }

  function getDeviceLabel() {
    var v = safeGet(K_DEVICE_NAME) || '';
    v = v || defaultDeviceLabel();
    state.deviceLabel = v;
    return v;
  }

  function setDeviceLabel(name) {
    var v = String(name == null ? '' : name).trim().slice(0, 40);
    if (v) safeSet(K_DEVICE_NAME, v); else { try { LS().removeItem(K_DEVICE_NAME); } catch (e) {} }
    state.deviceLabel = v || defaultDeviceLabel();
    emit();
    return state.deviceLabel;
  }

  /* ────────────────────────── 아직 못 올린 대기열(pending) ────────────────────────── */
  function readPending() {
    try {
      var v = JSON.parse(safeGet(K_PENDING) || '{}');
      return (v && typeof v === 'object') ? v : {};
    } catch (e) { return {}; }
  }

  function writePending(map) {
    var keys = map ? Object.keys(map) : [];
    if (!map || !keys.length) {
      try { LS().removeItem(K_PENDING); } catch (e0) {}
    } else {
      safeSet(K_PENDING, JSON.stringify(map));
    }
    state.pendingCount = keys.length;
  }

  function bumpPending(key) {
    var p = readPending();
    p[key] = (Number(p[key]) || 0) + 1;
    writePending(p);
  }

  /* 앱의 '데이터 초기화(포맷)' 는 fieldLedger:* 를 한꺼번에 지운다.
     그걸 '직원이 장부를 다 지웠다'로 서버에 알리면 회사 전체 장부가 날아간다.
     → 1.5초 안에 서로 다른 동기화 키가 8개 넘게 지워지면 포맷으로 보고, 서버에는 아무 도장도 찍지 않는다.
        (그러면 다음 pull 에서 서버 장부가 이 폰으로 그대로 다시 내려온다) */
  var wipeState = { at: 0, keys: {}, until: 0 };
  var WIPE_KEYS = 8;
  var WIPE_WINDOW_MS = 1500;

  function noteRemoval(key) {
    var now = Date.now();
    if (now < wipeState.until) { wipeState.keys[key] = 1; return true; }
    if (now - wipeState.at > WIPE_WINDOW_MS) { wipeState.at = now; wipeState.keys = {}; }
    wipeState.keys[key] = 1;
    if (Object.keys(wipeState.keys).length > WIPE_KEYS) {
      wipeState.until = now + 5000;
      writePending({});      // 방금까지 쌓인 삭제 도장·대기열도 취소
      return true;
    }
    return false;
  }

  /* ────────────────────────── localStorage 가로채기(양방향 동기화의 '로컬 → 서버' 쪽) ────────────────────────── */
  function hookStorage() {
    if (hooked) return;
    var proto = global.Storage && global.Storage.prototype;
    if (!proto || typeof proto.setItem !== 'function') return;
    var origSet = proto.setItem;
    var origRemove = proto.removeItem;
    proto.setItem = function (k, v) {
      origSet.call(this, k, v);
      try {
        if (this === global.localStorage && !applyingRemote) onLocalChange(k, String(v));
      } catch (e) {}
    };
    proto.removeItem = function (k) {
      origRemove.call(this, k);
      try {
        if (this === global.localStorage && !applyingRemote) onLocalChange(k, null);
      } catch (e) {}
    };
    hooked = true;
  }

  function onLocalChange(key, raw) {
    if (!kindOf(key)) return;
    if (state.mode !== 'cloud' || !state.signedIn || !state.companyId || !client) return;
    if (raw === null && noteRemoval(key)) { emit(); return; }   // 대량 삭제 = 포맷 → 서버에 안 보냄
    bumpPending(key);
    scheduleFlush();
    emit();
  }

  function scheduleFlush(delay) {
    if (flushTimer) return;
    flushTimer = setTimeout(function () {
      flushTimer = null;
      flushPending().catch(function () {});
    }, delay == null ? cfg.debounceMs : delay);
    if (flushTimer && typeof flushTimer.unref === 'function') flushTimer.unref();
  }

  function scheduleRetry() {
    if (retryTimer) return;
    retryTimer = setTimeout(function () {
      retryTimer = null;
      if (state.signedIn && state.companyId) syncNow().catch(function () {});
    }, cfg.pollMs);
    if (retryTimer && typeof retryTimer.unref === 'function') retryTimer.unref();
  }

  /** 로컬에서 바뀐 키들을 서버 ledger_records 에 upsert (없으면 INSERT, 있으면 UPDATE) */
  function flushPending() {
    if (!client || !state.companyId || !state.signedIn) return Promise.resolve(0);
    if (flushing) { flushAgain = true; return Promise.resolve(0); }

    var pending = readPending();
    var keys = Object.keys(pending).filter(function (k) { return !!kindOf(k); });
    if (!keys.length) {
      if (Object.keys(pending).length) writePending({});
      return Promise.resolve(0);
    }

    var seq = {};
    var rows = [];
    keys.forEach(function (key) {
      seq[key] = pending[key];
      var raw = safeGet(key);
      rows.push({
        company_id: state.companyId,
        storage_key: key,
        kind: kindOf(key),
        payload: raw == null ? null : encodePayload(raw),
        deleted: raw == null
      });
    });

    flushing = true;
    return client.from('ledger_records')
      .upsert(rows, { onConflict: 'company_id,storage_key' })
      .then(function (res) {
        flushing = false;
        if (res && res.error) {
          var e1 = rpcError(res.error);
          state.lastError = e1.message;
          emit();
          scheduleRetry();
          throw e1;
        }
        var now = readPending();
        keys.forEach(function (key) { if (now[key] === seq[key]) delete now[key]; });
        writePending(now);
        state.lastError = null;
        state.lastPushAt = new Date().toISOString();
        safeSet(K_LAST_OK, state.lastPushAt);
        emit();
        if (flushAgain) { flushAgain = false; scheduleFlush(30); }
        else if (Object.keys(now).length) scheduleFlush(150);
        return rows.length;
      }, function (err) {
        flushing = false;
        var e2 = rpcError(err);
        state.lastError = e2.message;
        emit();
        scheduleRetry();
        throw e2;
      });
  }

  /* ────────────────────────── 서버 → 로컬 반영 ────────────────────────── */
  function writeLocalRaw(key, raw) {
    var prev = applyingRemote;
    applyingRemote = true;
    try {
      if (raw == null) LS().removeItem(key);
      else LS().setItem(key, raw);
    } catch (e) {
    } finally {
      applyingRemote = prev;
    }
  }

  /** 서버 행들을 localStorage 에 반영하고, 바뀐 키 목록을 돌려준다 */
  function applyRemoteRows(rows, opts) {
    opts = opts || {};
    var changed = [];
    if (!rows || !rows.length) return changed;
    for (var i = 0; i < rows.length; i++) {
      var row = rows[i];
      if (!row || !row.storage_key) continue;
      var key = String(row.storage_key);
      if (!kindOf(key)) continue;
      var cur = safeGet(key);
      var incoming = row.deleted ? null : decodePayload(row.payload);
      if (cur === incoming) continue;
      writeLocalRaw(key, incoming);
      changed.push(key);
    }
    if (changed.length && !opts.silent) notifyRemoteChange(changed, opts.fromRealtime);
    return changed;
  }

  /** 다른 폰의 변경이 이 폰에 반영된 직후 화면 다시 그리기 */
  function notifyRemoteChange(keys, fromRealtime) {
    state.lastRemoteAt = new Date().toISOString();
    var detail = { keys: keys, count: keys.length, at: Date.now(), fromRealtime: !!fromRealtime };
    try { if (typeof cfg.onRemoteChange === 'function') cfg.onRemoteChange(detail); } catch (e) {}
    try {
      var bridge = global.FieldLedgerBridge;
      if (bridge && typeof bridge.reload === 'function') { bridge.reload(detail); return; }
      if (typeof global.render === 'function') { global.render(detail); return; }
    } catch (e2) {}
    try {
      if (typeof global.dispatchEvent === 'function' && typeof global.CustomEvent === 'function') {
        global.dispatchEvent(new global.CustomEvent('fieldLedger:remote', { detail: detail }));
      }
    } catch (e3) {}
  }

  /* ────────────────────────── 서버에서 받아오기(pull) ────────────────────────── */
  function pullRemote(opts) {
    opts = opts || {};
    if (!client || !state.companyId) return Promise.resolve(0);

    var flag = K_LAST_PULL + state.companyId;
    var since = opts.force ? null : (safeGet(flag) || '');
    var pageSize = cfg.pageSize || 500;
    var total = 0;
    var lastTs = since;
    var seen = {};
    var changedAll = [];
    var guard = 0;

    function page() {
      if (guard++ > 500) return Promise.resolve(total);
      var q = client.from('ledger_records')
        .select('id,storage_key,kind,payload,updated_at,deleted')
        .eq('company_id', state.companyId)
        .order('updated_at', { ascending: true })
        .limit(pageSize);
      if (lastTs) q = q.gte('updated_at', lastTs);
      return q.then(function (res) {
        if (res && res.error) {
          var e = rpcError(res.error);
          state.lastError = e.message;
          emit();
          throw e;
        }
        var rows = (res && res.data) || [];
        if (!rows.length) return total;

        var fresh = 0;
        var maxTs = lastTs;
        for (var i = 0; i < rows.length; i++) {
          var r = rows[i];
          if (!r) continue;
          if (r.updated_at && (!maxTs || r.updated_at > maxTs)) maxTs = r.updated_at;
          var sig = r.storage_key + '|' + r.updated_at + '|' + (r.deleted ? '1' : '0');
          if (seen[sig]) continue;
          seen[sig] = 1;
          fresh++;
        }
        changedAll = changedAll.concat(applyRemoteRows(rows, { silent: true }));
        total += rows.length;
        if (rows.length < pageSize || !fresh) { lastTs = maxTs || lastTs; return total; }
        lastTs = maxTs || lastTs;
        return page();   // gte(같은 시각 포함)라 같은 시각 행이 잘려도 다음 쪽에서 다시 만난다
      });
    }

    return page().then(function (n) {
      if (lastTs) safeSet(flag, lastTs);
      state.lastPullAt = new Date().toISOString();
      if (changedAll.length) notifyRemoteChange(changedAll, false);
      emit();
      return n;
    });
  }

  /* ────────────────────────── 최초 마이그레이션: 로컬에만 있는 키를 서버에 올리기 ────────────────────────── */
  function migrateLocalMissing() {
    if (!client || !state.companyId || !state.signedIn) return Promise.resolve(0);
    var ls = LS();
    var rows = [];
    try {
      for (var i = 0; i < ls.length; i++) {
        var key = ls.key(i);
        var kind = kindOf(key);
        if (!kind) continue;
        var raw = ls.getItem(key);
        rows.push({
          company_id: state.companyId,
          storage_key: key,
          kind: kind,
          payload: raw == null ? null : encodePayload(raw),
          deleted: false
        });
      }
    } catch (e) { rows = []; }
    if (!rows.length) return Promise.resolve(0);

    // ignoreDuplicates: 서버에 이미 있는 키(삭제 도장 포함)는 건드리지 않고 '없는 키'만 새로 만든다
    var chunks = [];
    for (var p = 0; p < rows.length; p += 300) chunks.push(rows.slice(p, p + 300));

    var done = 0;
    function next() {
      if (!chunks.length) return Promise.resolve(done);
      var chunk = chunks.shift();
      return client.from('ledger_records')
        .upsert(chunk, { onConflict: 'company_id,storage_key', ignoreDuplicates: true })
        .then(function (res) {
          if (res && res.error) throw rpcError(res.error);
          done += chunk.length;
          return next();
        });
    }
    return next();
  }

  /* ────────────────────────── Realtime 구독 ────────────────────────── */
  function stopRealtime() {
    if (rtTimer) { clearTimeout(rtTimer); rtTimer = null; }
    if (channel && client && typeof client.removeChannel === 'function') {
      try { client.removeChannel(channel); } catch (e) {}
    }
    channel = null;
    state.realtimeStatus = 'off';
  }

  function scheduleRealtimeRetry() {
    if (rtTimer) return;
    rtRetry = Math.min(rtRetry + 1, 6);
    var wait = Math.min(30000, 1500 * Math.pow(2, rtRetry - 1));
    rtTimer = setTimeout(function () {
      rtTimer = null;
      if (state.signedIn && state.companyId && client) subscribeRealtime();
    }, wait);
    if (rtTimer && typeof rtTimer.unref === 'function') rtTimer.unref();
  }

  function subscribeRealtime() {
    if (!client || !state.companyId) return;
    stopRealtime();
    var cid = state.companyId;
    state.realtimeStatus = 'connecting';
    emit();
    try {
      channel = client.channel('ledger_records:' + cid);
      channel.on('postgres_changes',
        { event: '*', schema: 'public', table: 'ledger_records', filter: 'company_id=eq.' + cid },
        function (payload) { onRealtimePayload(payload); }
      );
      channel.subscribe(function (status) {
        if (status === 'SUBSCRIBED') {
          state.realtimeStatus = 'joined';
          rtRetry = 0;
          emit();
          // 구독하기 전 잠깐 사이에 놓친 변경 따라잡기
          pullRemote().catch(function () {});
        } else if (status === 'CHANNEL_ERROR' || status === 'TIMED_OUT' || status === 'CLOSED') {
          state.realtimeStatus = 'error';
          emit();
          scheduleRealtimeRetry();
        }
      });
    } catch (e) {
      state.realtimeStatus = 'error';
      state.lastError = msgOf(e);
      emit();
      scheduleRealtimeRetry();
    }
  }

  function onRealtimePayload(p) {
    if (!p) return;
    var ev = p.eventType || p.event || '';
    var row = p.new || null;
    if ((!row || !row.storage_key) && ev === 'DELETE' && p.old && p.old.storage_key) {
      row = { storage_key: p.old.storage_key, deleted: true, payload: null };
    }
    if (!row || !row.storage_key) return;
    if (row.company_id && state.companyId && row.company_id !== state.companyId) return;
    var keys = applyRemoteRows([row], { fromRealtime: true });
    if (keys.length) emit();
  }

  /* ────────────────────────── 앱 시작·인증 ────────────────────────── */
  function requireClient() {
    if (!client) {
      if (!cfg.url || !cfg.anonKey) throw makeErr('not_configured');
      throw makeErr('no_library');
    }
    return client;
  }

  function applyMembership(m) {
    state.member = m || null;
    state.companyId = (m && m.company_id) || null;
    if (m && m.device_label) state.deviceLabel = m.device_label;
  }

  function bindGlobalEvents() {
    if (globalEventsBound || typeof global.addEventListener !== 'function') return;
    globalEventsBound = true;
    global.addEventListener('online', function () {
      if (state.signedIn && state.companyId) syncNow().catch(function () {});
      emit();
    });
    global.addEventListener('offline', function () { emit(); });
    if (global.document && typeof global.document.addEventListener === 'function') {
      global.document.addEventListener('visibilitychange', function () {
        if (!global.document.hidden && state.signedIn && state.companyId) syncNow().catch(function () {});
      });
    }
  }

  async function fetchMyMembership() {
    var c = requireClient();
    var r = await c.rpc('my_membership');
    if (r && r.error) throw rpcError(r.error);
    return (r && r.data) || null;
  }

  async function resumeSession(user) {
    if (!user) return null;
    var seq = ++resumeSeq;
    state.user = {
      id: user.id,
      email: user.email || '',
      anonymous: !!(user.is_anonymous || (user.app_metadata && user.app_metadata.provider === 'anonymous'))
    };
    state.signedIn = true;
    try {
      var m = await fetchMyMembership();
      if (seq !== resumeSeq) return null;     // 그사이 signOut 등
      if (m && m.company_id) {
        applyMembership(m);
        emit();
        await startSync();
      } else {
        applyMembership(null);
        emit();
      }
      return m;
    } catch (e) {
      state.lastError = msgOf(e);
      emit();
      return null;
    }
  }

  function onAuthEvent(ev, session) {
    if (ev === 'SIGNED_OUT') {
      teardown();
      return;
    }
    if (ev === 'SIGNED_IN' || ev === 'INITIAL_SESSION') {
      var u = session && session.user;
      if (!u) return;
      setTimeout(function () {
        if (state.signedIn && state.user && state.user.id === u.id) return;
        resumeSession(u);
      }, 0);
    }
  }

  function teardown() {
    stopRealtime();
    resumeSeq++;
    state.signedIn = false;
    state.user = null;
    state.member = null;
    state.companyId = null;
    state.realtimeStatus = 'off';
    emit();
  }

  async function startSync(opts) {
    if (!client || !state.companyId) return;
    var errs = [];
    // 0) 밀린 로컬 변경 먼저 올린다(오프라인 편집이 서버 옛 값에 덮이지 않게)
    try { await flushPending(); } catch (e0) { errs.push(e0); }
    // 1) 서버 → 로컬
    try { await pullRemote({ force: !!(opts && opts.full) }); } catch (e1) { errs.push(e1); }
    // 2) 최초 로그인 마이그레이션 — 로컬에만 있던 fieldLedger:scan:* 등을 서버에 올린다
    try { await migrateLocalMissing(); } catch (e2) { errs.push(e2); }
    // 3) 실시간 구독
    subscribeRealtime();
    emit();
    return errs;
  }

  /** init({ url, anonKey }) — 앱이 켜질 때 1번. 키가 없으면 로컬 모드로 안전 폴백. */
  async function init(opts) {
    opts = opts || {};
    if (opts.url != null) cfg.url = String(opts.url || '').trim().replace(/\/+$/, '');
    if (opts.anonKey != null) cfg.anonKey = String(opts.anonKey || '').trim();
    if (opts.bucket) cfg._bucket = String(opts.bucket);
    if (opts.autoHook != null) cfg.autoHook = !!opts.autoHook;
    if (typeof opts.onRemoteChange === 'function') cfg.onRemoteChange = opts.onRemoteChange;
    if (typeof opts.onStatus === 'function') cfg.onStatus = opts.onStatus;
    if (+opts.debounceMs > 0) cfg.debounceMs = +opts.debounceMs;
    if (+opts.pollMs > 0) cfg.pollMs = +opts.pollMs;
    if (+opts.pageSize > 0) cfg.pageSize = +opts.pageSize;

    state.deviceId = getDeviceId();
    state.deviceLabel = getDeviceLabel();
    state.pendingCount = Object.keys(readPending()).length;

    // 이미 서버 모드로 켜졌으면 설정만 갱신하고 끝. (앞서 키 없이 로컬 모드였다면 이번에 다시 켜 본다)
    if (inited && state.mode === 'cloud') { emit(); return snapshot(); }
    inited = true;

    if (!cfg.url || !cfg.anonKey) {
      state.mode = 'local';
      state.reason = 'no_config';
      emit();
      return snapshot();
    }
    var lib = global.supabase;
    if (!lib || typeof lib.createClient !== 'function') {
      state.mode = 'local';
      state.reason = 'no_library';
      emit();
      return snapshot();
    }

    client = lib.createClient(cfg.url, cfg.anonKey, {
      auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true }
    });
    state.mode = 'cloud';
    state.reason = '';
    if (cfg.autoHook) hookStorage();
    bindGlobalEvents();

    if (client.auth && typeof client.auth.onAuthStateChange === 'function') {
      client.auth.onAuthStateChange(function (ev, session) { onAuthEvent(ev, session); });
    }

    // 매직링크로 돌아온 세션 · 저장돼 있던 세션 복원
    try {
      var res = await client.auth.getSession();
      var session = res && res.data && res.data.session;
      if (session && session.user) {
        await resumeSession(session.user);
      }
    } catch (e) {
      state.lastError = msgOf(e);
    }
    emit();
    return snapshot();
  }

  /** 사장님 로그인 ① — 이메일로 로그인 링크(매직링크)를 받는다. 같은 브라우저에서 링크를 열면 로그인 완료. */
  async function signInOwner(email, opts) {
    var c = requireClient();
    opts = opts || {};
    var em = normEmail(email);
    var params = { email: em, options: { shouldCreateUser: true } };
    var redirectTo = opts.redirectTo;
    if (!redirectTo && global.location && /^https?:$/.test(global.location.protocol)) {
      redirectTo = global.location.origin + global.location.pathname;
    }
    if (redirectTo) params.options.emailRedirectTo = redirectTo;
    var r = await c.auth.signInWithOtp(params);
    if (r && r.error) throw rpcError(r.error);
    return { sent: true, email: em };
  }

  /** 사장님 로그인 ② — 이메일 + 비밀번호 (매직링크가 안 열리는 환경의 대안) */
  async function signInWithPassword(email, password) {
    var c = requireClient();
    var em = normEmail(email);
    var r = await c.auth.signInWithPassword({ email: em, password: String(password == null ? '' : password) });
    if (r && r.error) throw rpcError(r.error);
    var u = r && r.data && r.data.user;
    if (u) await resumeSession(u);
    return snapshot();
  }

  /** 사장님 로그인 ③ — 메일로 온 6자리 숫자 코드 확인(메일 템플릿에 {{ .Token }} 이 있을 때) */
  async function verifyEmailCode(email, token) {
    var c = requireClient();
    var em = normEmail(email);
    var r = await c.auth.verifyOtp({ email: em, token: String(token == null ? '' : token).trim(), type: 'email' });
    if (r && r.error) throw rpcError(r.error);
    var u = r && r.data && r.data.user;
    if (u) await resumeSession(u);
    return snapshot();
  }

  /** 직원 입장 — 초대코드 + 이 기기 ID. 처음엔 익명 로그인 후 bind_device RPC.
   *  · 최초 기기 → 영구 바인딩, 이미 다른 폰이면 서버가 device_mismatch 로 거절 */
  async function signInWithInvite(inviteCode, deviceId) {
    var c = requireClient();
    var code = String(inviteCode == null ? '' : inviteCode).replace(/\s+/g, '').toUpperCase();
    var dev = String(deviceId || getDeviceId()).trim();
    if (!code) throw makeErr('invalid_invite_code');
    if (dev.length < 8) throw makeErr('invalid_device_id');

    var sess = await c.auth.getSession();
    var session = sess && sess.data && sess.data.session;
    if (!session) {
      var an = await c.auth.signInAnonymously();
      if (an && an.error) throw rpcError(an.error);
      session = an && an.data && an.data.session;
      if (session && session.user) await resumeSession(session.user);
    }

    var r = await c.rpc('bind_device', {
      p_invite_code: code,
      p_device_id: dev,
      p_device_label: getDeviceLabel()
    });
    if (r && r.error) throw rpcError(r.error);
    applyMembership(r.data);
    emit();
    await startSync();
    return r.data;
  }

  /** 로그아웃 — 이 기기의 장부 데이터는 그대로 두고 서버 연결만 끊는다 */
  async function signOut() {
    stopRealtime();
    writePending({});
    resumeSeq++;
    try { if (client && client.auth && typeof client.auth.signOut === 'function') await client.auth.signOut(); } catch (e) {}
    state.signedIn = false;
    state.user = null;
    state.member = null;
    state.companyId = null;
    emit();
    return snapshot();
  }

  /** 소속 다시 확인 */
  async function myMembership() {
    var m = await fetchMyMembership();
    if (m && m.company_id) {
      applyMembership(m);
      emit();
    } else if (state.signedIn) {
      applyMembership(null);
      emit();
    }
    return m;
  }

  /** 사장님: 회사 만들기 (가입 직후 1번) */
  async function createCompany(opts) {
    var c = requireClient();
    opts = opts || {};
    if (!state.signedIn) throw makeErr('not_signed_in');
    var r = await c.rpc('create_company', {
      p_name: String(opts.name == null ? '' : opts.name).trim(),
      p_biz_type: String(opts.bizType == null ? '' : opts.bizType).trim(),
      p_dist_mode: opts.distMode || 'company',
      p_owner_name: opts.ownerName == null ? '' : String(opts.ownerName),
      p_device_id: getDeviceId(),
      p_device_label: getDeviceLabel(),
      p_staff_limit: opts.staffLimit == null ? 5 : opts.staffLimit
    });
    if (r && r.error) throw rpcError(r.error);
    applyMembership(r.data);
    emit();
    await startSync();
    return r.data;
  }

  /** 사장님: 직원 초대 — { member_id, name, invite_code, ... } */
  async function addMember(opts) {
    var c = requireClient();
    opts = opts || {};
    var r = await c.rpc('add_member', {
      p_name: String(opts.name == null ? '' : opts.name).trim(),
      p_phone: opts.phone ? String(opts.phone) : null,
      p_device_label: opts.deviceLabel ? String(opts.deviceLabel) : null
    });
    if (r && r.error) throw rpcError(r.error);
    return r.data;
  }

  /** 사장님: 명단 보기 */
  async function listMembers() {
    var c = requireClient();
    if (!state.companyId) throw makeErr('not_signed_in');
    var r = await c.from('company_members')
      .select('id,name,role,phone_e164,device_id,device_label,invite_code,device_bound_at,status,created_at')
      .eq('company_id', state.companyId)
      .order('created_at', { ascending: true });
    if (r && r.error) throw rpcError(r.error);
    return (r && r.data) || [];
  }

  /** 사장님: 폰 분실·교체한 직원의 기기 1회 초기화 */
  async function resetMemberDevice(memberId) {
    var c = requireClient();
    var r = await c.rpc('reset_member_device', { p_member_id: String(memberId || '') });
    if (r && r.error) throw rpcError(r.error);
    return r.data;
  }

  /** 사장님: 직원 정지(즉시 차단) */
  async function revokeMember(memberId) {
    var c = requireClient();
    var r = await c.rpc('revoke_member', { p_member_id: String(memberId || '') });
    if (r && r.error) throw rpcError(r.error);
    return r.data;
  }

  /** 사장님: 정지했던 직원 되살리기 */
  async function restoreMember(memberId) {
    var c = requireClient();
    var r = await c.rpc('restore_member', { p_member_id: String(memberId || '') });
    if (r && r.error) throw rpcError(r.error);
    return r.data;
  }

  /** 지금 바로 맞추기 — 밀린 것 올리고 → 받아오고 → 빠진 로컬 키 올리기 */
  async function syncNow() {
    if (!client || !state.signedIn || !state.companyId) return { ok: false, reason: 'not_signed_in' };
    if (global.navigator && global.navigator.onLine === false) return { ok: false, reason: 'offline' };
    var errs = [];
    try { await flushPending(); } catch (e0) { errs.push(e0); }
    try { await pullRemote(); } catch (e1) { errs.push(e1); }
    try { await migrateLocalMissing(); } catch (e2) { errs.push(e2); }
    if (!errs.length && state.realtimeStatus === 'error') subscribeRealtime();
    emit();
    return {
      ok: !errs.length,
      pending: state.pendingCount,
      errors: errs.map(function (e) { return (e && e.code) || msgOf(e); })
    };
  }

  /* ────────────────────────── 파일(비공개 버킷 company-files) ────────────────────────── */
  function bucketName() { return cfg._bucket || STORAGE_BUCKET; }

  function filePath(recordId, filename) {
    if (!state.companyId) throw makeErr('not_signed_in');
    var rec = String(recordId == null || recordId === '' ? 'common' : recordId).replace(/[^a-zA-Z0-9_-]/g, '_').slice(0, 80) || 'common';
    var name = String(filename == null ? '' : filename).replace(/[\\/:*?"<>|#%\s]+/g, '_').replace(/^\.+/, '').slice(0, 80) || ('file_' + Date.now());
    return state.companyId + '/' + rec + '/' + name;
  }

  /** 경로 규칙 <company_id>/<record_id>/<filename> 로 비공개 버킷에 올린다. */
  async function uploadFile(recordId, fileOrBlob, filename) {
    var c = requireClient();
    var name = filename || (fileOrBlob && fileOrBlob.name) || ('file_' + Date.now() + '.bin');
    var path = filePath(recordId, name);
    var opts = { upsert: true };
    if (fileOrBlob && fileOrBlob.type) opts.contentType = fileOrBlob.type;
    var r = await c.storage.from(bucketName()).upload(path, fileOrBlob, opts);
    if (r && r.error) throw rpcError(r.error);
    return { bucket: bucketName(), path: path };
  }

  async function getSignedUrl(path, expiresIn) {
    var c = requireClient();
    var r = await c.storage.from(bucketName()).createSignedUrl(path, expiresIn || 3600);
    if (r && r.error) throw rpcError(r.error);
    return r && r.data && r.data.signedUrl;
  }

  async function downloadFile(path) {
    var c = requireClient();
    var r = await c.storage.from(bucketName()).download(path);
    if (r && r.error) throw rpcError(r.error);
    return r ? r.data : null;
  }

  async function removeFile(path) {
    var c = requireClient();
    var r = await c.storage.from(bucketName()).remove([path]);
    if (r && r.error) throw rpcError(r.error);
    return r ? r.data : null;
  }

  /* ────────────────────────── 공개 API ────────────────────────── */
  var api = {
    version: VERSION,
    init: init,

    getDeviceId: getDeviceId,
    getDeviceLabel: getDeviceLabel,
    setDeviceLabel: setDeviceLabel,

    getState: snapshot,
    isOnline: isOnline,

    kindOf: kindOf,
    encodePayload: encodePayload,
    decodePayload: decodePayload,

    signInOwner: signInOwner,
    signInWithPassword: signInWithPassword,
    verifyEmailCode: verifyEmailCode,
    signInWithInvite: signInWithInvite,
    signOut: signOut,
    myMembership: myMembership,

    createCompany: createCompany,
    addMember: addMember,
    listMembers: listMembers,
    resetMemberDevice: resetMemberDevice,
    revokeMember: revokeMember,
    restoreMember: restoreMember,

    syncNow: syncNow,
    pullRemote: pullRemote,
    pushAll: migrateLocalMissing,
    flushPending: flushPending,

    uploadFile: uploadFile,
    getSignedUrl: getSignedUrl,
    downloadFile: downloadFile,
    removeFile: removeFile,

    ERR_TEXT: ERR_TEXT,

    /** 테스트·디버그용 내부 들여다보기 (앱에서는 쓰지 않는다) */
    _internals: {
      cfg: cfg,
      state: state,
      hookStorage: hookStorage,
      applyRemoteRows: applyRemoteRows,
      onRealtimePayload: onRealtimePayload,
      onLocalChange: onLocalChange,
      readPending: readPending,
      writePending: writePending,
      flushPending: flushPending,
      scheduleFlush: scheduleFlush,
      filePath: filePath,
      setClient: function (c) { client = c; },
      getClient: function () { return client; }
    }
  };

  return api;
});
