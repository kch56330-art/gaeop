/* 가업지게차 공용 카메라 뷰파인더 — 네모 가이드선 (2027-01-01 · 2027-01-01b 근본 수정)
   - 브라우저 기본 카메라 앱 대신 앱 안에서 getUserMedia 뷰파인더를 띄워
     A4 비율 네모 가이드선(흰 테두리 + 노랑 L자 모서리)을 보여 준다.
   - 촬영 → 가이드 안쪽(약간 여유 마진)만 고해상도 JPEG 로 잘라 미리보기 → [이 사진으로 스캔] 확인 시 onFile(file) 호출.
   - 권한 거부 · 인앱 웹뷰 미지원(getUserMedia 없음/거부) 이면 보조 화면을 띄운다.
     2027-01-01b: 보조 화면의 [기본 카메라로 촬영] · [앨범에서 고르기] 는 JS inp.click() 이 아니라
     <label> 안에 투명 <input type="file"> 을 겹쳐 손가락으로 직접 누르게 한다(웹뷰·iframe 에서도 100% 열림).
     getUserMedia 실패 원인(err.name)을 한국어 1줄로 보여 주고, 비동기 자동 clickInput() 은 없앴다.
   - 카메라 종료(닫기 · 촬영 · 다시 찍기) 때 stream.getTracks().forEach(t => t.stop()) 로 반드시 해제.
   사용:
     CamGuide.open({
       title: '📋 작업확인서 스캔',
       hint: '네모 안에 서류를 맞춰 주세요',
       fallbackInputId: 'camInput',      // 이 페이지의 기존 카메라 <input> (accept·capture 설정을 이어 받는다)
       galleryInputId: 'galInput',       // 이 페이지의 기존 갤러리 <input> (accept·multiple 설정을 이어 받는다)
       onFile: function (file) { ... }   // 촬영 확인된 JPEG File, 또는 기본 카메라·앨범에서 고른 File
     });
*/
(function () {
  'use strict';
  if (window.CamGuide) return;

  var MAX_SIDE = 2200;      /* 저장 최대 긴 변(px) — 고해상도 유지, OCR 에 충분 */
  var JPG_Q = 0.92;
  var MARGIN = 0.06;        /* 가이드 네모 바깥으로 넉넉히 포함(글자 잘림 방지) */
  var A4 = 595 / 842;       /* A4 세로 비율 (가로=1/A4) */
  var ORIENT_KEY = 'camguide_orient_v1';

  var st = {
    built: false, open: false, stream: null, opts: null,
    orient: 'portrait', blob: null, previewUrl: '', fileName: '',
    bound: [], previewMode: false, lastErr: ''
  };

  function el(id) { return document.getElementById(id); }
  function inDom() { var r = el('cgOverlay'); return !!(r && r.parentNode); }
  function inFrame() {
    try { return window.self !== window.top; } catch (e) { return true; }
  }
  function isEmbedded() {
    if (inFrame()) return true;
    try { return /;\s*wv\)|WebView|KAKAOTALK|NAVER\(inapp|Instagram|FBAN|FBAV|Line\//i.test(navigator.userAgent || ''); } catch (e) { return false; }
  }

  try {
    var so = sessionStorage.getItem(ORIENT_KEY);
    if (so === 'landscape' || so === 'portrait') st.orient = so;
  } catch (e) {}

  var CSS = [
    '#cgOverlay{position:fixed;inset:0;z-index:99990;display:none;flex-direction:column;background:#000;color:#fff;font-family:-apple-system,BlinkMacSystemFont,"Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif;-webkit-text-size-adjust:100%;text-size-adjust:100%;touch-action:manipulation;}',
    '#cgOverlay.cg-open{display:flex;}',
    '#cgOverlay *{box-sizing:border-box;}',
    '#cgOverlay button{font-family:inherit;cursor:pointer;}',
    '.cg-top{flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:calc(10px + env(safe-area-inset-top)) 12px 10px;background:#050a14;}',
    '.cg-title{font-size:16px;font-weight:900;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}',
    '.cg-top-btns{display:flex;align-items:center;gap:6px;flex-shrink:0;}',
    '.cg-chip-btn{border:1.5px solid rgba(255,255,255,.35);background:rgba(255,255,255,.1);color:#fff;border-radius:999px;padding:8px 13px;font-size:13px;font-weight:800;white-space:nowrap;}',
    '.cg-chip-btn:active{background:rgba(255,255,255,.25);}',
    '.cg-stage{position:relative;flex:1 1 auto;min-height:0;overflow:hidden;background:#000;}',
    '#cgVideo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:#000;display:block;}',
    '.cg-hint{position:absolute;left:50%;transform:translateX(-50%);top:10px;z-index:4;padding:7px 14px;border-radius:999px;background:rgba(0,0,0,.62);color:#fff;font-size:14px;font-weight:900;letter-spacing:-.01em;white-space:nowrap;text-shadow:0 1px 2px rgba(0,0,0,.5);pointer-events:none;transition:opacity .15s;}',
    '.cg-guide{position:absolute;z-index:3;border:2px solid rgba(255,255,255,.95);border-radius:8px;box-shadow:0 0 0 200vmax rgba(0,0,0,.55);pointer-events:none;}',
    '.cg-corner{position:absolute;width:34px;height:34px;border:0 solid #ffc107;filter:drop-shadow(0 0 2px rgba(0,0,0,.55));}',
    '.cg-corner.tl{left:-5px;top:-5px;border-left-width:6px;border-top-width:6px;border-top-left-radius:6px;}',
    '.cg-corner.tr{right:-5px;top:-5px;border-right-width:6px;border-top-width:6px;border-top-right-radius:6px;}',
    '.cg-corner.br{right:-5px;bottom:-5px;border-right-width:6px;border-bottom-width:6px;border-bottom-right-radius:6px;}',
    '.cg-corner.bl{left:-5px;bottom:-5px;border-left-width:6px;border-bottom-width:6px;border-bottom-left-radius:6px;}',
    '.cg-msg{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);z-index:6;max-width:88%;padding:9px 14px;border-radius:12px;background:rgba(15,23,42,.86);color:#fff;font-size:13px;font-weight:800;text-align:center;line-height:1.4;word-break:keep-all;display:none;}',
    '.cg-msg.show{display:block;}',
    '.cg-fallback{position:absolute;inset:0;z-index:7;display:none;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:24px 20px;background:#0b1220;text-align:center;}',
    '.cg-fallback.show{display:flex;}',
    '.cg-fb-title{font-size:18px;font-weight:900;color:#fff;}',
    '.cg-fb-why{display:none;max-width:320px;padding:8px 12px;border-radius:10px;background:rgba(255,193,7,.14);border:1px solid rgba(255,193,7,.55);color:#ffe08a;font-size:13.5px;font-weight:900;line-height:1.4;word-break:keep-all;}',
    '.cg-fb-why.show{display:block;}',
    '.cg-fb-desc{font-size:14px;font-weight:700;color:#cbd5e1;line-height:1.5;word-break:keep-all;max-width:300px;}',
    '.cg-fb-btn{position:relative;display:flex;align-items:center;justify-content:center;overflow:hidden;width:100%;max-width:320px;min-height:54px;border:0;border-radius:14px;padding:12px;font-size:16px;font-weight:900;background:#ffc107;color:#111827;cursor:pointer;-webkit-tap-highlight-color:transparent;}',
    '.cg-fb-btn:active{filter:brightness(.95);}',
    '.cg-fb-btn.alt{background:#1e293b;color:#fff;border:1.5px solid rgba(255,255,255,.3);}',
    '.cg-fb-btn.close{background:transparent;color:#cbd5e1;border:0;min-height:44px;font-size:14px;font-weight:800;}',
    '.cg-file{position:absolute;inset:0;width:100%;height:100%;margin:0;padding:0;border:0;opacity:0;pointer-events:auto;cursor:pointer;font-size:16px;z-index:2;-webkit-appearance:none;appearance:none;}',
    '.cg-preview{position:absolute;inset:0;z-index:5;display:none;align-items:center;justify-content:center;background:#0b1220;}',
    '.cg-preview.show{display:flex;}',
    '#cgPreviewImg{max-width:100%;max-height:100%;object-fit:contain;display:block;border-radius:4px;}',
    '.cg-bottom{flex:0 0 auto;background:#050a14;padding:12px 14px calc(14px + env(safe-area-inset-bottom));}',
    '.cg-row{display:flex;align-items:center;justify-content:space-between;gap:10px;}',
    '.cg-row[hidden]{display:none;}',
    '.cg-side{position:relative;overflow:hidden;flex:0 0 92px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:54px;border:1.5px solid rgba(255,255,255,.28);background:rgba(255,255,255,.08);color:#fff;border-radius:14px;padding:7px 6px;font-size:13px;font-weight:900;line-height:1.25;cursor:pointer;-webkit-tap-highlight-color:transparent;}',
    '.cg-side small{font-size:11px;font-weight:700;color:#cbd5e1;}',
    '.cg-side:active{background:rgba(255,255,255,.22);}',
    '.cg-shutter{flex:0 0 auto;width:78px;height:78px;border-radius:50%;border:4px solid #fff;background:transparent;display:flex;align-items:center;justify-content:center;padding:0;}',
    '.cg-shutter span{display:block;width:60px;height:60px;border-radius:50%;background:#fff;transition:transform .08s;}',
    '.cg-shutter:active span{transform:scale(.9);background:#ffc107;}',
    '.cg-shutter[disabled]{opacity:.45;}',
    '.cg-retake{flex:1 1 0;min-height:56px;border:1.5px solid rgba(255,255,255,.4);border-radius:14px;background:rgba(255,255,255,.08);color:#fff;font-size:16px;font-weight:900;}',
    '.cg-use{flex:1.4 1 0;min-height:56px;border:0;border-radius:14px;background:#ffc107;color:#111827;font-size:16px;font-weight:900;}',
    '.cg-use:active,.cg-retake:active{transform:translateY(1px);}'
  ].join('');

  /* 보조 화면 버튼 = <label> + 투명 <input type="file"> 겹침 (JS click 없이 손가락으로 직접 누름) */
  var HTML = [
    '<div class="cg-top">',
    '  <strong class="cg-title" id="cgTitle">📷 스캔</strong>',
    '  <div class="cg-top-btns">',
    '    <button type="button" class="cg-chip-btn" id="cgOrient" aria-label="가로세로 전환">↔ 가로</button>',
    '  </div>',
    '</div>',
    '<div class="cg-stage" id="cgStage">',
    '  <video id="cgVideo" autoplay playsinline muted></video>',
    '  <div class="cg-hint" id="cgHint">네모 안에 서류를 맞춰 주세요</div>',
    '  <div class="cg-guide" id="cgGuide"><i class="cg-corner tl"></i><i class="cg-corner tr"></i><i class="cg-corner br"></i><i class="cg-corner bl"></i></div>',
    '  <div class="cg-msg" id="cgMsg"></div>',
    '  <div class="cg-fallback" id="cgFallback">',
    '    <div class="cg-fb-title">카메라를 바로 열 수 없어요</div>',
    '    <div class="cg-fb-why" id="cgFbWhy" role="status"></div>',
    '    <div class="cg-fb-desc" id="cgFbDesc">아래 버튼을 누르면 기본 카메라나 앨범에서 사진을 골라 올릴 수 있어요.</div>',
    '    <label class="cg-fb-btn" id="cgFbCam">📸 기본 카메라로 촬영<input type="file" class="cg-file" id="cgFbCamInput" accept="image/*" capture="environment" aria-label="기본 카메라로 촬영"></label>',
    '    <label class="cg-fb-btn alt" id="cgFbGal">🖼️ 앨범에서 고르기<input type="file" class="cg-file" id="cgFbGalInput" accept="image/*,application/pdf" aria-label="앨범에서 고르기"></label>',
    '    <button type="button" class="cg-fb-btn close" id="cgFbClose">✕ 닫기</button>',
    '  </div>',
    '  <div class="cg-preview" id="cgPreview"><img id="cgPreviewImg" alt="촬영한 사진 미리보기"></div>',
    '</div>',
    '<div class="cg-bottom" id="cgBottom">',
    '  <div class="cg-row" id="cgRowLive">',
    '    <label class="cg-side" id="cgAlbum">📁 앨범<small>기본카메라</small><input type="file" class="cg-file" id="cgAlbumInput" accept="image/*,application/pdf" aria-label="앨범에서 고르기"></label>',
    '    <button type="button" class="cg-shutter" id="cgShutter" aria-label="촬영"><span></span></button>',
    '    <button type="button" class="cg-side" id="cgClose" aria-label="닫기">✕<small>닫기</small></button>',
    '  </div>',
    '  <div class="cg-row" id="cgRowPreview" hidden>',
    '    <button type="button" class="cg-retake" id="cgRetake">↺ 다시 찍기</button>',
    '    <button type="button" class="cg-use" id="cgUse">✓ 이 사진으로 스캔</button>',
    '  </div>',
    '</div>'
  ].join('');

  function ensureBuilt() {
    if (st.built && inDom()) return;
    if (!el('cgStyle')) {
      var s = document.createElement('style');
      s.id = 'cgStyle';
      s.textContent = CSS;
      (document.head || document.documentElement).appendChild(s);
    }
    var old = el('cgOverlay');
    if (old && old.parentNode) old.parentNode.removeChild(old);
    var root = document.createElement('div');
    root.id = 'cgOverlay';
    root.setAttribute('role', 'dialog');
    root.setAttribute('aria-modal', 'true');
    root.setAttribute('aria-label', '카메라 스캔');
    root.innerHTML = HTML;
    document.body.appendChild(root);

    el('cgShutter').addEventListener('click', capture);
    el('cgClose').addEventListener('click', function () { close(); });
    el('cgFbClose').addEventListener('click', function () { close(); });
    /* 파일 입력 3곳(보조 화면 카메라 · 보조 화면 앨범 · 라이브 앨범) — change 이벤트에서 바로 onFile */
    ['cgFbCamInput', 'cgFbGalInput', 'cgAlbumInput'].forEach(function (id) {
      var inp = el(id);
      if (inp) inp.addEventListener('change', function () { onPicked(this); });
    });
    el('cgRetake').addEventListener('click', retake);
    el('cgUse').addEventListener('click', usePhoto);
    el('cgOrient').addEventListener('click', toggleOrient);
    document.addEventListener('keydown', onKey);
    window.addEventListener('resize', function () { if (st.open) layoutGuide(); });
    window.addEventListener('orientationchange', function () { setTimeout(function () { if (st.open) layoutGuide(); }, 250); });
    st.built = true;
  }

  function onKey(ev) {
    if (!st.open) return;
    if (ev.key === 'Escape') { close(); }
  }

  function setMsg(txt) {
    var m = el('cgMsg'); if (!m) return;
    if (txt) { m.textContent = txt; m.classList.add('show'); } else { m.textContent = ''; m.classList.remove('show'); }
  }

  /* ── 가이드 네모 배치: A4 비율, 화면 안에 꽉 차게 ── */
  function layoutGuide() {
    var stage = el('cgStage'), guide = el('cgGuide'), hint = el('cgHint');
    if (!stage || !guide) return;
    var r = stage.getBoundingClientRect();
    if (!r.width || !r.height) return;
    var ratio = st.orient === 'landscape' ? (1 / A4) : A4;   /* 너비 / 높이 */
    var padX = Math.max(16, Math.round(r.width * 0.075));
    var padTop = 56, padBottom = 20;
    var availW = Math.max(40, r.width - padX * 2);
    var availH = Math.max(40, r.height - padTop - padBottom);
    var gw = Math.min(availW, availH * ratio);
    var gh = gw / ratio;
    var left = Math.round((r.width - gw) / 2);
    var top = Math.round(padTop + (availH - gh) / 2);
    guide.style.width = Math.round(gw) + 'px';
    guide.style.height = Math.round(gh) + 'px';
    guide.style.left = left + 'px';
    guide.style.top = top + 'px';
    if (hint) hint.style.top = Math.max(8, top - 44) + 'px';
    var o = el('cgOrient');
    if (o) o.textContent = st.orient === 'landscape' ? '↕ 세로' : '↔ 가로';
  }

  function toggleOrient() {
    st.orient = st.orient === 'landscape' ? 'portrait' : 'landscape';
    try { sessionStorage.setItem(ORIENT_KEY, st.orient); } catch (e) {}
    layoutGuide();
  }

  function stopStream(stream) {
    if (!stream) return;
    try { stream.getTracks().forEach(function (t) { try { t.stop(); } catch (e) {} }); } catch (e) {}
  }
  function stopCamera() {
    stopStream(st.stream);
    st.stream = null;
    var v = el('cgVideo');
    if (v) { try { v.pause(); } catch (e) {} try { v.srcObject = null; } catch (e) {} }
  }

  function showLiveUI() {
    st.previewMode = false;
    var prev = el('cgPreview'); if (prev) prev.classList.remove('show');
    var fb = el('cgFallback'); if (fb) fb.classList.remove('show');
    var bottom = el('cgBottom'); if (bottom) bottom.style.display = '';
    var rowL = el('cgRowLive'), rowP = el('cgRowPreview');
    if (rowL) rowL.hidden = false;
    if (rowP) rowP.hidden = true;
    var guide = el('cgGuide'), hint = el('cgHint'), vid = el('cgVideo');
    if (guide) guide.style.display = '';
    if (hint) hint.style.display = '';
    if (vid) vid.style.display = '';
    var sh = el('cgShutter'); if (sh) sh.disabled = false;
    setMsg('');
  }

  /* getUserMedia 실패 이름(err.name) → 한국어 한 줄 원인 */
  function reasonText(name) {
    var nm = name || '';
    if (!nm || nm === 'TypeError' || nm === 'NotSupportedError') return '앱 내 브라우저가 실시간 카메라를 지원하지 않아요';
    if (nm === 'NotAllowedError' || nm === 'PermissionDeniedError') {
      return (inFrame() || isEmbedded()) ? '앱 내 브라우저가 카메라 권한을 막고 있어요' : '카메라 권한이 꺼져 있어요. 브라우저 설정에서 카메라를 허용해 주세요';
    }
    if (nm === 'NotFoundError' || nm === 'DevicesNotFoundError' || nm === 'OverconstrainedError') return '이 기기에 카메라가 없거나 열 수 없어요';
    if (nm === 'NotReadableError' || nm === 'TrackStartError') return '다른 앱이 카메라를 사용 중이에요';
    if (nm === 'SecurityError') return '보안 연결(HTTPS)이 아니라서 카메라를 열 수 없어요';
    if (nm === 'AbortError') return '카메라를 여는 중에 멈췄어요';
    return '카메라를 열지 못했어요 (' + nm + ')';
  }

  function showFallbackUI() {
    var fb = el('cgFallback'); if (fb) fb.classList.add('show');
    var guide = el('cgGuide'), hint = el('cgHint'), vid = el('cgVideo');
    if (guide) guide.style.display = 'none';
    if (hint) hint.style.display = 'none';
    if (vid) vid.style.display = 'none';
    var bottom = el('cgBottom'); if (bottom) bottom.style.display = 'none';
    var why = el('cgFbWhy');
    if (why) {
      var t = reasonText(st.lastErr);
      why.textContent = t;
      if (t) why.classList.add('show'); else why.classList.remove('show');
    }
    var desc = el('cgFbDesc');
    if (desc) desc.textContent = (st.opts && st.opts.kind) === 'doc'
      ? '아래 버튼을 손가락으로 누르면 기본 카메라나 앨범에서 서류 사진을 고를 수 있어요.'
      : '아래 버튼을 손가락으로 누르면 기본 카메라나 앨범에서 사진을 고를 수 있어요.';
  }

  /* ── 페이지의 기존 <input> 설정(accept·capture·multiple)을 이어 받아 우리 입력에 맞춘다 ── */
  function syncFileInputs() {
    var o = st.opts || {};
    var camPage = o.fallbackInputId ? el(o.fallbackInputId) : null;
    var galPage = o.galleryInputId ? el(o.galleryInputId) : null;
    var camIn = el('cgFbCamInput'), galIn = el('cgFbGalInput'), albIn = el('cgAlbumInput');
    var camAccept = (camPage && camPage.getAttribute('accept')) || (galPage && galPage.getAttribute('accept')) || 'image/*';
    var camCap = (camPage && camPage.getAttribute('capture')) || 'environment';
    var galAccept = (galPage && galPage.getAttribute('accept')) || (camPage && camPage.getAttribute('accept')) || 'image/*,application/pdf';
    var camMulti = !!(camPage && camPage.hasAttribute('multiple'));
    var galMulti = !!(galPage && galPage.hasAttribute('multiple'));
    if (camIn) {
      camIn.setAttribute('accept', camAccept);
      camIn.setAttribute('capture', camCap);
      if (camMulti) camIn.setAttribute('multiple', ''); else camIn.removeAttribute('multiple');
    }
    [galIn, albIn].forEach(function (g) {
      if (!g) return;
      g.setAttribute('accept', galAccept);
      g.removeAttribute('capture');
      if (galMulti) g.setAttribute('multiple', ''); else g.removeAttribute('multiple');
    });
  }

  /* ── 기본 카메라·앨범 input 에서 파일을 고른 순간: 오버레이 닫고 onFile(file) ── */
  function onPicked(inp) {
    var files = [];
    try { files = Array.prototype.slice.call(inp.files || []); } catch (e) { files = (inp.files && inp.files[0]) ? [inp.files[0]] : []; }
    try { inp.value = ''; } catch (e) {}
    if (!files.length) return;
    var cb = st.opts && st.opts.onFile;
    close();
    if (typeof cb !== 'function') return;
    for (var i = 0; i < files.length; i++) {
      try { cb(files[i]); } catch (e) { setTimeout(function (err) { throw err; }, 0, e); }
    }
  }

  /* ── 카메라 켜기 ── */
  function startCamera() {
    showLiveUI();
    layoutGuide();
    st.lastErr = '';
    if (!navigator.mediaDevices || typeof navigator.mediaDevices.getUserMedia !== 'function') {
      st.lastErr = '';
      cannotUseCamera('');
      return;
    }
    var md = navigator.mediaDevices;
    var tries = [
      { video: { facingMode: { ideal: 'environment' }, width: { ideal: 1920 }, height: { ideal: 1440 } }, audio: false },
      { video: { facingMode: 'environment' }, audio: false },
      { video: true, audio: false }
    ];
    var i = 0;
    function attempt() {
      if (!st.open) return;
      var p;
      try { p = md.getUserMedia(tries[i]); } catch (e) { st.lastErr = (e && e.name) || ''; cannotUseCamera(st.lastErr); return; }
      if (!p || typeof p.then !== 'function') { st.lastErr = ''; cannotUseCamera(''); return; }
      p.then(function (stream) {
        if (!st.open) { stopStream(stream); return; }
        st.stream = stream;
        var v = el('cgVideo');
        if (!v) { stopStream(stream); return; }
        try { v.muted = true; v.setAttribute('playsinline', ''); v.srcObject = stream; } catch (e) {}
        var pp = null;
        try { pp = v.play(); } catch (e) {}
        if (pp && typeof pp.catch === 'function') pp.catch(function () {});
        var sh = el('cgShutter'); if (sh) sh.disabled = false;
        layoutGuide();
      }).catch(function (err) {
        var nm = (err && err.name) || '';
        st.lastErr = nm;
        /* 설정이 안 맞을 때(OverconstrainedError·TypeError)만 더 느슨한 설정으로 한 번 더 시도.
           권한 거부·장치 없음·사용 중은 다시 시도해도 같으므로 바로 보조 화면으로 */
        if (nm === 'OverconstrainedError' || nm === 'ConstraintNotSatisfiedError' || nm === 'TypeError') {
          i += 1;
          if (i < tries.length) { attempt(); return; }
        }
        cannotUseCamera(nm);
      });
    }
    attempt();
  }

  function cannotUseCamera(errName) {
    if (!st.open) return;
    if (errName !== undefined && errName !== null) st.lastErr = errName;
    stopCamera();
    showFallbackUI();
    /* 2027-01-01b: 여기서 하던 비동기 autoFallback clickInput() 은 user-gesture 차단을 일으켜 없앴다.
       보조 화면 버튼은 <label>+투명 <input type=file> 이라 손가락으로 누르면 그대로 열린다. */
  }

  /* ── 촬영: 가이드 안쪽(+약간 여유)만 고해상도 JPEG 로 ── */
  function capture() {
    var v = el('cgVideo'), stage = el('cgStage'), guide = el('cgGuide');
    if (!v || !stage || !guide) return;
    if (!v.videoWidth || !v.videoHeight || v.readyState < 2) {
      /* 영상 첫 프레임이 아직 안 옴 — 잠깐 뒤 다시 누르도록 안내 */
      var c0 = el('cgShutter'); if (c0) c0.disabled = true;
      setMsg('카메라 화면 준비 중… 잠시만요');
      setTimeout(function () {
        var c1 = el('cgShutter'); if (c1) c1.disabled = false;
        if (st.open && !st.previewMode) {
          var vv = el('cgVideo');
          if (vv && vv.videoWidth && vv.readyState >= 2) setMsg(''); else setMsg('카메라 화면이 아직 안 보여요. 다시 눌러 주세요.');
        }
      }, 450);
      return;
    }
    var sr = stage.getBoundingClientRect();
    var gr = guide.getBoundingClientRect();
    var vw = v.videoWidth, vh = v.videoHeight;
    var scale = Math.max(sr.width / vw, sr.height / vh);
    var offX = (sr.width - vw * scale) / 2;
    var offY = (sr.height - vh * scale) / 2;
    var gx = gr.left - sr.left, gy = gr.top - sr.top;
    var mx = gr.width * MARGIN, my = gr.height * MARGIN;
    var sx = (gx - mx - offX) / scale;
    var sy = (gy - my - offY) / scale;
    var ex = (gx + gr.width + mx - offX) / scale;
    var ey = (gy + gr.height + my - offY) / scale;
    sx = Math.max(0, sx); sy = Math.max(0, sy);
    ex = Math.min(vw, ex); ey = Math.min(vh, ey);
    var sw = ex - sx, sh = ey - sy;
    if (!(sw >= 32 && sh >= 32)) { sx = 0; sy = 0; sw = vw; sh = vh; }
    var dw = Math.max(1, Math.round(sw)), dh = Math.max(1, Math.round(sh));
    if (dw > MAX_SIDE || dh > MAX_SIDE) {
      var k = MAX_SIDE / Math.max(dw, dh);
      dw = Math.max(1, Math.round(dw * k)); dh = Math.max(1, Math.round(dh * k));
    }
    var c = document.createElement('canvas');
    c.width = dw; c.height = dh;
    var ctx = c.getContext('2d');
    try { ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, dw, dh); } catch (e) {}
    try { if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'high'; } catch (e) {}
    try { ctx.drawImage(v, sx, sy, sw, sh, 0, 0, dw, dh); } catch (e) {
      setMsg('촬영하지 못했어요. 다시 눌러 주세요.');
      return;
    }
    stopCamera();   /* 촬영한 순간 카메라 해제 */
    canvasToBlob(c, function (blob) {
      if (!blob) { setMsg('사진을 만들지 못했어요. 다시 찍어 주세요.'); startCamera(); return; }
      st.blob = blob;
      st.fileName = makeName();
      showPreview(blob);
    });
  }

  function makeName() {
    var d = new Date();
    function p2(n) { return (n < 10 ? '0' : '') + n; }
    return 'cam_' + d.getFullYear() + p2(d.getMonth() + 1) + p2(d.getDate()) + '_' + p2(d.getHours()) + p2(d.getMinutes()) + p2(d.getSeconds()) + '.jpg';
  }

  function canvasToBlob(c, cb) {
    var done = false;
    function fin(b) { if (done) return; done = true; cb(b); }
    try {
      if (c.toBlob) {
        c.toBlob(function (b) { fin(b); }, 'image/jpeg', JPG_Q);
        setTimeout(function () { if (!done) { try { fin(dataUrlToBlob(c.toDataURL('image/jpeg', JPG_Q))); } catch (e) { fin(null); } } }, 1500);
      } else {
        fin(dataUrlToBlob(c.toDataURL('image/jpeg', JPG_Q)));
      }
    } catch (e) { fin(null); }
  }

  function dataUrlToBlob(dataUrl) {
    try {
      var parts = dataUrl.split(',');
      var mime = (parts[0].match(/:(.*?);/) || [])[1] || 'image/jpeg';
      var bin = atob(parts[1]);
      var arr = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      return new Blob([arr], { type: mime });
    } catch (e) { return null; }
  }

  function showPreview(blob) {
    st.previewMode = true;
    if (st.previewUrl) { try { URL.revokeObjectURL(st.previewUrl); } catch (e) {} st.previewUrl = ''; }
    var url = '';
    try { url = URL.createObjectURL(blob); } catch (e) { url = ''; }
    st.previewUrl = url;
    var img = el('cgPreviewImg');
    if (img && url) img.src = url;
    var prev = el('cgPreview'); if (prev) prev.classList.add('show');
    var guide = el('cgGuide'), hint = el('cgHint'), vid = el('cgVideo');
    if (guide) guide.style.display = 'none';
    if (hint) hint.style.display = 'none';
    if (vid) vid.style.display = 'none';
    setMsg('');
    var rowL = el('cgRowLive'), rowP = el('cgRowPreview');
    if (rowL) rowL.hidden = true;
    if (rowP) rowP.hidden = false;
  }

  function retake() {
    if (st.previewUrl) { try { URL.revokeObjectURL(st.previewUrl); } catch (e) {} st.previewUrl = ''; }
    st.blob = null;
    var img = el('cgPreviewImg'); if (img) img.removeAttribute('src');
    startCamera();
  }

  function usePhoto() {
    if (!st.blob) return;
    var file;
    try { file = new File([st.blob], st.fileName || makeName(), { type: 'image/jpeg' }); }
    catch (e) {
      var b = st.blob;
      try { b.name = st.fileName || makeName(); } catch (e2) {}
      file = b;
    }
    var cb = st.opts && st.opts.onFile;
    var info = { width: 0, height: 0 };
    close();
    if (typeof cb === 'function') {
      try { cb(file, info); } catch (e) { setTimeout(function () { throw e; }, 0); }
    }
  }

  /* ── 열기/닫기 ── */
  function open(opts) {
    opts = opts || {};
    ensureBuilt();
    if (st.open) close(true);
    st.opts = opts;
    st.open = true;
    st.blob = null;
    st.previewMode = false;
    st.lastErr = '';
    var t = el('cgTitle'); if (t) t.textContent = opts.title || '📷 스캔';
    var h = el('cgHint'); if (h) h.textContent = opts.hint || '네모 안에 서류를 맞춰 주세요';
    var ov = el('cgOverlay');
    ov.classList.add('cg-open');
    try { document.documentElement.style.overflow = 'hidden'; } catch (e) {}
    syncFileInputs();
    layoutGuide();
    startCamera();
    var o = el('cgOrient'); if (o) o.textContent = st.orient === 'landscape' ? '↕ 세로' : '↔ 가로';
  }

  function close(silent) {
    if (!st.open) return;
    st.open = false;
    stopCamera();
    if (st.previewUrl) { try { URL.revokeObjectURL(st.previewUrl); } catch (e) {} st.previewUrl = ''; }
    st.blob = null;
    st.previewMode = false;
    var ov = el('cgOverlay'); if (ov) ov.classList.remove('cg-open');
    var img = el('cgPreviewImg'); if (img) img.removeAttribute('src');
    var prev = el('cgPreview'); if (prev) prev.classList.remove('show');
    var fb = el('cgFallback'); if (fb) fb.classList.remove('show');
    var why = el('cgFbWhy'); if (why) { why.classList.remove('show'); why.textContent = ''; }
    var bottom = el('cgBottom'); if (bottom) bottom.style.display = '';
    setMsg('');
    try { document.documentElement.style.overflow = ''; } catch (e) {}
    if (!silent) { try { var a = document.activeElement; if (a && a.blur) a.blur(); } catch (e) {} }
  }

  window.CamGuide = {
    open: open,
    close: function () { close(); },
    isOpen: function () { return !!st.open; },
    version: '2027-01-01b'
  };
})();
