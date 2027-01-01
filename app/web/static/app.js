/* ---------- Minimal Geometric SVG Brand Mark & Icons (Zero Emojis) ---------- */
let _vaiLogoSeq = 0;
function vaiLogoSVG(h = 34) {
  const w = Math.round(h * 2.55);
  return `<svg width="${w}" height="${h}" viewBox="0 0 110 44" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M8 7L24 37L40 7" stroke="currentColor" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M48 37L65 6L82 37" stroke="var(--cyan)" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="65" cy="27.5" r="3.4" fill="var(--cyan)"/>
    <path d="M97 7V37" stroke="currentColor" stroke-width="4.6" stroke-linecap="round"/>
  </svg>`;
}
function devCreditHTML(compact = false) {
  return `<div class="vai-dev-credit${compact ? ' compact' : ''}" role="contentinfo" aria-label="علي سامي Developed by Ali Sami">
    <div class="vai-dev-credit-inner">
      <span class="vai-dev-text"><span class="vai-dev-name">علي سامي</span> <span class="vai-dev-lbl" dir="ltr">Developed by Ali Sami</span></span>
    </div>
  </div>`;
}

const ICONS = {
  dashboard: '<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="5" rx="2"/><rect x="13" y="10" width="8" height="11" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/>',
  students: '<circle cx="10" cy="7" r="3.5"/><path d="M3 20c0-3.8 3.2-6 7-6s7 2.2 7 6"/><circle cx="18" cy="8.5" r="2.5"/><path d="M18 14c2.1.4 3.5 1.8 3.5 5"/>',
  subjects: '<rect x="4" y="3" width="16" height="18" rx="2.5"/><path d="M8 3v18M11 8.5h6M11 13h6"/>',
  materials: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
  sections: '<rect x="3.5" y="4" width="7" height="7" rx="1.8"/><rect x="13.5" y="4" width="7" height="7" rx="1.8"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.8"/>',
  lectures: '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4M8 15h5"/>',
  attendance: '<path d="M12 12v8"/><path d="M7.5 11.5a4.5 4.5 0 0 1 9 0v3"/><path d="M4.5 11.5a7.5 7.5 0 0 1 15 0v2"/><circle cx="12" cy="11.5" r="1.5"/>',
  reports: '<path d="M4 20h16M7 20v-7M12 20V7M17 20v-10"/>',
  accounts: '<path d="M12 3l7.5 3v6c0 4.5-3.5 7.5-7.5 9-4-1.5-7.5-4.5-7.5-9V6L12 3z"/><path d="M9 12.2l2 2 4-4"/>',
  settings: '<circle cx="12" cy="12" r="3.5"/><path d="M12 3v2.5M12 18.5V21M3 12h2.5M18.5 12H21M5.6 5.6l1.8 1.8M16.6 16.6l1.8 1.8M18.4 5.6l-1.8 1.8M7.4 16.6l-1.8 1.8"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M18.7 5.3l-1.8 1.8M7.1 16.9l-1.8 1.8"/>',
  moon: '<path d="M16 4.5A7.5 7.5 0 1 0 19.5 17 6 6 0 0 1 16 4.5z"/>',
  camera: '<path d="M4 8.5A2.5 2.5 0 0 1 6.5 6h2l1.4-2h4.2l1.4 2h2A2.5 2.5 0 0 1 20 8.5v9a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 17.5z"/><circle cx="12" cy="13" r="3.5"/>',
  nfc: '<rect x="4" y="5" width="16" height="14" rx="2.5"/><path d="M9 9.5a3.5 3.5 0 0 1 0 5"/><path d="M12 8a6 6 0 0 1 0 8"/><path d="M15 6.5a8.5 8.5 0 0 1 0 11"/>',
  shield: '<path d="M12 3l7 3v5c0 4.5-3 8.2-7 9.8C8 19.2 5 15.5 5 11V6l7-3z"/><path d="M9.5 12l1.8 1.8L15 10"/>',
  bolt: '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>',
  send: '<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>',
  building: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M9 7h1M14 7h1M9 11h1M14 11h1M9 15h1M14 15h1M9 21v-3h6v3"/>',
  calendar: '<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
  clock: '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>',
  pin: '<path d="M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="2.5"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
  power: '<path d="M18.36 6.64a9 9 0 1 1-12.73 0"/><line x1="12" y1="2" x2="12" y2="12"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>',
  image: '<rect x="3" y="3" width="18" height="18" rx="2.5"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/>',
  check: '<polyline points="20 6 9 17 4 12"/>',
  bell: '<path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/>',
  phone: '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><line x1="11" y1="18" x2="13" y2="18"/>',
  qr: '<rect x="3" y="3" width="7" height="7" rx="1.2"/><rect x="14" y="3" width="7" height="7" rx="1.2"/><rect x="3" y="14" width="7" height="7" rx="1.2"/><path d="M14 14h3v3h-3zM18 14h3v3M14 18v3h3M18 18h3v3"/>',
  plus: '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>',
  trash: '<polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>',
  face: '<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><circle cx="9" cy="10" r="1"/><circle cx="15" cy="10" r="1"/><path d="M9 15c.8 1 2 1.5 3 1.5s2.2-.5 3-1.5"/>',
  exam: '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4.5h6a1 1 0 0 0 1-1V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v.5a1 1 0 0 0 1 1z"/><path d="M9 11h6M9 15l2 2 4-4"/>',
};
function icon(name, size = 18) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">${ICONS[name] || ''}</svg>`;
}

/* ---------- Lazy QR Decoder Loader (saves 256 KB on initial load) ---------- */
function ensureJsQR() {
  if (typeof window.jsQR === 'function') return Promise.resolve();
  if (window._jsQrPromise) return window._jsQrPromise;
  window._jsQrPromise = new Promise((resolve, reject) => {
    const sc = document.createElement('script');
    sc.src = '/static/jsQR.js';
    sc.onload = resolve;
    sc.onerror = () => reject(new Error('Failed to load QR decoder'));
    document.head.appendChild(sc);
  });
  return window._jsQrPromise;
}

/* ---------- Lazy Face Recognition Loader (@vladmandic/face-api, CDN-First on Web + Local Offline Fallback) ---------- */
const FACE_API_LOCAL = '/static/face/face-api.js';
const FACE_MODEL_LOCAL = '/static/face/model/';
const FACE_API_CDN = 'https://cdn.jsdelivr.net/npm/@vladmandic/face-api@1/dist/face-api.js';
const FACE_MODEL_URL = 'https://cdn.jsdelivr.net/npm/@vladmandic/face-api@1/model/';
function _isLocalHost() {
  const h = (location.hostname || '').toLowerCase();
  return h === 'localhost' || h === '127.0.0.1' || h === '[::1]' || h.endsWith('.local');
}
function _shouldMirrorTrack(stream, preferredFacing = 'user') {
  try {
    const fm = stream?.getVideoTracks?.()?.[0]?.getSettings?.()?.facingMode;
    if (fm === 'environment') return false;
    if (fm === 'user') return true;
  } catch (_) {}
  return preferredFacing !== 'environment';
}
function _getFaceMirrorPref() {
  try { return localStorage.getItem('vai_face_mirror') || 'auto'; } catch (_) { return 'auto'; }
}
function _applyFaceScannerMirror(video, stream) {
  if (!video) return false;
  const pref = _getFaceMirrorPref();
  const mirrored = pref === 'on' ? true : (pref === 'off' ? false : _shouldMirrorTrack(stream, 'user'));
  video.classList.toggle('cam-mirrored', mirrored);
  return mirrored;
}
function toggleFaceScannerMirror() {
  const video = document.getElementById('face-video');
  const cur = video ? video.classList.contains('cam-mirrored') : (_getFaceMirrorPref() !== 'off');
  const next = !cur;
  try { localStorage.setItem('vai_face_mirror', next ? 'on' : 'off'); } catch (_) {}
  if (video) video.classList.toggle('cam-mirrored', next);
  const btn = document.getElementById('face-mirror-btn');
  if (btn) btn.setAttribute('aria-pressed', next ? 'true' : 'false');
}
function prewarmFaceApi(delayMs = 350) {
  if (window._faceModelsReady || window._faceModelsPromise || navigator.onLine === false) return;
  const run = () => {
    if (!window._faceModelsReady && !window._faceModelsPromise) {
      ensureFaceApi().catch(() => {});
    }
  };
  if (delayMs <= 0) {
    run();
  } else if (typeof requestIdleCallback === 'function') {
    setTimeout(() => requestIdleCallback(run, { timeout: 1500 }), delayMs);
  } else {
    setTimeout(run, delayMs);
  }
}
function ensureFaceApi(onStatus) {
  if (window._faceModelsReady && typeof window.faceapi !== 'undefined') return Promise.resolve();
  if (onStatus) {
    window._faceStatusListeners = window._faceStatusListeners || new Set();
    window._faceStatusListeners.add(onStatus);
    if (window._faceLastStatus) {
      try { onStatus(window._faceLastStatus); } catch (_) {}
    }
  }
  if (window._faceModelsPromise) return window._faceModelsPromise;
  const ar = state.lang === 'ar';
  const emit = (msg) => {
    window._faceLastStatus = msg;
    if (window._faceStatusListeners) {
      for (const fn of window._faceStatusListeners) {
        try { fn(msg); } catch (_) {}
      }
    }
  };
  emit(ar ? 'جارٍ تحميل محرك بصمة الوجه...' : 'Loading Face ID engine...');
  const preferLocal = _isLocalHost() || navigator.onLine === false;
  const scriptOrder = preferLocal ? [FACE_API_LOCAL, FACE_API_CDN] : [FACE_API_CDN, FACE_API_LOCAL];
  const modelOrder = preferLocal ? [FACE_MODEL_LOCAL, FACE_MODEL_URL] : [FACE_MODEL_URL, FACE_MODEL_LOCAL];
  const withTimeout = (promise, ms, label) => new Promise((res, rej) => {
    const t = setTimeout(() => rej(new Error(label || 'Timeout')), ms);
    promise.then(v => { clearTimeout(t); res(v); }, e => { clearTimeout(t); rej(e); });
  });
  window._faceModelsPromise = new Promise((resolve, reject) => {
    const loadFrom = async (baseUrl) => {
      const p = Promise.all([
        window.faceapi.nets.tinyFaceDetector.loadFromUri(baseUrl),
        window.faceapi.nets.faceLandmark68TinyNet.loadFromUri(baseUrl),
        window.faceapi.nets.faceRecognitionNet.loadFromUri(baseUrl),
      ]);
      // Don't hang indefinitely on a slow CDN; fall back to local models
      return baseUrl.startsWith('http') ? withTimeout(p, 12000, 'Face model CDN timeout') : p;
    };
    const loadModels = async () => {
      try {
        emit(ar ? 'جارٍ تهيئة نماذج التعرف على الوجه...' : 'Loading Face ID models...');
        const tf = window.faceapi?.tf;
        const backendInit = (async () => {
          if (!tf) return;
          try { if (typeof tf.removeBackend === 'function') tf.removeBackend('wasm'); } catch (_) {}
          if (typeof tf.setBackend === 'function') {
            try {
              await tf.setBackend('webgl');
              await tf.ready();
            } catch (_) {
              try {
                await tf.setBackend('cpu');
                await tf.ready();
              } catch (__) {}
            }
          }
        })();
        await backendInit;
        let loaded = false;
        let lastErr = null;
        for (const base of modelOrder) {
          try {
            await loadFrom(base);
            loaded = true;
            break;
          } catch (e) { lastErr = e; }
        }
        if (!loaded) throw (lastErr || new Error('Failed to load Face ID models'));
        // Tiny detector warm-up only (running full ResNet faceRecognitionNet during prewarm freezes Chrome/mobile UI)
        try {
          const tinyC = document.createElement('canvas');
          tinyC.width = 64; tinyC.height = 64;
          await window.faceapi.detectSingleFace(tinyC, new window.faceapi.TinyFaceDetectorOptions({ inputSize: 160 }));
        } catch (_) {}
        window._faceModelsReady = true;
        emit(ar ? 'محرك بصمة الوجه جاهز' : 'Face ID engine ready');
        window._faceStatusListeners = new Set();
        resolve();
      } catch (err) {
        window._faceModelsPromise = null;
        window._faceLastStatus = null;
        window._faceStatusListeners = new Set();
        reject(err);
      }
    };
    if (typeof window.faceapi !== 'undefined') { loadModels(); return; }
    const loadScript = (idx) => {
      const src = scriptOrder[idx];
      const sc = document.createElement('script');
      let settled = false;
      let timer = null;
      const failNext = () => {
        if (settled) return;
        settled = true;
        if (timer) clearTimeout(timer);
        sc.remove();
        if (idx + 1 < scriptOrder.length) { loadScript(idx + 1); return; }
        window._faceModelsPromise = null;
        window._faceLastStatus = null;
        window._faceStatusListeners = new Set();
        reject(new Error(ar ? 'تعذّر تحميل مكتبة بصمة الوجه (تأكد من الاتصال بالإنترنت).' : 'Failed to load Face ID library.'));
      };
      sc.src = src;
      sc.async = true;
      if (src.startsWith('http')) {
        sc.crossOrigin = 'anonymous';
        timer = setTimeout(failNext, 7000);
      }
      sc.onload = () => {
        if (settled) return;
        settled = true;
        if (timer) clearTimeout(timer);
        loadModels();
      };
      sc.onerror = failNext;
      document.head.appendChild(sc);
    };
    loadScript(0);
  });
  return window._faceModelsPromise;
}
async function _fillCameraSelect(selId) {
  const sel = document.getElementById(selId);
  if (!sel || !navigator.mediaDevices?.enumerateDevices) return;
  try {
    const devs = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput');
    if (devs.length) {
      const cur = sel.value;
      sel.innerHTML = `<option value="">${state.lang === 'ar' ? 'الكاميرا الافتراضية' : 'Default Camera'}</option>` + devs.map((d, i) =>
        `<option value="${esc(d.deviceId)}" ${cur===d.deviceId?'selected':''}>${esc(d.label || ('Camera ' + (i + 1)))}</option>`
      ).join('');
    }
  } catch (_) {}
}
function _euclidDist(a, b) {
  let sum = 0;
  for (let i = 0; i < 128; i++) {
    const d = a[i] - b[i];
    sum += d * d;
  }
  return Math.sqrt(sum);
}

/* ---------- State & API Helper ---------- */
const state = { user: null, page: 'dashboard', activeLectureId: null, attendanceTab: 'scanner', accountsTab: 'users', scanMode: 'camera' };
const esc = s => String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
function _localDateISO(offsetDays = 0) {
  const d = new Date(Date.now() + offsetDays * 86400000);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}
const jsAttr = s => esc(JSON.stringify(String(s ?? '')));
const hasPerm = (...ps) => !!state.user && ps.every(p => state.user.permissions.includes(p));
const hasAny = (...ps) => !!state.user && ps.some(p => state.user.permissions.includes(p));
function resetSessionState() {
  if (typeof _autoSyncTimer !== 'undefined' && _autoSyncTimer) { clearInterval(_autoSyncTimer); _autoSyncTimer = null; }
  if (typeof _stuNotifPollTimer !== 'undefined' && _stuNotifPollTimer) { clearInterval(_stuNotifPollTimer); _stuNotifPollTimer = null; }
  if (typeof stopQrCamera === 'function') stopQrCamera();
  if (typeof stopFaceScanner === 'function') stopFaceScanner();
  if (typeof stopFaceEnrollCam === 'function') stopFaceEnrollCam();
  if (typeof stopNfcReader === 'function') stopNfcReader();
  if (typeof stopAuthQrCam === 'function') stopAuthQrCam();
  if (typeof stopAuthFaceCam === 'function') stopAuthFaceCam();
  document.getElementById('app-shell')?.classList.remove('student-app');
  document.body.classList.remove('student-mode');
  const mbell = document.getElementById('mobile-bell-btn');
  if (mbell) mbell.style.display = 'none';
  if (typeof setUnreadBadge === 'function') setUnreadBadge(0);
  state.user = null;
  state.activeLectureId = null;
  state.selDeptId = null;
  state.selDeptName = '';
  state.selSecId = null;
  state.selSecName = '';
  state.navDepts = [];
  state.navSecs = [];
  state.navExpandedDeptId = null;
  state.deptMenuOpen = false;
  state.authTab = 'staff';
  window._subjectsCache = [];
  window._sectionsCache = [];
  window._deptsCache = [];
  window._colRows = [];
  window._colDetCache = {};
  window._matRows = [];
}

function localizeMsg(msg) {
  if (!msg || state.lang !== 'ar') return String(msg ?? '');
  const s = String(msg).trim();
  const exact = {
    'This section already has a lecture during that time.': 'هذه الشعبة لديها محاضرة مسجلة بالفعل في نفس هذا الوقت.',
    'End time must be after start time.': 'يجب أن يكون وقت النهاية بعد وقت البداية.',
    'Closed lectures cannot be edited.': 'لا يمكن تعديل محاضرة مغلقة.',
    'Select a subject.': 'يرجى اختيار المادة الدراسية.',
    'Select a section.': 'يرجى اختيار الشعبة.',
    'Invalid username or password.': 'اسم المستخدم أو كلمة المرور غير صحيحة.',
    'Enter your username and password.': 'يرجى إدخال اسم المستخدم وكلمة المرور.',
    'This account is disabled. Contact your administrator.': 'هذا الحساب معطّل. يرجى التواصل مع المدير.',
    'Passwords do not match.': 'كلمتا المرور غير متطابقتين.',
    'Password must be at least 8 characters.': 'يجب أن تتكون كلمة المرور من 8 أحرف على الأقل.',
    'Use a mix of letters, numbers or symbols.': 'استخدم مزيجًا من الأحرف والأرقام أو الرموز.',
    'This section already exists in the department.': 'هذه الشعبة موجودة مسبقًا في نفس القسم.',
    'This section has lectures. Delete its lectures first.': 'تحتوي هذه الشعبة على محاضرات. احذف محاضراتها أولًا.',
    'This subject has lectures. Delete its lectures first.': 'تحتوي هذه المادة على محاضرات. احذف محاضراتها أولًا.',
    'This NFC card UID is already linked to another student.': 'بطاقة الـ NFC هذه مرتبطة بطالب آخر بالفعل.',
    'Tap a valid NFC card or enter NFC UID.': 'قرّب بطاقة NFC أو أدخل معرف البطاقة.',
    'Invalid or tampered NFC NDEF signature.': 'توقيع بطاقة NFC غير صالح.',
    'You cannot disable your own account.': 'لا يمكنك تعطيل حسابك الشخصي.',
    'You cannot delete your own account.': 'لا يمكنك حذف حسابك الشخصي.',
    'You cannot change your own role.': 'لا يمكنك تغيير دورك الشخصي.',
    'Your session has expired. Please sign in again.': 'انتهت صلاحية الجلسة. يرجى تسجيل الدخول مجددًا.',
    'Current password is incorrect.': 'كلمة المرور الحالية غير صحيحة.',
    'An unexpected server error occurred.': 'حدث خطأ غير متوقع في الخادم.',
    'Request failed': 'تعذّر تنفيذ الطلب.',
    'Scan or enter your VAI Student QR Code.': 'امسح بطاقة الحضور (QR) أو الصق رمزها.',
    'Invalid QR code. Please scan your official VAI Student Attendance Card.': 'رمز QR غير صالح. يرجى مسح بطاقة حضور VAI الرسمية.',
    'QR signature verification failed. Please use a valid VAI card.': 'فشل التحقق من توقيع بطاقة QR. يرجى استخدام بطاقة VAI صالحة.',
    'Student record not found for this QR code.': 'لم يتم العثور على طالب مطابق لهذا الرمز.',
    'Student account is not active.': 'حساب هذا الطالب غير نشط حاليًا.',
    'Student saved.': 'تم حفظ بيانات الطالب بنجاح.',
    'Student removed.': 'تم حذف الطالب.',
    'Department name is required.': 'اسم القسم مطلوب.',
    'Section name is required.': 'اسم الشعبة مطلوب.',
    'A student with this number already exists.': 'يوجد طالب مسجّل بنفس الرقم الجامعي مسبقًا.',
    'Student number and full name are required.': 'الرقم الجامعي واسم الطالب الكامل مطلوبان.',
    'Subject saved.': 'تم حفظ المادة بنجاح.',
    'Subject deleted.': 'تم حذف المادة.',
    'Section saved.': 'تم حفظ الشعبة بنجاح.',
    'Section deleted.': 'تم حذف الشعبة.',
    'Lecture created.': 'تم إنشاء المحاضرة بنجاح.',
    'Lecture deleted.': 'تم حذف المحاضرة.',
    'Session is now LIVE.': 'تم فتح جلسة الحضور بنجاح.',
    'Session closed.': 'تم إنهاء الجلسة وتسجيل الغيابات.',
    'Account created.': 'تم إنشاء الحساب بنجاح.',
    'Account updated.': 'تم تحديث الحساب بنجاح.',
    'Account status updated.': 'تم تحديث حالة الحساب.',
    'Account deleted.': 'تم حذف الحساب.',
    'Password updated.': 'تم تحديث كلمة المرور بنجاح.',
    'Role saved.': 'تم حفظ الدور والصلاحيات بنجاح.',
    'Role deleted.': 'تم حذف الدور.',
    'Settings saved.': 'تم حفظ الإعدادات بنجاح.',
    'Signed out.': 'تم تسجيل الخروج.',
    'QR code copied.': 'تم نسخ رمز QR.',
    'Updated.': 'تم التحديث.',
    'Deleted.': 'تم الحذف.',
    'Administrator created. Please sign in.': 'تم إنشاء حساب المدير بنجاح. يمكنك تسجيل الدخول الآن.',
    'No active students in this section.': 'لا يوجد طلاب نشطون في هذه الشعبة.',
    'Select a lecture first.': 'يرجى اختيار محاضرة أولًا.',
  };
  if (exact[s]) return exact[s];
  let m;
  if ((m = s.match(/^Section (.+) is not assigned to ([A-Z0-9_-]+)\./i)))
    return `الشعبة (${m[1]}) غير مرتبطة بالمادة (${m[2]}). اربطها أولًا من صفحة المواد الدراسية.`;
  if ((m = s.match(/^Student ID (.+) already exists\.$/i)))
    return `الرقم الجامعي (${m[1]}) مسجّل مسبقًا.`;
  if ((m = s.match(/^Subject code (.+) already exists\.$/i)))
    return `رمز المادة (${m[1]}) مسجّل مسبقًا.`;
  if ((m = s.match(/^The username "(.+)" is already taken\.$/i)))
    return `اسم المستخدم (${m[1]}) مستخدم مسبقًا، اختر اسمًا آخر.`;
  if ((m = s.match(/^Too many failed attempts\. Try again in (\d+) minute/i)))
    return `عدد محاولات فاشلة كبير جدًا. حاول مجددًا بعد ${m[1]} دقيقة.`;
  if ((m = s.match(/^Imported (\d+) student\(s\) \((\d+) skipped\)\.$/i)))
    return `تم استيراد ${m[1]} طالب بنجاح (تم تخطي ${m[2]} مكرر).`;
  if ((m = s.match(/^Assigned (\d+) student\(s\)\.$/i)))
    return `تم ربط ${m[1]} طالب بالشعبة بنجاح.`;
  if ((m = s.match(/^You do not have permission to perform this action/i)))
    return s.includes('primary_administrator_protected')
      ? 'الحساب الرئيسي محمي ولا يمكن تعديله أو تعطيله أو حذفه من حساب آخر.'
      : 'ليس لديك الصلاحية اللازمة لتنفيذ هذا الإجراء.';
  return s;
}

function isStudentPortalContext() {
  const p = window.location.pathname.replace(/\/+$/, '');
  return p === '/student' || p.startsWith('/student/')
    || new URLSearchParams(window.location.search).get('student') === '1'
    || window.location.hash === '#student'
    || state.user?.role === 'Student';
}
async function api(path, opts = {}) {
  const method = opts.method || 'GET';
  const hdrs = { 'X-VAI-Study': state.studyMode || 'morning' };
  if (isStudentPortalContext()) hdrs['X-VAI-Portal'] = 'student';
  if (opts.body) hdrs['Content-Type'] = 'application/json';
  if (method !== 'GET') hdrs['X-VAI-CSRF'] = '1';
  const res = await fetch('/api' + path, {
    method,
    headers: hdrs,
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && !path.startsWith('/auth/login') && path !== '/auth/status') {
      resetSessionState(); showAuth();
    }
    throw new Error(localizeMsg(data.error || 'Request failed'));
  }
  return data;
}

const _vaiReducedMotion = () => window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function toast(msg, kind = 'info') {
  const cols = { info: 'var(--cyan)', success: 'var(--emerald)', warning: 'var(--amber)', error: 'var(--danger)' };
  const el = document.createElement('div');
  el.className = 'toast';
  el.style.borderColor = cols[kind] || cols.info;
  el.innerHTML = `<span class="dot" style="background:${cols[kind] || cols.info}"></span><span>${esc(localizeMsg(msg))}</span>`;
  document.getElementById('toast-host').appendChild(el);
  setTimeout(() => {
    if (_vaiReducedMotion()) { el.remove(); return; }
    el.classList.add('leaving');
    setTimeout(() => el.remove(), 220);
  }, 2800);
}

let _modalCloseTimer = null;
function openModal(title, bodyHTML, { wide = false } = {}) {
  const mb = document.getElementById('modal-backdrop');
  if (_modalCloseTimer) { clearTimeout(_modalCloseTimer); _modalCloseTimer = null; }
  mb.classList.remove('closing');
  const box = document.getElementById('modal-box');
  box.classList.toggle('wide', !!wide);
  const closeLbl = state.lang === 'ar' ? 'إغلاق' : 'Close';
  box.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px">
    <div id="modal-title" style="font-size:17px;font-weight:700">${esc(title)}</div>
    <button type="button" class="btn btn-ghost btn-sm" onclick="closeModal()">${closeLbl}</button>
  </div><div class="err-banner" id="modal-err" role="alert"></div>${bodyHTML}`;
  mb.classList.add('open');
}
function closeModal() {
  if (typeof _enrollNfcCtrl !== 'undefined' && _enrollNfcCtrl) { try { _enrollNfcCtrl.abort(); } catch (_) {} _enrollNfcCtrl = null; }
  if (typeof stopFaceEnrollCam === 'function') stopFaceEnrollCam();
  const mb = document.getElementById('modal-backdrop');
  if (!mb || !mb.classList.contains('open')) return;
  mb.classList.remove('open');
  if (_vaiReducedMotion()) { mb.classList.remove('closing'); return; }
  mb.classList.add('closing');
  if (_modalCloseTimer) clearTimeout(_modalCloseTimer);
  _modalCloseTimer = setTimeout(() => { mb.classList.remove('closing'); _modalCloseTimer = null; }, 165);
}
function modalError(msg) {
  const e = document.getElementById('modal-err');
  if (e) {
    e.textContent = localizeMsg(msg);
    e.classList.add('show');
    const box = e.closest('.modal-box') || e.closest('.modal');
    if (box) box.scrollTop = 0;
  }
}
document.getElementById('modal-backdrop').addEventListener('click', e => { if (e.target.id === 'modal-backdrop') closeModal(); });
window.addEventListener('keydown', e => {
  if (e.key === 'Escape' && document.getElementById('modal-backdrop')?.classList.contains('open')) {
    e.preventDefault();
    closeModal();
  }
});

function vaiConfirm(message, { title = null, confirmText = null, danger = true } = {}) {
  return new Promise(resolve => {
    const ar = state.lang === 'ar';
    const t = title || (ar ? 'تأكيد الإجراء' : 'Confirm Action');
    const okTxt = confirmText || (ar ? 'تأكيد الحذف' : 'Delete');
    const cancelTxt = ar ? 'إلغاء' : 'Cancel';
    const wrap = document.createElement('div');
    wrap.className = 'modal-backdrop open';
    wrap.style.zIndex = '80';
    wrap.innerHTML = `<div class="glass modal-box" role="alertdialog" aria-modal="true" style="max-width:410px;border-color:${danger?'rgba(248,113,113,0.42)':'rgba(56,189,248,0.42)'}">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:12px">
        <span class="dot" style="width:10px;height:10px;background:${danger?'var(--danger)':'var(--cyan)'}"></span>
        <div style="font-size:16px;font-weight:700">${esc(t)}</div>
      </div>
      <p style="color:var(--text-2);font-size:13.5px;line-height:1.6;margin-bottom:20px">${esc(message)}</p>
      <div style="display:flex;justify-content:flex-end;gap:8px">
        <button type="button" class="btn btn-ghost" data-act="no">${esc(cancelTxt)}</button>
        <button type="button" class="btn ${danger?'btn-danger':'btn-primary'}" data-act="yes">${esc(okTxt)}</button>
      </div>
    </div>`;
    const onKey = ev => { if (ev.key === 'Escape') { ev.preventDefault(); finish(false); } };
    const finish = val => { window.removeEventListener('keydown', onKey); wrap.remove(); resolve(val); };
    window.addEventListener('keydown', onKey);
    wrap.addEventListener('click', e => {
      if (e.target === wrap || e.target.dataset.act === 'no') finish(false);
      else if (e.target.dataset.act === 'yes') finish(true);
    });
    document.body.appendChild(wrap);
    wrap.querySelector('[data-act="no"]')?.focus();
  });
}

/* ---------- Theme ---------- */
function setTheme(name) {
  const mode = name === 'light' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', mode);
  try { localStorage.setItem('vai_theme', mode); } catch (_) {}
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', mode === 'dark' ? '#090b10' : '#f4f5f7');
  const ar = state.lang === 'ar';
  const btn = document.getElementById('theme-toggle-btn');
  if (btn) btn.innerHTML = mode === 'dark' ? `${icon('sun', 16)} ${ar ? 'المظهر الفاتح' : 'Light Mode'}` : `${icon('moon', 16)} ${ar ? 'المظهر الداكن' : 'Dark Mode'}`;
  const mbtn = document.getElementById('mobile-theme-btn');
  if (mbtn) mbtn.innerHTML = mode === 'dark' ? icon('sun', 16) : icon('moon', 16);
  const abtn = document.getElementById('auth-theme-btn');
  if (abtn) abtn.innerHTML = mode === 'dark' ? icon('sun', 15) : icon('moon', 15);
}
function toggleTheme() {
  const cur = document.documentElement.getAttribute('data-theme');
  setTheme(cur === 'dark' ? 'light' : 'dark');
}
document.getElementById('theme-toggle-btn').addEventListener('click', toggleTheme);

/* ---------- Charts (Animated SVG) ---------- */
function lineChartSVG(items, color) {
  if (!items || !items.length) return `<div class="muted" style="padding:70px 0;text-align:center">No attendance data yet</div>`;
  const W = 520, H = 185, ml = 34, mr = 14, mt = 14, mb = 24, pw = W - ml - mr, ph = H - mt - mb;
  const pts = items.map((d, i) => [ml + (items.length > 1 ? pw * i / (items.length - 1) : pw / 2), mt + ph * (1 - Math.min(100, Math.max(0, d.value || 0)) / 100)]);
  let dLine = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 1; i < pts.length; i++) {
    const mx = (pts[i - 1][0] + pts[i][0]) / 2;
    dLine += ` C ${mx} ${pts[i - 1][1]}, ${mx} ${pts[i][1]}, ${pts[i][0]} ${pts[i][1]}`;
  }
  const dArea = `${dLine} L ${pts[pts.length - 1][0]} ${mt + ph} L ${pts[0][0]} ${mt + ph} Z`;
  const gid = 'g' + Math.random().toString(36).slice(2, 7);
  const grid = [0, 50, 100].map(p => {
    const y = mt + ph * (1 - p / 100);
    return `<line x1="${ml}" y1="${y}" x2="${W - mr}" y2="${y}" stroke="var(--border)"/><text x="${ml - 6}" y="${y + 3}" text-anchor="end" font-size="9" fill="var(--muted)">${p}%</text>`;
  }).join('');
  const step = Math.max(1, Math.floor(items.length / 6));
  const labels = pts.map((pt, i) => (i % step === 0 || i === items.length - 1) ? `<text x="${pt[0]}" y="${H - 6}" text-anchor="middle" font-size="9" fill="var(--muted)">${esc(items[i].label)}</text>` : '').join('');
  const dots = pts.map(pt => `<circle cx="${pt[0]}" cy="${pt[1]}" r="3" fill="${color}"/>`).join('');
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" height="100%">
    <defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${color}" stop-opacity="0.34"/><stop offset="100%" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>
    ${grid}<path d="${dArea}" fill="url(#${gid})"/><path d="${dLine}" fill="none" stroke="${color}" stroke-width="2.4" stroke-linecap="round"/>${dots}${labels}
  </svg>`;
}

function barChartSVG(items, c1, c2) {
  if (!items || !items.length) return `<div class="muted" style="padding:70px 0;text-align:center">No data available</div>`;
  const W = 520, H = 185, ml = 34, mr = 14, mt = 18, mb = 24, pw = W - ml - mr, ph = H - mt - mb;
  const gid = 'b' + Math.random().toString(36).slice(2, 7);
  const slot = pw / items.length, bw = Math.min(36, Math.max(14, slot * 0.52));
  const bars = items.map((d, i) => {
    const val = Math.min(100, Math.max(0, d.value || 0));
    const bh = ph * (val / 100);
    const x = ml + slot * (i + 0.5) - bw / 2, y = mt + ph - bh;
    return `<rect x="${x}" y="${y}" width="${bw}" height="${Math.max(2, bh)}" rx="6" fill="url(#${gid})"/>
      <text x="${x + bw / 2}" y="${y - 5}" text-anchor="middle" font-size="9.5" fill="var(--text-2)">${Math.round(val)}%</text>
      <text x="${x + bw / 2}" y="${H - 6}" text-anchor="middle" font-size="9.5" fill="var(--muted)">${esc(String(d.label).slice(0, 9))}</text>`;
  }).join('');
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" height="100%">
    <defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${c1}"/><stop offset="100%" stop-color="${c2}" stop-opacity="0.72"/></linearGradient></defs>
    <line x1="${ml}" y1="${mt + ph}" x2="${W - mr}" y2="${mt + ph}" stroke="var(--border)"/>${bars}
  </svg>`;
}

/* ---------- VAI Motion Engine (Bézier Easing + NumberFlow + Magic UI + Motion + dnd kit) ---------- */
function _cubicBezier(p1x, p1y, p2x, p2y) {
  const cx = 3 * p1x, bx = 3 * (p2x - p1x) - cx, ax = 1 - cx - bx;
  const cy = 3 * p1y, by = 3 * (p2y - p1y) - cy, ay = 1 - cy - by;
  const sampleX = t => ((ax * t + bx) * t + cx) * t;
  const sampleY = t => ((ay * t + by) * t + cy) * t;
  const sampleDX = t => (3 * ax * t + 2 * bx) * t + cx;
  return x => {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    let t = x;
    for (let i = 0; i < 6; i++) {
      const dx = sampleDX(t);
      if (Math.abs(dx) < 1e-6) break;
      t -= (sampleX(t) - x) / dx;
    }
    t = Math.max(0, Math.min(1, t));
    return sampleY(t);
  };
}
const VaiEase = {
  out: _cubicBezier(0.22, 1, 0.36, 1),
  snappy: _cubicBezier(0.2, 0, 0, 1),
  emphasis: _cubicBezier(0.16, 1, 0.3, 1),
  smooth: _cubicBezier(0.4, 0, 0.2, 1),
  exit: _cubicBezier(0.4, 0, 1, 1),
};

function animateCounter(el, target, suffix = '', dec = 0) {
  const num = Number(target);
  const suf = suffix ? String(suffix) : '';
  if (!Number.isFinite(num)) { el.textContent = (target ?? '0') + suf; return; }
  const formatted = dec > 0 ? num.toFixed(dec) : Math.round(num).toLocaleString('en-US');
  el.setAttribute('aria-label', formatted + suf);
  if (_vaiReducedMotion()) { el.textContent = formatted + suf; return; }

  const digits = '0123456789';
  const wrap = document.createElement('span');
  wrap.className = 'vai-nf';
  wrap.setAttribute('aria-hidden', 'true');
  const reels = [];
  for (let i = 0; i < formatted.length; i++) {
    const ch = formatted[i];
    if (ch >= '0' && ch <= '9') {
      const slot = document.createElement('span');
      slot.className = 'vai-nf-slot';
      const reel = document.createElement('span');
      reel.className = 'vai-nf-reel';
      reel.style.transitionDelay = `${Math.min(i, 6) * 28}ms`;
      let inner = '';
      for (let d = 0; d <= 9; d++) inner += `<span class="vai-nf-d">${digits[d]}</span>`;
      reel.innerHTML = inner;
      slot.appendChild(reel);
      wrap.appendChild(slot);
      reels.push({ reel, targetDigit: Number(ch) });
    } else {
      const sep = document.createElement('span');
      sep.className = 'vai-nf-sep';
      sep.textContent = ch;
      wrap.appendChild(sep);
    }
  }
  if (suf) {
    const s = document.createElement('span');
    s.className = 'vai-nf-suf';
    s.textContent = suf;
    wrap.appendChild(s);
  }
  el.innerHTML = '';
  el.appendChild(wrap);
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      for (const item of reels) {
        item.reel.style.transform = `translate3d(0, -${item.targetDigit * 10}%, 0)`;
      }
    });
  });
}

/* Pointer-reactive Liquid Glass / Magic UI rim sheen (desktop fine pointers only) */
(function _initPointerSheen() {
  if (!window.matchMedia || !window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  let rafId = null, lastEv = null;
  document.addEventListener('pointermove', ev => {
    if (_vaiReducedMotion()) return;
    lastEv = ev;
    if (rafId) return;
    rafId = requestAnimationFrame(() => {
      rafId = null;
      const e = lastEv;
      if (!e || !e.target || typeof e.target.closest !== 'function') return;
      const card = e.target.closest('.glass-hover, .kpi-card, .entity-card, .chart-card');
      if (!card) return;
      const r = card.getBoundingClientRect();
      card.style.setProperty('--mx', `${(e.clientX - r.left).toFixed(1)}px`);
      card.style.setProperty('--my', `${(e.clientY - r.top).toFixed(1)}px`);
    });
  }, { passive: true });
})();

/* Motion layoutId-inspired sliding active pill inside all .tabs containers */
function syncTabPills(root = document) {
  root.querySelectorAll('.tabs').forEach(bar => {
    const active = bar.querySelector('.tab-btn.active');
    let pill = bar.querySelector(':scope > .vai-tab-pill');
    if (!active) {
      if (pill) pill.style.opacity = '0';
      return;
    }
    if (!pill) {
      pill = document.createElement('span');
      pill.className = 'vai-tab-pill';
      pill.setAttribute('aria-hidden', 'true');
      bar.prepend(pill);
      bar.classList.add('has-pill');
    }
    const barRect = bar.getBoundingClientRect();
    const actRect = active.getBoundingClientRect();
    if (barRect.width === 0 || actRect.width === 0) return;
    const x = actRect.left - barRect.left + bar.scrollLeft;
    pill.style.opacity = '1';
    pill.style.width = `${actRect.width.toFixed(1)}px`;
    pill.style.transform = `translate3d(${x.toFixed(1)}px, 0, 0)`;
  });
}
window.addEventListener('resize', () => requestAnimationFrame(() => syncTabPills()));
document.addEventListener('click', ev => {
  if (ev.target && ev.target.closest && ev.target.closest('.tab-btn')) {
    requestAnimationFrame(() => syncTabPills());
    setTimeout(() => syncTabPills(), 40);
  }
}, true);
new MutationObserver(() => {
  if (document.querySelector('.tabs')) requestAnimationFrame(() => syncTabPills());
}).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });

/* dnd kit-inspired accessible sortable dashboard chart cards */
function initSortableCharts(grid) {
  if (!grid) return;
  const key = `vai_chart_order_${state.user?.id || 'default'}`;
  const cards = Array.from(grid.querySelectorAll(':scope > .chart-card'));
  if (cards.length < 2) return;

  cards.forEach((c, idx) => { if (!c.dataset.chartId) c.dataset.chartId = String(idx); });
  try {
    const saved = JSON.parse(localStorage.getItem(key) || 'null');
    if (Array.isArray(saved) && saved.length) {
      const map = new Map(cards.map(c => [c.dataset.chartId, c]));
      saved.forEach(id => { const el = map.get(String(id)); if (el) grid.appendChild(el); });
    }
  } catch (_) {}

  const saveOrder = () => {
    try {
      const order = Array.from(grid.querySelectorAll(':scope > .chart-card')).map(c => c.dataset.chartId);
      localStorage.setItem(key, JSON.stringify(order));
    } catch (_) {}
  };

  let dragging = null;
  let dropTarget = null;
  const gripSvg = `<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="9" cy="6" r="1.6"/><circle cx="15" cy="6" r="1.6"/><circle cx="9" cy="12" r="1.6"/><circle cx="15" cy="12" r="1.6"/><circle cx="9" cy="18" r="1.6"/><circle cx="15" cy="18" r="1.6"/></svg>`;

  grid.querySelectorAll(':scope > .chart-card').forEach(card => {
    if (card.querySelector('.vai-drag-handle')) return;
    const titleEl = card.querySelector('.section-title');
    if (!titleEl) return;
    const head = document.createElement('div');
    head.className = 'chart-card-head';
    const textWrap = document.createElement('div');
    textWrap.style.minWidth = '0';
    titleEl.parentNode.insertBefore(head, titleEl);
    textWrap.appendChild(titleEl);
    const sub = head.nextElementSibling;
    if (sub && sub.classList.contains('muted')) textWrap.appendChild(sub);
    const handle = document.createElement('button');
    handle.type = 'button';
    handle.className = 'vai-drag-handle';
    handle.title = state.lang === 'ar' ? 'اسحب لإعادة الترتيب (أو Alt + الأسهم)' : 'Drag to reorder (or Alt + Arrow keys)';
    handle.setAttribute('aria-label', handle.title);
    handle.innerHTML = gripSvg;
    head.appendChild(textWrap);
    head.appendChild(handle);

    handle.addEventListener('keydown', e => {
      if (!e.altKey || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) return;
      e.preventDefault();
      const sibs = Array.from(grid.querySelectorAll(':scope > .chart-card'));
      const idx = sibs.indexOf(card);
      const isRtl = document.documentElement.dir === 'rtl';
      const step = (e.key === 'ArrowUp' || (isRtl ? e.key === 'ArrowRight' : e.key === 'ArrowLeft')) ? -1 : 1;
      const nextIdx = Math.max(0, Math.min(sibs.length - 1, idx + step));
      if (nextIdx === idx) return;
      if (nextIdx > idx) grid.insertBefore(card, sibs[nextIdx].nextSibling);
      else grid.insertBefore(card, sibs[nextIdx]);
      saveOrder();
      handle.focus();
    });

    handle.addEventListener('pointerdown', e => {
      if (e.button !== 0 && e.pointerType === 'mouse') return;
      e.preventDefault();
      dragging = card;
      card.classList.add('vai-dragging');
      handle.setPointerCapture(e.pointerId);

      const onMove = ev => {
        if (!dragging) return;
        const hit = document.elementsFromPoint(ev.clientX, ev.clientY).find(el => el.classList && el.classList.contains('chart-card') && el.parentElement === grid && el !== dragging);
        if (dropTarget && dropTarget !== hit) { dropTarget.classList.remove('vai-drop-target'); dropTarget = null; }
        if (hit) { dropTarget = hit; hit.classList.add('vai-drop-target'); }
      };
      const onUp = () => {
        handle.removeEventListener('pointermove', onMove);
        handle.removeEventListener('pointerup', onUp);
        handle.removeEventListener('pointercancel', onUp);
        if (dragging) dragging.classList.remove('vai-dragging');
        if (dropTarget && dragging && dropTarget !== dragging) {
          dropTarget.classList.remove('vai-drop-target');
          const sibs = Array.from(grid.querySelectorAll(':scope > .chart-card'));
          const fromIdx = sibs.indexOf(dragging);
          const toIdx = sibs.indexOf(dropTarget);
          if (fromIdx < toIdx) grid.insertBefore(dragging, dropTarget.nextSibling);
          else grid.insertBefore(dragging, dropTarget);
          saveOrder();
        }
        dragging = null;
        dropTarget = null;
      };
      handle.addEventListener('pointermove', onMove);
      handle.addEventListener('pointerup', onUp);
      handle.addEventListener('pointercancel', onUp);
    });
  });
}

/* ---------- Navigation & Sliding Indicator ---------- */
const NAV_SPECS = [
  ['dashboard', 'Dashboard', 'dashboard', () => true],
  ['colleges', 'Colleges', 'building', () => !!state.user?.is_platform_developer],
  ['departments', 'Departments', 'sections', () => !state.user?.is_platform_developer && hasAny('manage_sections','manage_students','view_students','view_department_data','view_assigned_subjects','record_attendance')],
  ['students', 'Students', 'students', () => !state.user?.is_platform_developer && hasPerm('manage_students')],
  ['materials', 'Materials', 'materials', () => !state.user?.is_platform_developer],
  ['schedules', 'Schedules', 'lectures', () => !state.user?.is_platform_developer],
  ['exams', 'Exams', 'exam', () => !state.user?.is_platform_developer],
  ['subjects', 'Subjects', 'subjects', () => !state.user?.is_platform_developer && hasAny('manage_subjects','view_assigned_subjects','view_department_data')],
  ['lectures', 'Lectures', 'lectures', () => !state.user?.is_platform_developer && hasAny('manage_lectures','manage_assigned_lectures','record_attendance','view_department_data')],
  ['attendance', 'Attendance', 'attendance', () => !state.user?.is_platform_developer && hasAny('record_attendance','view_attendance','manage_attendance','view_own_attendance','view_own_records')],
  ['reports', 'Reports', 'reports', () => !state.user?.is_platform_developer && hasPerm('view_reports')],
  ['notifications', 'Notifications', 'bell', () => state.user?.role === 'Student' || !!state.user?.is_platform_developer || hasAny('manage_settings','manage_students','manage_sections','manage_lectures')],
  ['master', 'Master Oversight', 'shield', () => !state.user?.is_platform_developer && !!state.user?.is_primary],
  ['accounts', 'Accounts', 'accounts', () => hasAny('manage_users','manage_roles','view_audit_logs')],
  ['settings', 'Settings', 'settings', () => true],
];

function buildNav() {
  const list = document.getElementById('nav-list');
  list.querySelectorAll('.nav-item, .nav-tree-wrap').forEach(n => n.remove());
  for (const [key, label, ic, can] of NAV_SPECS) {
    const allowed = can();
    const btn = document.createElement('button');
    btn.className = 'nav-item' + (allowed ? '' : ' hidden') + (key === 'departments' && state.deptMenuOpen ? ' expanded' : '');
    btn.dataset.page = key;
    const chev = key === 'departments'
      ? `<span class="nav-chev">▾</span>`
      : (key === 'notifications' ? `<span class="nav-badge" id="nav-notif-badge" style="display:none">0</span>` : '');
    btn.innerHTML = `<span class="nav-lbl">${icon(ic, 17)}<span>${label}</span></span>${chev}`;
    btn.onclick = () => {
      if (key === 'departments') {
        state.deptMenuOpen = !state.deptMenuOpen;
        btn.classList.toggle('expanded', state.deptMenuOpen);
        document.getElementById('nav-dept-tree-wrap')?.classList.toggle('open', state.deptMenuOpen);
        if (state.deptMenuOpen) refreshNavDeptTree();
        requestAnimationFrame(() => moveIndicator(state.page));
        return;
      }
      navigate(key);
    };
    list.appendChild(btn);
    if (key === 'departments' && allowed) {
      const wrap = document.createElement('div');
      wrap.id = 'nav-dept-tree-wrap';
      wrap.className = 'nav-tree-wrap' + (state.deptMenuOpen ? ' open' : '');
      wrap.innerHTML = `<div class="nav-tree-inner"><div class="nav-tree" id="nav-dept-tree"></div></div>`;
      list.appendChild(wrap);
    }
  }
  renderNavDeptTree();
}

async function refreshNavDeptTree() {
  try {
    const [depts, secs] = await Promise.all([api('/departments'), api('/sections')]);
    state.navDepts = depts;
    state.navSecs = secs;
    renderNavDeptTree();
  } catch (_) {}
}

function renderNavDeptTree() {
  const host = document.getElementById('nav-dept-tree');
  if (!host) return;
  const ar = state.lang === 'ar';
  const depts = state.navDepts || [];
  const secs = state.navSecs || [];
  const canSec = hasPerm('manage_sections');

  let html = `<button type="button" class="nav-sub-btn ${state.page==='departments' && !state.selDeptId ? 'active' : ''}" onclick="navigate('departments',{selDeptId:null,selDeptName:'',selSecId:null,selSecName:''})">
    <span>${ar ? 'إدارة كل الأقسام' : 'All Departments'}</span>
    <span class="nav-sub-cnt">${depts.length}</span>
  </button>`;

  for (const d of depts) {
    const dSecs = secs.filter(s => s.department_id === d.id);
    const isExp = Number(state.navExpandedDeptId) === d.id || Number(state.selDeptId) === d.id;
    html += `<button type="button" class="nav-sub-btn ${state.page==='departments' && Number(state.selDeptId)===d.id && !state.selSecId ? 'active' : ''}" onclick="toggleNavDept(${d.id},${jsAttr(d.name)})">
      <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(d.name)}</span>
      <span class="nav-sub-cnt">${dSecs.length} ▾</span>
    </button>
    <div class="nav-sec-list ${isExp ? 'open' : ''}">
      ${dSecs.map(s => `<button type="button" class="nav-sec-btn ${state.page==='departments' && Number(state.selSecId)===s.id ? 'active' : ''}" onclick="navigate('departments',{selDeptId:${d.id},selDeptName:${jsAttr(d.name)},selSecId:${s.id},selSecName:${jsAttr(s.name)}})">
        <span>${ar ? 'شعبة' : 'Sec'} ${esc(s.name)}${s.stage ? ` · <span style="opacity:0.8">${esc(s.stage)}</span>` : ''}</span>
        <span style="font-size:10px;opacity:0.75">${s.students}</span>
      </button>`).join('') || `<div class="muted" style="font-size:11px;padding:3px 8px">${ar ? 'لا توجد شعب' : 'No sections'}</div>`}
      ${canSec ? `<button type="button" class="nav-sec-btn" style="color:var(--cyan)" onclick="editSection(null,${jsAttr(d.name)})">+ ${ar ? 'إضافة شعبة' : 'Add Section'}</button>` : ''}
    </div>`;
  }
  host.innerHTML = html;
  requestAnimationFrame(() => moveIndicator(state.page));
}

function toggleNavDept(deptId, deptName) {
  if (Number(state.navExpandedDeptId) === deptId) {
    state.navExpandedDeptId = null;
    renderNavDeptTree();
  } else {
    state.navExpandedDeptId = deptId;
    navigate('departments', { selDeptId: deptId, selDeptName: deptName, selSecId: null, selSecName: '' });
  }
}

function moveIndicator(key) {
  const ind = document.getElementById('nav-indicator');
  const btn = document.querySelector(`.nav-item[data-page="${key}"]`);
  if (!btn || btn.classList.contains('hidden')) return;
  ind.style.opacity = '1';
  ind.style.transform = `translateY(${btn.offsetTop}px)`;
}
window.addEventListener('resize', () => { if (state.user) requestAnimationFrame(() => moveIndicator(state.page)); });

function toggleDrawer() {
  document.getElementById('sidebar')?.classList.toggle('drawer-open');
  document.getElementById('drawer-backdrop')?.classList.toggle('open');
}
function closeDrawer() {
  document.getElementById('sidebar')?.classList.remove('drawer-open');
  document.getElementById('drawer-backdrop')?.classList.remove('open');
}

function _historySnapshot(key) {
  return {
    page: key,
    selDeptId: state.selDeptId || null,
    selDeptName: state.selDeptName || '',
    selSecId: state.selSecId || null,
    selSecName: state.selSecName || '',
    attendanceTab: state.attendanceTab || 'scanner',
    accountsTab: state.accountsTab || 'users',
    masterTab: state.masterTab || 'departments',
  };
}

function navigate(key, opts = {}) {
  const push = opts.push !== false;
  if ('selDeptId' in opts) state.selDeptId = opts.selDeptId;
  if ('selDeptName' in opts) state.selDeptName = opts.selDeptName;
  if ('selSecId' in opts) state.selSecId = opts.selSecId;
  if ('selSecName' in opts) state.selSecName = opts.selSecName;
  if ('attendanceTab' in opts) state.attendanceTab = opts.attendanceTab;
  if ('accountsTab' in opts) state.accountsTab = opts.accountsTab;
  if ('masterTab' in opts) state.masterTab = opts.masterTab;

  if (key === 'departments' && state.selDeptId) {
    state.deptMenuOpen = true;
    state.navExpandedDeptId = state.selDeptId;
  }

  closeDrawer();
  if (typeof stopQrCamera === 'function' && state.page === 'attendance' && key !== 'attendance') stopQrCamera();
  if (typeof stopFaceScanner === 'function' && state.page === 'attendance' && key !== 'attendance') stopFaceScanner();
  if (typeof stopNfcReader === 'function' && state.page === 'attendance' && key !== 'attendance') stopNfcReader();
  const prev = document.querySelector('.page.active');
  const next = document.getElementById('page-' + key);
  if (!next) return;
  if (prev && prev !== next) {
    prev.classList.remove('active');
    prev.classList.add('leaving');
    setTimeout(() => prev.classList.remove('leaving'), 180);
  }
  state.page = key;
  next.classList.add('active');
  document.querySelectorAll('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.page === key));
  if (key === 'departments') {
    document.querySelector('.nav-item[data-page="departments"]')?.classList.toggle('expanded', !!state.deptMenuOpen);
    document.getElementById('nav-dept-tree-wrap')?.classList.toggle('open', !!state.deptMenuOpen);
    renderNavDeptTree();
  }
  requestAnimationFrame(() => moveIndicator(key));

  if (push && state.user) {
    const snap = _historySnapshot(key);
    const hash = key === 'departments' && snap.selSecId ? `#dept-${snap.selDeptId}-sec-${snap.selSecId}` : `#${key}`;
    try { history.pushState(snap, '', hash); } catch (_) {}
  }

  const loaders = {
    dashboard: loadDashboard, colleges: loadColleges, master: loadMaster,
    departments: loadDepartments, students: loadStudents, materials: loadMaterials, schedules: loadSchedules, exams: loadExams, subjects: loadSubjects,
    lectures: loadLectures, attendance: loadAttendance, reports: loadReports, notifications: loadNotifications, accounts: loadAccounts, settings: loadSettings,
  };
  loaders[key]?.();
}

window.addEventListener('popstate', e => {
  const mb = document.getElementById('modal-backdrop');
  if (mb && mb.classList.contains('open')) {
    closeModal();
    try { history.pushState(_historySnapshot(state.page), '', '#' + state.page); } catch (_) {}
    return;
  }
  if (!state.user) return;
  const st = e.state;
  if (st && st.page) {
    navigate(st.page, { ...st, push: false });
  } else {
    try { history.replaceState(_historySnapshot('dashboard'), '', '#dashboard'); } catch (_) {}
    navigate('dashboard', { push: false, selDeptId: null, selSecId: null });
  }
});

/* ---------- Auth & First-Run Setup ---------- */
window._devTapCount = 0;
window.tapDevLogo = () => {
  window._devTapCount = (window._devTapCount || 0) + 1;
  clearTimeout(window._devTapT);
  window._devTapT = setTimeout(() => { window._devTapCount = 0; }, 1600);
  if (window._devTapCount >= 5) {
    window._devTapCount = 0;
    state.authTab = 'dev';
    showAuth();
  }
};
window.addEventListener('keydown', e => {
  if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'd' && !state.user) {
    e.preventDefault();
    state.authTab = state.authTab === 'dev' ? 'staff' : 'dev';
    showAuth();
  }
});
async function showAuth() {
  document.getElementById('app-shell').classList.remove('active');
  const screen = document.getElementById('auth-screen');
  const card = document.getElementById('auth-card');
  const ar = state.lang === 'ar';
  let status;
  try {
    status = await api('/auth/status');
  } catch (err) {
    screen.classList.remove('student-portal');
    card.classList.remove('student-card', 'is-success');
    screen.classList.add('active');
    const hasOfflineCard = !!localStorage.getItem('vai_offline_card');
    card.innerHTML = `<div style="text-align:center;padding:12px 0">
      ${vaiLogoSVG(42)}
      <h2 style="margin-top:14px;font-size:18px">${ar ? 'تعذّر الاتصال بالخادم' : 'Unable to Reach Server'}</h2>
      <p class="muted" style="margin:8px 0 16px">${esc(err.message)}</p>
      <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap">
        <button type="button" class="btn btn-primary" onclick="showAuth()">${ar ? 'إعادة المحاولة' : 'Retry'}</button>
        ${hasOfflineCard ? `<button type="button" class="btn" onclick="openOfflineStudentCard()">${icon('qr', 15)} <span>${ar ? 'عرض بطاقة الحضور (بدون إنترنت)' : 'Show Offline QR Card'}</span></button>` : ''}
      </div>
    </div>`;
    return;
  }
  const isStudentRoute = window.location.pathname.replace(/\/+$/, '') === '/student'
    || new URLSearchParams(window.location.search).get('student') === '1'
    || window.location.hash === '#student';
  if (status.user && (!isStudentRoute || status.user.role === 'Student')) {
    enterApp(status.user);
    return;
  }
  const staffPreviewNote = (isStudentRoute && status.user && status.user.role !== 'Student')
    ? `<div style="margin-bottom:14px;padding:9px 12px;border-radius:12px;background:rgba(56,189,248,0.12);border:1px solid rgba(56,189,248,0.3);font-size:12px;color:var(--text);text-align:center">${ar ? 'أنت مسجّل الدخول حالياً بحساب إدارة/أستاذ في نفس المتصفح. هذه هي بوابة دخول الطالب المعزولة.' : 'You are currently signed in as staff in this browser. This is the isolated Student Portal login.'}</div>`
    : '';

  screen.classList.add('active');
  if (!status.has_administrator) {
    screen.classList.remove('student-portal');
    card.classList.remove('student-card', 'is-success');
    card.innerHTML = `
      <div style="text-align:center;margin-bottom:16px">${vaiLogoSVG(44)}
        <div class="brand-sub" style="margin-top:6px">Verified Attendance Intelligence</div>
        <h2 style="margin-top:14px;font-size:20px">${ar ? 'إعداد حساب المطور الرئيسي' : 'Create Platform Developer'}</h2>
        <p class="muted" style="margin-top:4px">${ar ? 'الإعداد الأولي للمنصة. أنشئ حساب المطور الرئيسي لإدارة حسابات الكليات.' : 'First-time setup. Create the primary developer account.'}</p>
      </div>
      <div class="err-banner" id="auth-err" role="alert"></div>
      <form id="setup-form">
        <div class="field"><label class="field-lbl">Name</label><input name="name" required autocomplete="name" placeholder="Full Name"/></div>
        <div class="field"><label class="field-lbl">Username</label><input name="username" required autocomplete="username" placeholder="e.g. admin"/></div>
        <div class="field"><label class="field-lbl">Password</label><input name="password" type="password" required autocomplete="new-password" placeholder="Min 8 chars, mixed"/></div>
        <div class="field"><label class="field-lbl">Confirm Password</label><input name="confirm" type="password" required autocomplete="new-password" placeholder="Repeat password"/></div>
        <button class="btn btn-primary" style="width:100%;height:42px;margin-top:6px" type="submit">Create Administrator</button>
      </form>`;
    document.getElementById('setup-form').onsubmit = async e => {
      e.preventDefault();
      const fd = Object.fromEntries(new FormData(e.target));
      try {
        await api('/auth/setup', { method: 'POST', body: fd });
        toast(ar ? 'تم إنشاء حساب المطور. يمكنك تسجيل الدخول الآن.' : 'Developer created. Please sign in.', 'success');
        showAuth();
      } catch (err) {
        const el = document.getElementById('auth-err'); el.textContent = err.message; el.classList.add('show');
        card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake');
      }
    };
  } else {
    if (!isStudentRoute && (window.location.hash === '#dev' || new URLSearchParams(window.location.search).get('dev') === '1') && !state._devHashHandled) {
      state._devHashHandled = true;
      state.authTab = 'dev';
    }
    const mode = isStudentRoute ? 'qr' : (state.authTab === 'dev' ? 'dev' : 'staff');
    if (typeof stopAuthQrCam === 'function') stopAuthQrCam();
  if (typeof stopAuthFaceCam === 'function') stopAuthFaceCam();
    screen.classList.toggle('student-portal', mode === 'qr');
    card.classList.toggle('student-card', mode === 'qr');
    card.classList.remove('is-success');

    if (mode === 'qr') {
      const stuQrArt = `<svg class="stu-qr-glyph" viewBox="0 0 48 48" fill="none" aria-hidden="true">
        <rect x="4" y="4" width="16" height="16" rx="3.2" stroke="currentColor" stroke-width="2.6"/>
        <rect x="9" y="9" width="6" height="6" rx="1.2" fill="#22c55e"/>
        <rect x="28" y="4" width="16" height="16" rx="3.2" stroke="currentColor" stroke-width="2.6"/>
        <rect x="33" y="9" width="6" height="6" rx="1.2" fill="currentColor"/>
        <rect x="4" y="28" width="16" height="16" rx="3.2" stroke="currentColor" stroke-width="2.6"/>
        <rect x="9" y="33" width="6" height="6" rx="1.2" fill="#38bdf8"/>
        <rect x="28" y="28" width="6" height="6" rx="1.2" fill="currentColor"/>
        <rect x="38" y="28" width="6" height="6" rx="1.2" fill="#22c55e"/>
        <rect x="33" y="33" width="5" height="5" rx="1" fill="currentColor" opacity="0.7"/>
        <rect x="28" y="38" width="6" height="6" rx="1.2" fill="#38bdf8"/>
        <rect x="38" y="38" width="6" height="6" rx="1.2" fill="currentColor"/>
      </svg>`;
      card.innerHTML = `
        <div class="stu-status-overlay" id="stu-status-overlay" aria-live="polite">
          <div class="stu-spinner" id="stu-status-icon"></div>
          <div class="stu-status-text" id="stu-status-text">${ar ? 'جارٍ التحقق من البطاقة...' : 'Verifying your card...'}</div>
          <div class="stu-status-sub" id="stu-status-sub">${ar ? 'يرجى الانتظار لحظة' : 'Just a moment'}</div>
        </div>
        ${staffPreviewNote}
        <div class="stu-brand-row stu-anim stu-d1">
          ${vaiLogoSVG(28)}
          <span class="stu-brand-divider" aria-hidden="true"></span>
          <span class="stu-brand-tag">${ar ? 'بوابة الطلبة' : 'Student Portal'}</span>
        </div>
        <div id="stu-qr-stage" class="stu-qr-stage stu-anim stu-d2" role="button" tabindex="0" aria-label="${ar ? 'فتح كاميرا مسح QR' : 'Scan QR with Camera'}" onclick="toggleAuthQrCam()" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();toggleAuthQrCam();}">
          <span class="stu-qr-ripple" aria-hidden="true"></span>
          <span class="stu-qr-ripple r2" aria-hidden="true"></span>
          <div class="stu-qr-frame">
            <span class="stu-qr-corner tl" aria-hidden="true"></span>
            <span class="stu-qr-corner tr" aria-hidden="true"></span>
            <span class="stu-qr-corner bl" aria-hidden="true"></span>
            <span class="stu-qr-corner br" aria-hidden="true"></span>
            <span class="stu-scan-beam" aria-hidden="true"></span>
            ${stuQrArt}
          </div>
        </div>
        <div style="text-align:center" class="stu-anim stu-d2">
          <h1 class="stu-title">${ar ? 'بوابة دخول الطالب' : 'Student Portal Login'}</h1>
          <p class="stu-sub">${ar ? 'امسح رمز QR على بطاقتك أو استخدم بصمة الوجه للوصول السريع إلى حسابك' : 'Scan your VAI card QR or use Face ID for instant access'}</p>
        </div>
        <div class="err-banner" id="auth-err" role="alert" style="margin-top:14px;margin-bottom:0"></div>
        <div id="qr-login-box" class="stu-anim stu-d3" style="margin-top:18px">
          <div id="auth-qr-cam-wrap" class="stu-cam-wrap">
            <video id="auth-qr-video" playsinline muted></video>
            <div class="stu-cam-overlay">
              <div class="stu-cam-reticle">
                <span class="stu-qr-corner tl" aria-hidden="true"></span>
                <span class="stu-qr-corner tr" aria-hidden="true"></span>
                <span class="stu-qr-corner bl" aria-hidden="true"></span>
                <span class="stu-qr-corner br" aria-hidden="true"></span>
                <span class="stu-scan-beam" aria-hidden="true"></span>
              </div>
            </div>
            <div class="stu-cam-hint" id="auth-cam-hint"></div>
          </div>
          <div class="stu-actions" style="margin-top:0">
            <button type="button" id="auth-face-btn" class="stu-btn-face" onclick="toggleAuthFaceCam()">${icon('face', 18)}<span>${ar ? 'الدخول ببصمة الوجه' : 'Sign In with Face ID'}</span></button>
            <div class="stu-divider"><span>${ar ? 'أو' : 'or'}</span></div>
            <button type="button" id="auth-qr-cam-btn" class="stu-btn-primary" onclick="toggleAuthQrCam()">${icon('camera', 18)}<span>${ar ? 'فتح كاميرا مسح QR' : 'Scan QR with Camera'}</span></button>
          </div>
          <label class="stu-remember stu-anim stu-d4" for="qr-remember">
            <input type="checkbox" id="qr-remember" checked/>
            <span class="stu-check-box" aria-hidden="true">${icon('check', 12)}</span>
            <span>${ar ? 'تذكر هذا الجهاز (إبقاء تسجيل الدخول 30 يوماً)' : 'Remember this device (keep signed in for 30 days)'}</span>
          </label>
        </div>
        <div class="stu-features stu-anim stu-d5">
          <div class="stu-feat">
            <span class="stu-feat-ico">${icon('bolt', 14)}</span>
            <span>${ar ? 'مسح فوري' : 'Instant Scan'}</span>
          </div>
          <div class="stu-feat">
            <span class="stu-feat-ico">${icon('shield', 14)}</span>
            <span>${ar ? 'دخول آمن' : 'Secure Access'}</span>
          </div>
          <div class="stu-feat">
            <span class="stu-feat-ico">${icon('calendar', 14)}</span>
            <span>${ar ? 'سجل وجدول' : 'Logs & Schedule'}</span>
          </div>
        </div>
        ${!isPwaStandalone() ? `<button type="button" class="pwa-chip stu-anim stu-d5" id="stu-login-install-btn" onclick="triggerPwaInstall()">${icon('phone', 15)}<span>${ar ? 'تثبيت بوابة الطالب كتطبيق على هاتفك' : 'Install Student Portal App'}</span></button>` : ''}`;
      prewarmFaceApi(0);
    } else {
      card.innerHTML = `
        ${staffPreviewNote}
        <div style="text-align:center;margin-bottom:14px">
          <div style="display:inline-block;cursor:default" onclick="tapDevLogo()">${vaiLogoSVG(44)}</div>
          <div class="brand-sub" style="margin-top:6px">Verified Attendance Intelligence</div>
          <h2 style="margin-top:12px;font-size:20px">${mode === 'dev' ? (ar ? 'بوابة المطور الخاصة' : 'Developer Console Login') : (ar ? 'تسجيل الدخول' : 'Sign In')}</h2>
          ${mode === 'dev' ? '' : ''}
        </div>
        ${mode === 'dev' ? `<div style="text-align:center;margin-bottom:12px"><button type="button" class="btn btn-ghost btn-sm" onclick="state.authTab='staff';showAuth()">${ar ? '→ العودة لتسجيل الدخول العادي' : '← Back to Standard Login'}</button></div>` : ''}
        <div class="err-banner" id="auth-err" role="alert"></div>
        <form id="login-form">
          <div class="field"><label class="field-lbl">Username</label><input name="username" required autocomplete="username" placeholder="Enter username"/></div>
          <div class="field"><label class="field-lbl">Password</label>
            <div style="display:flex;gap:6px"><input id="login-pw" name="password" type="password" required autocomplete="current-password" placeholder="Enter password"/>
            <button type="button" class="btn btn-ghost btn-sm" onclick="const p=document.getElementById('login-pw');const show=p.type==='password';p.type=show?'text':'password';this.textContent=show?(state.lang==='ar'?'إخفاء':'Hide'):(state.lang==='ar'?'إظهار':'Show')">${ar ? 'إظهار' : 'Show'}</button></div>
          </div>
          <button class="btn btn-primary" id="login-btn" style="width:100%;height:42px;margin-top:8px" type="submit">${mode === 'dev' ? (ar ? 'دخول المطور' : 'Developer Sign In') : (ar ? 'تسجيل الدخول' : 'Sign In')}</button>
        </form>`;
      document.getElementById('login-form').onsubmit = async e => {
        e.preventDefault();
        const btn = document.getElementById('login-btn'); btn.disabled = true; btn.textContent = ar ? 'جارٍ التحقق...' : 'Verifying...';
        const fd = Object.fromEntries(new FormData(e.target));
        try {
          const res = await api('/auth/login', { method: 'POST', body: fd });
          if (mode === 'dev' && !res.user?.is_platform_developer) {
            await api('/auth/logout', { method: 'POST', body: {} }).catch(() => {});
            throw new Error(ar ? 'هذا الحساب ليس حساب المطور الرئيسي.' : 'This account is not the Platform Developer.');
          }
          if (mode === 'dev') {
            try { history.replaceState({}, '', location.pathname); } catch (_) {}
          }
          enterApp(res.user);
        } catch (err) {
          const el = document.getElementById('auth-err'); el.textContent = err.message; el.classList.add('show');
          card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake');
          btn.disabled = false; btn.textContent = mode === 'dev' ? (ar ? 'دخول المطور' : 'Developer Sign In') : (ar ? 'تسجيل الدخول' : 'Sign In');
        }
      };
    }
  }
}

let _authQrStream = null, _authQrRaf = null;
function setStuOverlay(stateName, text, sub) {
  const ov = document.getElementById('stu-status-overlay');
  const ico = document.getElementById('stu-status-icon');
  const txt = document.getElementById('stu-status-text');
  const subEl = document.getElementById('stu-status-sub');
  if (!ov) return;
  if (!stateName) { ov.classList.remove('show'); return; }
  if (stateName === 'success') {
    if (ico) { ico.className = 'stu-success-mark'; ico.innerHTML = icon('check', 28); }
  } else {
    if (ico) { ico.className = 'stu-spinner'; ico.innerHTML = ''; }
  }
  if (txt && text != null) txt.textContent = text;
  if (subEl && sub != null) subEl.textContent = sub;
  ov.classList.add('show');
}
function stopAuthQrCam() {
  if (_authQrRaf) { cancelAnimationFrame(_authQrRaf); _authQrRaf = null; }
  if (_authQrStream) { _authQrStream.getTracks().forEach(t => t.stop()); _authQrStream = null; }
  const wrap = document.getElementById('auth-qr-cam-wrap');
  if (wrap) { wrap.classList.remove('live'); wrap.style.display = ''; }
  const stage = document.getElementById('stu-qr-stage');
  if (stage) stage.classList.remove('hidden-cam');
  const btn = document.getElementById('auth-qr-cam-btn');
  if (btn) {
    btn.classList.remove('cam-on');
    btn.innerHTML = `${icon('camera', 18)}<span>${state.lang === 'ar' ? 'فتح كاميرا مسح QR' : 'Scan QR with Camera'}</span>`;
  }
}
async function toggleAuthQrCam() {
  if (_authQrStream) { stopAuthQrCam(); return; }
  if (typeof stopAuthFaceCam === 'function') stopAuthFaceCam();
  const errEl = document.getElementById('auth-err'); if (errEl) errEl.classList.remove('show');
  const hint = document.getElementById('auth-cam-hint');
  if (hint) hint.textContent = state.lang === 'ar' ? 'وجّه رمز QR داخل الإطار' : 'Align QR code inside the frame';
  const ar = state.lang === 'ar';
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    if (errEl) {
      errEl.textContent = ar
        ? 'المتصفح لا يدعم الكاميرا المباشرة هنا (تأكد من فتح الموقع عبر HTTPS في Chrome أو Safari).'
        : 'Live camera is unavailable here. Please open via HTTPS in Chrome or Safari.';
      errEl.classList.add('show');
    }
    return;
  }
  try {
    // Request camera IMMEDIATELY on click (before any await) so mobile Chrome/Safari shows the permission prompt!
    const _qrGen = (window._authQrGen = (window._authQrGen || 0) + 1);
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' } }, audio: false });
    } catch (_) {
      stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    }
    const vid = document.getElementById('auth-qr-video'), wrap = document.getElementById('auth-qr-cam-wrap');
    const stage = document.getElementById('stu-qr-stage');
    if (_qrGen !== window._authQrGen || !vid) {
      stream.getTracks().forEach(t => t.stop());
      return;
    }
    _authQrStream = stream;
    vid.classList.toggle('cam-mirrored', _shouldMirrorTrack(stream, 'environment'));
    vid.srcObject = _authQrStream; await vid.play();
    if (wrap) wrap.classList.remove('face-mode');
    if (stage) stage.classList.add('hidden-cam');
    if (wrap) { wrap.style.display = ''; wrap.classList.add('live'); }
    const btn = document.getElementById('auth-qr-cam-btn');
    if (btn) {
      btn.classList.add('cam-on');
      btn.innerHTML = `<span class="stu-live-dot" aria-hidden="true"></span><span>${ar ? 'إيقاف الكاميرا' : 'Stop Camera'}</span>`;
    }
    await ensureJsQR();
    const canvas = document.createElement('canvas'), ctx = canvas.getContext('2d', { willReadFrequently: true });
    let last = 0, qrFrame = 0;
    const tick = now => {
      if (!_authQrStream) return;
      if (now - last > 180 && vid.readyState >= 2 && vid.videoWidth) {
        last = now; qrFrame += 1;
        canvas.width = vid.videoWidth; canvas.height = vid.videoHeight;
        ctx.drawImage(vid, 0, 0);
        const img = ctx.getImageData(0, 0, canvas.width, canvas.height);
        const code = window.jsQR(img.data, img.width, img.height, { inversionAttempts: (qrFrame % 4 === 0 ? 'attemptBoth' : 'dontInvert') });
        if (code && code.data) {
          stopAuthQrCam();
          submitQrLogin(code.data);
          return;
        }
      }
      _authQrRaf = requestAnimationFrame(tick);
    };
    _authQrRaf = requestAnimationFrame(tick);
  } catch (err) {
    stopAuthQrCam();
    const name = err?.name || '';
    let msg = ar
      ? 'تعذّر فتح الكاميرا. اسمح بإذن الكاميرا من أيقونة القفل في شريط العنوان ثم أعد المحاولة.'
      : 'Camera access blocked. Allow camera permission in browser settings and try again.';
    if (name === 'NotFoundError') msg = ar ? 'لم يتم العثور على كاميرا في هذا الجهاز.' : 'No camera found on this device.';
    if (errEl) { errEl.textContent = msg; errEl.classList.add('show'); }
  }
}
async function scanAuthQrFromImage(input) {
  const file = input.files?.[0]; input.value = '';
  if (!file) return;
  const errEl = document.getElementById('auth-err'); if (errEl) errEl.classList.remove('show');
  const uploadLbl = document.getElementById('auth-qr-upload-lbl');
  const ar = state.lang === 'ar';
  if (uploadLbl) uploadLbl.classList.add('is-disabled');
  setStuOverlay('loading', ar ? 'جارٍ قراءة الصورة...' : 'Reading QR image...', ar ? 'يرجى الانتظار لحظة' : 'Scanning barcode');
  try {
    await ensureJsQR();
    const url = URL.createObjectURL(file);
    const img = new Image();
    await new Promise((res, rej) => { img.onload = res; img.onerror = rej; img.src = url; });
    URL.revokeObjectURL(url);
    const maxDim = 1200;
    const scale = Math.min(1, maxDim / Math.max(img.width, img.height));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(img.width * scale));
    canvas.height = Math.max(1, Math.round(img.height * scale));
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    const data = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const code = window.jsQR(data.data, data.width, data.height, { inversionAttempts: 'attemptBoth' });
    if (!code || !code.data) {
      setStuOverlay(null);
      if (errEl) { errEl.textContent = ar ? 'لم يتم العثور على رمز QR واضح في الصورة. جرّب صورة أوضح للبطاقة.' : 'No QR code found in image.'; errEl.classList.add('show'); }
      const card = document.getElementById('auth-card');
      if (card) { card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake'); }
      return;
    }
    await submitQrLogin(code.data);
  } catch (err) {
    setStuOverlay(null);
    if (errEl) { errEl.textContent = err.message || 'Error reading image'; errEl.classList.add('show'); }
  } finally {
    if (uploadLbl) uploadLbl.classList.remove('is-disabled');
  }
}
async function submitQrLogin(payload) {
  const card = document.getElementById('auth-card'), btn = document.getElementById('auth-qr-cam-btn'), errEl = document.getElementById('auth-err');
  const ar = state.lang === 'ar';
  const rememberMe = document.getElementById('qr-remember')?.checked !== false;
  if (errEl) errEl.classList.remove('show');
  if (btn) btn.disabled = true;
  setStuOverlay('loading', ar ? 'جارٍ التحقق من البطاقة...' : 'Verifying your card...', ar ? 'يتم تسجيل دخولك الآن' : 'Signing you in');
  try {
    const res = await api('/auth/login-qr', { method: 'POST', body: { qr_payload: payload, study_mode: state.studyMode || 'morning', remember_me: rememberMe } });
    if (res.study_mode) state.studyMode = res.study_mode;
    stopAuthQrCam();
    if (card) card.classList.add('is-success');
    setStuOverlay('success', ar ? 'تم التحقق بنجاح!' : 'Verified!', res.user?.name || (ar ? 'أهلاً بك في بوابة الطالب' : 'Welcome to Student Portal'));
    await new Promise(r => setTimeout(r, 420));
    enterApp(res.user);
  } catch (err) {
    setStuOverlay(null);
    if (errEl) { errEl.textContent = err.message; errEl.classList.add('show'); }
    if (card) { card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake'); }
  } finally {
    if (btn) btn.disabled = false;
  }
}

let _authFaceStream = null, _authFaceRaf = null;
function stopAuthFaceCam() {
  window._authFaceGen = (window._authFaceGen || 0) + 1;
  if (_authFaceRaf) { cancelAnimationFrame(_authFaceRaf); _authFaceRaf = null; }
  if (_authFaceStream) { _authFaceStream.getTracks().forEach(t => t.stop()); _authFaceStream = null; }
  if (!_authQrStream) {
    const wrap = document.getElementById('auth-qr-cam-wrap');
    if (wrap) { wrap.classList.remove('live', 'face-mode', 'detected'); wrap.style.display = ''; }
    const stage = document.getElementById('stu-qr-stage');
    if (stage) stage.classList.remove('hidden-cam');
  }
  const btn = document.getElementById('auth-face-btn');
  if (btn) {
    btn.classList.remove('cam-on');
    btn.innerHTML = `${icon('face', 18)}<span>${state.lang === 'ar' ? 'الدخول ببصمة الوجه' : 'Sign In with Face ID'}</span>`;
  }
}
async function toggleAuthFaceCam() {
  if (_authFaceStream) { stopAuthFaceCam(); return; }
  if (typeof stopAuthQrCam === 'function') stopAuthQrCam();
  const errEl = document.getElementById('auth-err'); if (errEl) errEl.classList.remove('show');
  const ar = state.lang === 'ar';
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    if (errEl) {
      errEl.textContent = ar ? 'المتصفح لا يدعم الكاميرا المباشرة هنا (استخدم HTTPS أو سجّل الدخول عبر بطاقة QR).' : 'Camera unavailable here. Use HTTPS or QR login.';
      errEl.classList.add('show');
    }
    return;
  }
  try {
    const _faceGen = (window._authFaceGen = (window._authFaceGen || 0) + 1);
    const hint = document.getElementById('auth-cam-hint');
    const preWrap = document.getElementById('auth-qr-cam-wrap');
    if (preWrap) { preWrap.classList.remove('detected'); preWrap.classList.add('face-mode'); }
    if (hint) {
      hint.textContent = window._faceModelsReady
        ? (ar ? 'جارٍ فتح كاميرا الوجه...' : 'Opening Face ID camera...')
        : (window._faceLastStatus || (ar ? 'جارٍ تحميل محرك بصمة الوجه...' : 'Loading Face ID engine...'));
    }
    const modelPromise = ensureFaceApi(msg => {
      if (hint && _faceGen === window._authFaceGen && !window._faceModelsReady) hint.textContent = msg;
    });
    modelPromise.catch(() => {});
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'user' }, width: { ideal: 640 }, height: { ideal: 480 } },
        audio: false,
      });
    } catch (_) {
      stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    }
    const vid = document.getElementById('auth-qr-video'), wrap = document.getElementById('auth-qr-cam-wrap');
    const stage = document.getElementById('stu-qr-stage');
    if (_faceGen !== window._authFaceGen || !vid) {
      stream.getTracks().forEach(t => t.stop());
      return;
    }
    _authFaceStream = stream;
    vid.classList.toggle('cam-mirrored', _shouldMirrorTrack(stream, 'user'));
    vid.srcObject = _authFaceStream;
    await vid.play();
    if (stage) stage.classList.add('hidden-cam');
    if (wrap) { wrap.style.display = ''; wrap.classList.remove('detected'); wrap.classList.add('live', 'face-mode'); }
    const btn = document.getElementById('auth-face-btn');
    if (btn) {
      btn.classList.add('cam-on');
      btn.innerHTML = `<span class="stu-live-dot" aria-hidden="true"></span><span>${ar ? 'إيقاف كاميرا الوجه' : 'Stop Face Camera'}</span>`;
    }
    if (hint) {
      hint.textContent = window._faceModelsReady
        ? (ar ? 'انظر مباشرةً للكاميرا بإضاءة واضحة...' : 'Look directly at the camera...')
        : (window._faceLastStatus || (ar ? 'جارٍ تحميل محرك بصمة الوجه...' : 'Loading Face ID engine...'));
    }
    await modelPromise;
    if (!_authFaceStream || _faceGen !== window._authFaceGen) return;
    if (hint) hint.textContent = ar ? 'انظر مباشرةً للكاميرا بإضاءة واضحة...' : 'Look directly at the camera...';
    const scaleOpts = [
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 224, scoreThreshold: 0.34 }),
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 160, scoreThreshold: 0.32 }),
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 320, scoreThreshold: 0.30 }),
    ];
    let scaleIdx = 0;
    const frameCanvas = document.createElement('canvas');
    const frameCtx = frameCanvas.getContext('2d', { willReadFrequently: false });
    const samples = [];
    let last = 0, busy = false, busySince = 0, errCount = 0, missCount = 0, switchedCpu = false;
    const tryCpuFallback = async () => {
      if (switchedCpu) return;
      const tf = window.faceapi?.tf;
      if (!tf || typeof tf.setBackend !== 'function') return;
      if (typeof tf.getBackend === 'function' && tf.getBackend() === 'cpu') return;
      switchedCpu = true;
      try {
        if (hint && _faceGen === window._authFaceGen) hint.textContent = ar ? 'جارٍ تحسين استجابة الكاميرا...' : 'Optimizing camera detection...';
        await tf.setBackend('cpu');
        await tf.ready();
      } catch (_) {}
    };
    const tick = now => {
      if (!_authFaceStream || _faceGen !== window._authFaceGen) return;
      // Watchdog: unlock if a frame takes abnormally long, but don't force CPU backend (CPU freezes Chrome on ResNet!)
      if (busy && busySince && now - busySince > 6000) {
        busy = false;
        busySince = 0;
      }
      if (!busy && now - last > 220 && vid.readyState >= 2 && vid.videoWidth > 0 && vid.currentTime > 0) {
        last = now;
        busy = true;
        busySince = now;
        const maxDim = 360;
        const sc = Math.min(1, maxDim / Math.max(vid.videoWidth, vid.videoHeight));
        const tw = Math.max(1, Math.round(vid.videoWidth * sc));
        const th = Math.max(1, Math.round(vid.videoHeight * sc));
        if (frameCanvas.width !== tw || frameCanvas.height !== th) {
          frameCanvas.width = tw; frameCanvas.height = th;
        }
        frameCtx.drawImage(vid, 0, 0, tw, th);
        const myGen = _faceGen;
        window.faceapi.detectSingleFace(frameCanvas, scaleOpts[scaleIdx]).withFaceLandmarks(true).withFaceDescriptor()
          .then(hit => {
            if (!_authFaceStream || myGen !== window._authFaceGen) return;
            errCount = 0;
            if (!hit || !hit.descriptor) {
              missCount += 1;
              scaleIdx = (scaleIdx + 1) % scaleOpts.length;
              if (wrap) wrap.classList.remove('detected');
              if (missCount === 8 && hint && samples.length === 0) {
                hint.textContent = ar ? 'أبعد الهاتف قليلاً وتأكد من إضاءة الوجه...' : 'Move slightly back & face good light...';
              }
              return;
            }
            missCount = 0;
            const box = hit.detection.box;
            const minFaceW = Math.min(44, tw * 0.14);
            if (box.width < minFaceW) {
              if (wrap) wrap.classList.remove('detected');
              if (hint) hint.textContent = ar ? 'اقترب قليلاً من الكاميرا...' : 'Move slightly closer to the camera...';
              return;
            }
            if (box.height > th * 0.92) {
              if (wrap) wrap.classList.remove('detected');
              if (hint) hint.textContent = ar ? 'أبعد الهاتف قليلاً لظهور الوجه كاملاً...' : 'Move slightly back so your full face fits...';
              return;
            }
            if (wrap) wrap.classList.add('detected');
            samples.push(hit.descriptor);
            if (samples.length < 2) {
              if (hint) hint.textContent = ar ? `تم رصد الوجه — جارٍ التحقق (${samples.length}/2)...` : `Face detected — verifying (${samples.length}/2)...`;
              return;
            }
            const avg = new Array(128).fill(0);
            for (const sp of samples) { for (let k = 0; k < 128; k++) avg[k] += sp[k]; }
            const vec = avg.map(x => Math.round((x / samples.length) * 100000) / 100000);
            stopAuthFaceCam();
            submitFaceLogin(vec);
          })
          .catch(() => {
            if (!_authFaceStream || myGen !== window._authFaceGen) return;
            errCount += 1;
            if (errCount >= 3) tryCpuFallback();
          })
          .finally(() => {
            if (myGen === window._authFaceGen) {
              busy = false;
              busySince = 0;
            }
          });
      }
      if (!_authFaceStream || _faceGen !== window._authFaceGen) return;
      _authFaceRaf = requestAnimationFrame(tick);
    };
    _authFaceRaf = requestAnimationFrame(tick);
  } catch (err) {
    stopAuthFaceCam();
    if (errEl) {
      errEl.textContent = err?.message || (ar ? 'تعذّر فتح الكاميرا لتسجيل الدخول بالوجه.' : 'Could not open camera for Face ID.');
      errEl.classList.add('show');
    }
  }
}
async function submitFaceLogin(descriptor) {
  const card = document.getElementById('auth-card'), btn = document.getElementById('auth-face-btn'), errEl = document.getElementById('auth-err');
  const ar = state.lang === 'ar';
  const rememberMe = document.getElementById('qr-remember')?.checked !== false;
  if (errEl) errEl.classList.remove('show');
  if (btn) btn.disabled = true;
  setStuOverlay('loading', ar ? 'جارٍ التحقق من بصمة الوجه...' : 'Verifying Face ID...', ar ? 'يتم تسجيل دخولك الآن' : 'Signing you in');
  try {
    const res = await api('/auth/login-face', { method: 'POST', body: { descriptor, study_mode: state.studyMode || 'morning', remember_me: rememberMe } });
    if (res.study_mode) state.studyMode = res.study_mode;
    stopAuthFaceCam();
    if (card) card.classList.add('is-success');
    setStuOverlay('success', ar ? 'تم التعرف على الوجه!' : 'Face Verified!', res.user?.name || (ar ? 'أهلاً بك في بوابة الطالب' : 'Welcome to Student Portal'));
    await new Promise(r => setTimeout(r, 420));
    enterApp(res.user);
  } catch (err) {
    setStuOverlay(null);
    if (errEl) { errEl.textContent = err.message; errEl.classList.add('show'); }
    if (card) { card.classList.remove('shake'); void card.offsetWidth; card.classList.add('shake'); }
  } finally {
    if (btn) btn.disabled = false;
  }
}

function enterApp(user) {
  state.user = user;
  const authScreen = document.getElementById('auth-screen');
  const authCard = document.getElementById('auth-card');
  authScreen.classList.remove('active', 'student-portal');
  if (authCard) authCard.classList.remove('student-card', 'is-success');
  const isStuApp = user?.role === 'Student';
  document.getElementById('app-shell')?.classList.toggle('student-app', isStuApp);
  document.body.classList.toggle('student-mode', isStuApp);
  document.getElementById('u-name').textContent = user.name;
  const avEl = document.getElementById('u-avatar');
  if (avEl) avEl.textContent = (user.name || 'V').trim().charAt(0).toUpperCase();
  const roleDisp = state.lang === 'ar' ? (AR_DICT[user.role] || user.role) : user.role;
  document.getElementById('u-role').innerHTML = `${esc(roleDisp)} · <span class="at-handle">@${esc(user.username)}</span>`;
  buildNav();
  const deptSpec = NAV_SPECS.find(x => x[0] === 'departments');
  if (deptSpec && deptSpec[3]()) refreshNavDeptTree();
  const notifSpec = NAV_SPECS.find(x => x[0] === 'notifications');
  const canNotif = !!(notifSpec && notifSpec[3]());
  const mbell = document.getElementById('mobile-bell-btn');
  if (mbell) mbell.style.display = canNotif ? 'inline-flex' : 'none';
  document.getElementById('app-shell').classList.add('active');
  const rawHash = (window.location.hash || '').replace(/^#/, '');
  const initialPage = (rawHash && document.getElementById('page-' + rawHash) && NAV_SPECS.some(x => x[0] === rawHash && x[3]())) ? rawHash : 'dashboard';
  try { history.replaceState(_historySnapshot(initialPage), '', '#' + initialPage); } catch (_) {}
  requestAnimationFrame(() => navigate(initialPage, { push: false }));
  if (isStuApp) {
    refreshUnreadBadge(false);
    startStudentNotifPoll();
    syncWebPushSilent();
  }
  updatePwaInstallButtons();
  if (user.is_platform_developer) initAutoSyncLoop();
}

document.getElementById('logout-btn').onclick = async () => {
  const wasStudent = state.user?.role === 'Student';
  try {
    if ('serviceWorker' in navigator && 'PushManager' in window) {
      const reg = await navigator.serviceWorker.getRegistration('/');
      const sub = await reg?.pushManager?.getSubscription();
      if (sub?.endpoint) await api('/notifications/unsubscribe', { method: 'POST', body: { endpoint: sub.endpoint } }).catch(() => {});
    }
  } catch (_) {}
  await api('/auth/logout', { method: 'POST' }).catch(() => {});
  resetSessionState();
  toast('Signed out.', 'info');
  if (wasStudent && window.location.pathname.replace(/\/+$/, '') !== '/student') {
    try { history.replaceState({}, '', '/student'); } catch (_) {}
  }
  showAuth();
};

/* ---------- Dashboard ---------- */
async function loadDashboard() {
  const el = document.getElementById('page-dashboard');
  const h = new Date().getHours(), greet = h < 12 ? 'Good Morning' : h < 18 ? 'Good Afternoon' : 'Good Evening';
  if (state.user?.is_platform_developer) {
    const ar = state.lang === 'ar';
    const ov = await api('/platform/overview');
    const t = ov.totals || {};
    const cols = ov.colleges || [];
    window._colRows = cols;
    const kpis = [
      [ar ? 'حسابات الكليات' : 'College Accounts', t.colleges || 0, 'var(--cyan)', 'building'],
      [ar ? 'الأقسام' : 'Departments', t.departments || 0, 'var(--violet)', 'sections'],
      [ar ? 'الطلبة' : 'Students', t.students || 0, 'var(--emerald)', 'students'],
      [ar ? 'المستخدمون' : 'Users', t.users || 0, 'var(--amber)', 'accounts'],
    ];
    el.innerHTML = `
      <div class="hero-banner">
        <div>
          <div class="page-title">${ar ? 'لوحة المطور' : 'Developer Console'}</div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn btn-primary" onclick="openCreateCollegeModal()">${ar ? '+ إنشاء حساب جديد' : '+ Create Account'}</button>
          <button class="btn" onclick="navigate('colleges')">${ar ? 'إدارة الحسابات' : 'Manage Accounts'}</button>
        </div>
      </div>
      <div class="kpi-grid cols-4">${kpis.map((x, i) => `
        <div class="glass glass-hover kpi-card" style="--kpi-c:${x[2]};animation-delay:${i * 45}ms">
          <div class="kpi-label"><span>${x[0]}</span><span class="kpi-ico">${icon(x[3], 16)}</span></div>
          <div class="kpi-val">${esc(x[1])}</div>
        </div>`).join('')}</div>
      <div class="glass" style="padding:18px 20px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px;flex-wrap:wrap">
          <div class="section-title">${ar ? 'الحسابات والكليات المسجّلة' : 'Registered College Accounts'} (${cols.length})</div>
          <button type="button" class="btn btn-ghost btn-sm" onclick="navigate('colleges')">${ar ? 'عرض الكل' : 'View All'}</button>
        </div>
        ${cols.length ? `<div class="record-list">${cols.slice(0, 15).map(c => `<div class="glass record-row st-${c.is_active ? 'active' : 'disabled'}" style="cursor:pointer" onclick="openCollegeDetailsModal(${c.id})">
          <div class="record-lead">
            <div class="record-avatar">${esc((c.name || 'C').trim().slice(0, 1).toUpperCase())}</div>
            <div class="record-main">
              <div class="record-title-row">
                <span class="record-title">${esc(c.name)}</span>
                ${c.admin_username ? `<code class="mono at-handle" dir="ltr" style="font-size:11.8px;color:var(--cyan)">@${esc(c.admin_username)}</code>` : ''}
                <span class="badge ${c.is_active ? 'b-present' : 'b-disabled'}">${c.is_active ? (ar ? 'مفعّل' : 'Active') : (ar ? 'موقوف' : 'Suspended')}</span>
              </div>
              <div class="record-meta">
                ${c.university_name ? `<span class="meta-chip">${icon('building', 13)} ${esc(c.university_name)}</span>` : ''}
                ${c.admin_name ? `<span class="meta-chip">${icon('user', 13)} ${esc(c.admin_name)}</span>` : ''}
                <span class="meta-chip">${icon('sections', 13)} ${ar ? 'الأقسام:' : 'Depts:'} <b>${c.departments}</b></span>
                <span class="meta-chip">${icon('students', 13)} ${ar ? 'الطلبة:' : 'Students:'} <b>${c.students}</b></span>
              </div>
            </div>
          </div>
          <div class="record-aside">
            <button type="button" class="btn btn-primary btn-sm" onclick="event.stopPropagation();openCollegeDetailsModal(${c.id})">${ar ? 'التفاصيل' : 'Inspect'}</button>
          </div>
        </div>`).join('')}</div>` : `<div class="empty-state" style="padding:28px 16px">${icon('building', 34)}<div class="muted">${ar ? 'لا توجد حسابات مضافة بعد. اضغط «+ إنشاء حساب جديد» للبدء.' : 'No accounts yet. Click "+ Create Account" to get started.'}</div></div>`}
      </div>`;
    return;
  }
  const d = await api('/dashboard');
  if (d.mode === 'student' || state.user?.role === 'Student') {
    const ar = state.lang === 'ar';
    let profHTML = `<div class="glass" style="padding:28px"><div class="section-title">${ar ? 'حضورك الشخصي' : 'Your Attendance'}</div><p class="muted" style="margin-top:6px">${ar ? 'افتح قسم الحضور من القائمة الجانبية لعرض سجلاتك.' : 'Open the Attendance tab in the sidebar to view your attendance history.'}</p></div>`;
    try {
      const [p, mats, mySched, inboxData, upExams] = await Promise.all([
        api('/students/me/profile'),
        api('/materials').catch(() => []),
        api('/schedules').catch(() => null),
        api('/notifications/inbox').catch(() => ({ items: [], unread_count: 0, my_devices: 0 })),
        api('/exams?scope=upcoming').catch(() => []),
      ]);
      setUnreadBadge(inboxData?.unread_count || 0);
      const s = p.student, st = p.stats;
      const card = await api(`/students/${s.id}/id-card`).catch(() => null);
      if (card) {
        try { localStorage.setItem('vai_offline_card', JSON.stringify({ card, student: s, saved_at: Date.now() })); } catch (_) {}
      }
      const urgentUnreads = (inboxData?.items || []).filter(n => n.priority === 'urgent' && !n.is_read).slice(0, 2);
      const urgentHTML = urgentUnreads.map(n => `<div class="glass notif-banner urgent stu-sec-anim" id="urgent-banner-${n.id}">
        <div style="min-width:0;flex:1">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
            <span class="badge b-absent">${ar ? 'إعلان عاجل' : 'Urgent'}</span>
            <b>${esc(n.title)}</b>
            <span class="muted" style="font-size:11.5px">· ${esc(n.sender_name || '')}</span>
          </div>
          <div class="notif-body" style="margin-top:6px;font-size:13px">${esc(n.body)}</div>
        </div>
        <button type="button" class="btn btn-sm" onclick="markNotifRead(${n.id}, true)">${icon('check', 14)} <span>${ar ? 'تمت القراءة' : 'Acknowledge'}</span></button>
      </div>`).join('');
      const pushState = await getWebPushClientState();
      const pushBarHTML = (!pushState.subscribed && pushState.status !== 'denied' && pushState.status !== 'unsupported') ? `
        <div class="glass notif-banner stu-sec-anim" id="stu-push-bar" style="animation-delay:40ms">
          <div style="display:flex;align-items:center;gap:10px;min-width:0;flex:1">
            <span class="kpi-ico">${icon('bell', 16)}</span>
            <div style="min-width:0">
              <div style="font-weight:700;font-size:13.5px">${pushState.needsIosInstall ? (ar ? 'ثبّت التطبيق لتصلك إشعارات الكلية' : 'Install App to Enable Push Alerts') : (ar ? 'تفعيل إشعارات الكلية والمحاضرات' : 'Enable College & Lecture Push Alerts')}</div>
              <div class="muted" style="font-size:12px">${pushState.needsIosInstall ? (ar ? 'في آيفون: اضغط زر المشاركة ثم «إضافة إلى الشاشة الرئيسية» لتفعيل الإشعارات الفورية.' : 'On iPhone: tap Share then Add to Home Screen to receive push notifications.') : (ar ? 'تصلك تبليغات الكلية وتنبيهات الغياب فوراً على شاشة هاتفك.' : 'Receive college announcements and absence alerts directly on your device.')}</div>
            </div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            ${pushState.needsIosInstall
              ? `<button type="button" class="btn btn-primary btn-sm" onclick="triggerPwaInstall()">${icon('phone', 14)} <span>${ar ? 'طريقة التثبيت' : 'How to Install'}</span></button>`
              : `<button type="button" class="btn btn-primary btn-sm" onclick="enableWebPush(this)">${icon('bell', 14)} <span>${ar ? 'تفعيل الإشعارات' : 'Enable Push'}</span></button>`}
          </div>
        </div>` : '';
      const absPct = st.expected > 0 ? Math.round((1000 * st.absent) / st.expected) / 10 : 0;
      const warnTone = absPct >= 20 ? '' : absPct >= 15 ? 'tone-amber' : 'tone-blue';
      const warnColor = absPct >= 20 ? 'var(--danger)' : absPct >= 15 ? 'var(--amber)' : 'var(--cyan)';
      const warnHTML = absPct >= 10 ? `<div class="glass stu-alert-card ${warnTone} stu-sec-anim" style="animation-delay:60ms">
        <b style="color:${warnColor}">
          ${absPct >= 20 ? (ar ? 'تنبيه حرمان بالغياب (20%+)' : 'Dismissal Risk (20%+)') : absPct >= 15 ? (ar ? 'إنذار نهائي بالغياب (15%+)' : 'Final Absence Warning (15%+)') : (ar ? 'إنذار أولي بالغياب (10%+)' : 'First Absence Warning (10%+)')}
        </b> — ${ar ? `نسبة غيابك الحالية ${absPct}% (${st.absent} من ${st.expected} محاضرة).` : `Current absence rate: ${absPct}% (${st.absent} of ${st.expected} lectures).`}
      </div>` : '';
      const cardFaces = card ? buildLuxuryCardFaces(card, s, ar) : null;
      const qrCardHTML = card ? `<div class="glass stu-id-showcase stu-sec-anim" style="animation-delay:80ms">
        <div class="vai-card-inline" oncontextmenu="return false">${cardFaces.front}</div>
      </div>` : '';
      const subjRows = (p.by_subject || []).map((b, idx) => {
        const rate = b.rate ?? 0;
        const barCol = b.absence_pct >= 20 ? 'var(--danger)' : b.absence_pct >= 10 ? 'var(--amber)' : 'var(--emerald)';
        return `<div class="feed-row" style="flex-direction:column;align-items:stretch;gap:8px">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
            <div style="min-width:0;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(b.subject)} <span class="muted mono" style="font-size:11.5px;font-weight:500">${esc(b.subject_code)}</span></div>
            <div style="display:flex;align-items:center;gap:8px;flex-shrink:0">
              ${b.absence_pct >= 10 ? `<span class="badge ${b.absence_pct>=20?'b-error':'b-warning'}">${ar ? `غياب ${b.absence_pct}%` : `Abs ${b.absence_pct}%`}</span>` : ''}
              <b style="color:${barCol};font-variant-numeric:tabular-nums">${rate}%</b>
            </div>
          </div>
          <div class="stu-progress-track">
            <div class="stu-progress-fill" style="width:${Math.min(100, Math.max(0, rate))}%;background:${barCol};animation-delay:${idx * 65 + 140}ms"></div>
          </div>
          <div class="muted" style="font-size:11.5px">${ar ? `حاضر ${b.present} · متأخر ${b.late} · مجاز ${b.excused} · غائب ${b.absent}` : `Present ${b.present} · Late ${b.late} · Excused ${b.excused} · Absent ${b.absent}`}</div>
        </div>`;
      }).join('') || `<div class="muted">${ar ? 'لا توجد مواد مسجلة بعد.' : 'No subject records yet.'}</div>`;
      const matItems = (mats || []).slice(0, 5).map(m => `<div class="feed-row" style="justify-content:space-between;align-items:center;gap:12px">
        <div style="min-width:0">
          <b style="display:block;font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(m.title)}</b>
          <div class="muted" style="font-size:11.5px;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(m.filename || '')}${m.description ? ` · ${esc(m.description)}` : ''}</div>
        </div>
        <a class="btn btn-sm" style="flex-shrink:0" href="/api/materials/${m.id}/download" download>${icon('download', 14)} ${ar ? 'تحميل' : 'Get'}</a>
      </div>`).join('') || `<div class="muted">${ar ? 'لا توجد ملفات مرفوعة لقسمك حالياً.' : 'No handouts uploaded for your department yet.'}</div>`;
      const recRows = (p.records || []).slice(0, 10).map(r => `<tr>
        <td class="mono" style="font-size:12px;color:var(--muted)">${esc(r.date)}</td>
        <td><b>${esc(r.subject)}</b></td>
        <td class="muted">${esc(r.room || '—')}</td>
        <td><span class="badge b-${r.status}">${esc(ar ? (AR_DICT[r.status] || r.status) : r.status)}</span></td>
      </tr>`).join('') || `<tr><td colspan="4" class="muted">${ar ? 'لا توجد سجلات حضور بعد.' : 'No attendance records yet.'}</td></tr>`;
      const recAbsHTML = (p.recent_absences && p.recent_absences.length) ? `<div class="glass stu-alert-card stu-sec-anim" style="animation-delay:120ms">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px">
          <div class="section-title" style="color:var(--danger)">${ar ? `إشعارات الغياب الأخيرة (${p.recent_absences.length})` : `Recent Absences (${p.recent_absences.length})`}</div>
        </div>
        ${p.recent_absences.map(a => `<div class="feed-row" style="gap:8px;flex-wrap:wrap;margin-bottom:6px">
          <div>
            <b>${esc(a.subject)}</b> <span class="muted mono" style="font-size:11.5px">${esc(a.subject_code)}</span>
            <div class="muted" style="font-size:12px;margin-top:2px">${esc(a.instructor)} · ${esc(a.date)}${a.start_time ? ` · ${esc(a.start_time)}` : ''}</div>
          </div>
          <span class="badge b-absent">${ar ? 'غائب' : 'Absent'}</span>
        </div>`).join('')}
      </div>` : '';
      const _jsDayKeys = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'];
      const _todayKey = _jsDayKeys[new Date().getDay()];
      const _todayEntry = mySched?.days?.[_todayKey] || { off: false, slots: [] };
      const _todayHasAny = mySched && (mySched.has_image || Object.values(mySched.days || {}).some(d => d?.slots?.length));
      const schedDashHTML = _todayHasAny ? `<div class="glass stu-card-pad stu-sec-anim" style="animation-delay:160ms;flex:1">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px">
          <div class="section-title">${ar ? `محاضرات اليوم (${_SCHED_DAYS.find(x=>x[0]===_todayKey)?.[1] || ''})` : "Today's Classes"}</div>
          <button type="button" class="btn btn-ghost btn-sm" onclick="navigate('schedules')">${ar ? 'الجدول الكامل' : 'View All'}</button>
        </div>
        ${_todayEntry.off
          ? `<span class="badge b-warning">${ar ? 'اليوم عطلة' : 'Day Off'}</span>`
          : ((_todayEntry.slots || []).length
            ? `<div style="display:flex;flex-direction:column;gap:8px">${_todayEntry.slots.map(sl => `<div class="feed-row" style="gap:10px;flex-wrap:wrap;justify-content:space-between;align-items:center;margin-bottom:0">
                <div style="min-width:0"><b>${esc(sl.subject)}</b>${sl.room ? `<div class="muted" style="font-size:11.5px;margin-top:2px">${esc(sl.room)}${sl.instructor ? ` · ${esc(sl.instructor)}` : ''}</div>` : ''}</div>
                <span class="stu-time-pill">${_fmt12h(sl.start)} — ${_fmt12h(sl.end)}</span>
              </div>`).join('')}</div>`
            : `<div class="muted" style="font-size:12.5px">${ar ? 'لا توجد محاضرات اليوم.' : 'No classes scheduled today.'}</div>`)}
      </div>` : '';
      const summaryHTML = `<div class="glass stu-summary-card stu-sec-anim" style="animation-delay:110ms">
        <div class="stu-summary-top">
          <div>
            <div class="muted" style="font-size:12.5px;font-weight:500">${ar ? 'نسبة الحضور العامة' : 'Overall Attendance'}</div>
            <div class="stu-summary-rate" data-stu-target="${st.rate ?? 0}" data-stu-suffix="${st.rate != null ? '%' : ''}" data-stu-dec="1" data-stu-fallback="${st.rate == null ? '—' : `${st.rate}%`}">${st.rate == null ? '—' : `${st.rate}%`}</div>
          </div>
          <span class="stu-hero-badge">${esc(s.section || '')}</span>
        </div>
        <div class="stu-summary-pills">
          <div class="stu-mini-stat"><div class="stu-mini-num" style="color:var(--emerald)">${st.present || 0}</div><div class="stu-mini-lbl">${ar ? 'حاضر' : 'Present'}</div></div>
          <div class="stu-mini-stat"><div class="stu-mini-num" style="color:var(--amber)">${st.late || 0}</div><div class="stu-mini-lbl">${ar ? 'متأخر' : 'Late'}</div></div>
          <div class="stu-mini-stat"><div class="stu-mini-num" style="color:var(--cyan)">${st.excused || 0}</div><div class="stu-mini-lbl">${ar ? 'مجاز' : 'Excused'}</div></div>
          <div class="stu-mini-stat"><div class="stu-mini-num" style="color:var(--danger)">${st.absent || 0}</div><div class="stu-mini-lbl">${ar ? 'غائب' : 'Absent'}</div></div>
        </div>
      </div>`;
      const instSub = [s.department, s.stage, s.section].filter(Boolean).join(' · ');
      const examsDashHTML = (upExams && upExams.length) ? `<div class="glass stu-card-pad stu-sec-anim" style="animation-delay:175ms">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px">
          <div class="section-title" style="display:flex;align-items:center;gap:7px">${icon('exam', 17)}<span>${ar ? `الامتحانات القادمة (${upExams.length})` : `Upcoming Exams (${upExams.length})`}</span></div>
          <button type="button" class="btn btn-ghost btn-sm" onclick="navigate('exams')">${ar ? 'عرض الكل' : 'View All'}</button>
        </div>
        <div style="display:flex;flex-direction:column;gap:9px">
          ${upExams.slice(0, 4).map(ex => {
            const eff = ex.effective_status || (ex.is_past ? 'ended' : 'scheduled');
            const typeLbl = ar ? (ex.exam_type_label_ar || 'كوز') : (ex.exam_type_label_en || 'Quiz');
            const typeCls = ex.exam_type === 'midterm' ? 't-midterm' : (ex.exam_type === 'custom' ? 't-custom' : 't-quiz');
            let whenBadge = '';
            if (eff === 'in_progress') {
              whenBadge = `<span class="badge b-present"><span class="exam-live-dot" aria-hidden="true"></span>${ar ? 'جاري الآن' : 'In Progress'}</span>`;
            } else if (eff === 'cancelled') {
              whenBadge = `<span class="badge b-absent">${ar ? 'امتحان ملغي' : 'Cancelled'}</span>`;
            } else if (eff === 'postponed') {
              whenBadge = `<span class="badge b-warning">${ar ? 'امتحان مؤجل' : 'Postponed'}</span>`;
            } else if (eff === 'ended') {
              whenBadge = `<span class="badge b-closed">${ar ? 'امتحان منتهي' : 'Ended'}</span>`;
            } else if (ex.is_today) {
              whenBadge = `<span class="badge b-warning">${ar ? 'اليوم' : 'Today'}</span>`;
            } else if (ex.days_until === 1) {
              whenBadge = `<span class="badge b-warning">${ar ? 'غداً' : 'Tomorrow'}</span>`;
            } else {
              whenBadge = `<span class="badge b-scheduled">${ar ? `بعد ${ex.days_until} يوم` : `In ${ex.days_until}d`}</span>`;
            }
            const rowCls = `exam-dash-row${eff === 'in_progress' ? ' is-live' : ''}${eff === 'postponed' ? ' is-postponed' : ''}`;
            const rangeText = (ex.scope_from || ex.scope_to)
              ? `${ex.scope_from ? `${ar ? 'من' : 'From'}: ${esc(ex.scope_from)}` : ''}${ex.scope_from && ex.scope_to ? ' ← ' : ''}${ex.scope_to ? `${ar ? 'إلى' : 'To'}: ${esc(ex.scope_to)}` : ''}`
              : '';
            return `<div class="${rowCls}">
              <div style="min-width:0;flex:1">
                <div style="display:flex;align-items:center;gap:7px;flex-wrap:wrap">
                  <b style="font-size:13.5px">${esc(ex.title)}</b>
                  <span class="exam-type-pill ${typeCls}">${esc(typeLbl)}</span>
                  <span class="badge b-active">${esc(ex.subject)}</span>
                  ${whenBadge}
                </div>
                <div class="muted" style="font-size:12px;margin-top:4px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">
                  <span>${esc(ar ? ex.day_name_ar : ex.day_name_en)} · <span class="mono">${esc(ex.exam_date)}</span></span>
                  <span>· ${_fmt12h(ex.start_time)}${ex.effective_end_time ? ` - ${_fmt12h(ex.effective_end_time)}` : ''}</span>
                  ${ex.room ? `<span>· ${icon('pin', 12)} ${esc(ex.room)}</span>` : ''}
                  ${ex.instructor_name ? `<span>· ${esc(ex.instructor_name)}</span>` : ''}
                </div>
                ${(eff === 'postponed' || eff === 'cancelled') && ex.status_note ? `<div style="font-size:12px;margin-top:4px;color:var(--amber);font-weight:600">${esc(ex.status_note)}</div>` : ''}
                ${rangeText ? `<div style="font-size:12px;margin-top:4px;color:var(--cyan);font-weight:600">${rangeText}</div>` : ''}
                ${ex.caption ? `<div class="muted" style="font-size:12px;margin-top:3px">${esc(ex.caption.length > 140 ? ex.caption.slice(0, 140) + '…' : ex.caption)}</div>` : ''}
              </div>
              ${ex.has_attachment ? `<a class="btn btn-primary btn-sm" style="flex-shrink:0" href="/api/exams/${ex.id}/attachment" download="${esc(ex.attachment_filename)}">${icon('download', 14)} <span>${ar ? 'ملف المادة' : 'Material'}</span></a>` : ''}
            </div>`;
          }).join('')}
        </div>
      </div>` : '';
      profHTML = `
        ${urgentHTML}
        ${pushBarHTML}
        ${warnHTML}
        <div class="stu-hero-grid">
          ${qrCardHTML}
          <div class="stu-side-stack">
            ${summaryHTML}
            ${schedDashHTML}
          </div>
        </div>
        <div class="vai-dev-stu-wrap stu-sec-anim" style="animation-delay:145ms">
          ${devCreditHTML()}
        </div>
        ${examsDashHTML}
        ${recAbsHTML}
        <div class="split-2">
          <div class="glass stu-card-pad stu-sec-anim" style="animation-delay:200ms">
            <div class="section-title" style="margin-bottom:14px">${ar ? 'المواد الدراسية' : 'Subjects'}</div>
            ${subjRows}
          </div>
          <div class="glass stu-card-pad stu-sec-anim" style="animation-delay:240ms">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
              <div class="section-title">${ar ? 'الملفات والملازم' : 'Latest Handouts'}</div>
              <button type="button" class="btn btn-ghost btn-sm" onclick="navigate('materials')">${ar ? 'الكل' : 'All'}</button>
            </div>
            ${matItems}
          </div>
        </div>
        <div class="split-2">
          <div class="glass chart-card stu-card-pad stu-sec-anim" style="animation-delay:280ms">
            <div class="section-title">${ar ? 'الحضور الشهري' : 'Monthly Trend'}</div>
            <div class="muted" style="margin-top:2px">${esc(instSub)}</div>
            <div class="chart-wrap">${barChartSVG(p.monthly, 'var(--cyan)', 'var(--emerald)')}</div>
          </div>
          <div class="glass table-card stu-sec-anim" style="animation-delay:320ms">
            <div class="section-title" style="padding:4px 8px 12px">${ar ? 'آخر السجلات' : 'Recent Activity'}</div>
            <table><thead><tr><th>${ar ? 'التاريخ' : 'Date'}</th><th>${ar ? 'المادة' : 'Subject'}</th><th>${ar ? 'القاعة' : 'Room'}</th><th>${ar ? 'الحالة' : 'Status'}</th></tr></thead><tbody>${recRows}</tbody></table>
          </div>
        </div>`;
    } catch (_) {}
    const unreadCnt = state.unreadNotifs || 0;
    el.innerHTML = `<div class="hero-banner stu-sec-anim">
      <div>
        <div class="page-title">${ar ? 'مرحباً' : greet}، ${esc(state.user.name)}</div>
        <div class="page-sub">${ar ? 'بوابة الطالب — ملخص الحضور والبطاقة الرقمية' : 'Student Portal — Attendance & Digital ID'}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
        <button type="button" class="btn btn-sm" onclick="navigate('notifications')">${icon('bell', 14)} <span>${ar ? 'الإشعارات' : 'Alerts'}</span>${unreadCnt ? `<span class="nav-badge">${unreadCnt}</span>` : ''}</button>
        ${!isPwaStandalone() ? `<button type="button" class="btn btn-sm" onclick="triggerPwaInstall()">${icon('phone', 14)} <span>${ar ? 'تثبيت التطبيق' : 'Install App'}</span></button>` : ''}
        <button type="button" class="btn btn-primary btn-sm" onclick="openStudentTelegramBot(this)">${icon('send', 14)} <span>${ar ? 'ربط تيليجرام' : 'Connect Telegram'}</span></button>
      </div>
    </div>${profHTML}`;
    el.querySelectorAll('.stu-summary-rate[data-stu-fallback]').forEach(v => {
      if (v.dataset.stuFallback !== '—') {
        animateCounter(v, parseFloat(v.dataset.stuTarget || 0), v.dataset.stuSuffix || '', parseInt(v.dataset.stuDec || 0));
      }
    });
    return;
  }
  const ar = state.lang === 'ar';
  const k = d.kpis;
  const kpis = [
    [ar ? 'إجمالي الطلبة' : 'Total Students', k.total_students, '', 0, 'var(--cyan)', 'sections'],
    [ar ? 'الحضور اليوم' : 'Present Today', k.present_today, '', 0, 'var(--emerald)', 'attendance'],
    [ar ? 'الغياب اليوم' : 'Absent Today', k.absent_today, '', 0, 'var(--amber)', 'reports'],
    [ar ? 'نسبة الحضور' : 'Attendance Rate', k.attendance_rate, '%', 1, 'var(--violet)', 'dashboard'],
    [ar ? 'محاضرات جارية' : 'Active Lectures', k.active_lectures, '', 0, 'var(--cyan)', 'lectures'],
    [ar ? 'المواد الدراسية' : 'Subjects', k.subjects, '', 0, 'var(--emerald)', 'subjects'],
  ];
  const instLine = [d.university_name, d.college_name].filter(Boolean).join(' · ');
  const greetText = ar ? (h < 12 ? 'صباح الخير' : h < 18 ? 'طاب مساؤك' : 'مساء الخير') : greet;
  const setupBanner = (!d.college_named && d.can_manage_settings) ? `
    <div class="glass" style="padding:16px 20px;border-color:rgba(56,189,248,0.38)">
      <div class="section-title" style="margin-bottom:4px">${ar ? 'أكمل إعداد حساب كليتك' : 'Name Your College'}</div>
      <div class="muted" style="margin-bottom:12px">${ar ? 'اكتب اسم الكلية (واسم الجامعة اختيارياً) ليظهر على بطاقات الطلبة والتقارير والملفات.' : 'Set your college name (and optional university name) for student ID cards and reports.'}</div>
      <form id="quick-college-name-form" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
        <input name="college_name" required style="flex:1 1 220px" placeholder="${ar ? 'اسم الكلية * (مثال: كلية الهندسة — الصباحي)' : 'College Name *'}"/>
        <input name="university_name" style="flex:1 1 200px" value="${esc(d.university_name || '')}" placeholder="${ar ? 'اسم الجامعة (اختياري)' : 'University Name (optional)'}"/>
        <button class="btn btn-primary" type="submit">${ar ? 'حفظ الاسم' : 'Save Name'}</button>
      </form>
    </div>` : '';
  el.innerHTML = `
    <div class="hero-banner">
      <div>
        <div class="page-title">${greetText}، ${esc(state.user.name)}</div>
        ${instLine ? `<div class="page-sub">${esc(instLine)}</div>` : ''}
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        ${d.can_record && state.user?.role !== 'Student' ? `<button class="btn btn-primary" onclick="quickStartLectureModal()">${icon('bolt', 15)} ${ar ? 'بدء محاضرة سريعة' : 'Quick Start Lecture'}</button>` : ''}
        <button class="btn" onclick="loadDashboard()">${ar ? 'تحديث' : 'Refresh'}</button>
      </div>
    </div>
    ${setupBanner}
    <div class="kpi-grid">${kpis.map((x, i) => `
      <div class="glass glass-hover kpi-card" style="--kpi-c:${x[4]};animation-delay:${i * 45}ms">
        <div class="kpi-label"><span>${x[0]}</span><span class="kpi-ico">${icon(x[5], 16)}</span></div>
        <div class="kpi-val" data-target="${x[1]}" data-suffix="${x[2]}" data-dec="${x[3]}">0</div>
      </div>`).join('')}</div>
    <div class="charts-grid">
      <div class="glass chart-card"><div class="section-title">${ar ? 'الحضور اليومي' : 'Daily Attendance'}</div><div class="muted">${ar ? 'آخر 14 يوماً' : 'Last 14 days'}</div><div class="chart-wrap">${lineChartSVG(d.daily, 'var(--cyan)')}</div></div>
      <div class="glass chart-card"><div class="section-title">${ar ? 'الحضور الأسبوعي' : 'Weekly Attendance'}</div><div class="muted">${ar ? 'مؤشر 8 أسابيع' : '8-week trend'}</div><div class="chart-wrap">${lineChartSVG(d.weekly, 'var(--violet)')}</div></div>
      <div class="glass chart-card"><div class="section-title">${ar ? 'الحضور حسب الشعبة' : 'Attendance by Section'}</div><div class="muted">${ar ? 'تحليل 30 يوماً' : '30-day breakdown'}</div><div class="chart-wrap">${barChartSVG(d.by_section, 'var(--cyan)', 'var(--emerald)')}</div></div>
      <div class="glass chart-card"><div class="section-title">${ar ? 'الحضور حسب المادة' : 'Attendance by Subject'}</div><div class="muted">${ar ? 'تحليل 30 يوماً' : '30-day breakdown'}</div><div class="chart-wrap">${barChartSVG(d.by_subject, 'var(--violet)', 'var(--cyan)')}</div></div>
    </div>
    <div class="split-2">
      <div class="glass" style="padding:18px 20px"><div class="section-title" style="margin-bottom:12px">${ar ? 'محاضرات اليوم' : "Today's Lectures"}</div>
        ${d.today_lectures.length ? d.today_lectures.map(l => `<div class="feed-row">
          <div><b>${esc(l.subject_code)}</b> · ${esc(l.section)} <div class="muted" style="margin-top:2px"><span class="mono">${esc(String(l.start_time||'').slice(0,5))}-${esc(String(l.end_time||'').slice(0,5))}</span> · ${esc(l.room)}</div></div>
          <div style="display:flex;gap:8px;align-items:center"><span class="badge b-${l.status}">${esc(ar ? (AR_DICT[l.status] || l.status) : l.status)}</span>
          ${d.can_record && l.status !== 'closed' ? `<button class="btn btn-sm btn-emerald" onclick="openScannerFor(${l.id})">${l.status==='active'?(ar?'مسح':'Scan'):(ar?'بدء':'Start')}</button>` : ''}</div>
        </div>`).join('') : `<div class="muted">${ar ? 'لا توجد محاضرات مجدولة اليوم.' : 'No lectures scheduled for today.'}</div>`}
      </div>
      <div class="glass" style="padding:18px 20px"><div class="section-title" style="margin-bottom:12px">${ar ? 'أحدث تسجيلات الحضور' : 'Recent Check-Ins'}</div>
        ${d.recent.length ? d.recent.map(r => `<div class="feed-row">
          <div><b>${esc(r.student)}</b> <span class="muted"><span class="mono">${esc(r.subject_code)}</span> · ${esc(String(r.time).slice(11,16))}</span></div>
          <span class="badge b-${r.status}">${esc(ar ? (AR_DICT[r.status] || r.status) : r.status)}</span>
        </div>`).join('') : `<div class="muted">${ar ? 'لا توجد سجلات حضور بعد.' : 'No attendance records yet.'}</div>`}
      </div>
    </div>
    ${(d.at_risk && d.at_risk.length) ? `<div class="glass" style="padding:18px 20px;border-color:rgba(245,158,11,0.35)">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <div class="section-title" style="color:var(--amber)">${ar ? 'تنبيهات الغياب والإنذارات الحرجة' : 'Absence Warnings & Critical Alerts'}</div>
        <span class="muted">${d.at_risk.length} ${ar ? 'طالب' : 'student(s)'}</span>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px">
        ${d.at_risk.map(x => {
          const bcls = x.level === 'dismissal' ? 'b-error' : 'b-warning';
          const lbl = x.level === 'dismissal'
            ? (ar ? 'خطر حرمان (20%+)' : 'Dismissal Risk (20%+)')
            : (x.level === 'final' ? (ar ? 'إنذار نهائي (15%+)' : 'Final Warning (15%+)') : (ar ? 'إنذار أول (10%+)' : 'First Warning (10%+)'));
          return `<div class="glass" style="padding:10px 14px;display:flex;justify-content:space-between;align-items:center;gap:8px;cursor:pointer" onclick="viewProfile(${x.id})">
            <div><b>${esc(x.full_name)}</b> <span class="muted">(${esc(x.student_number)}) · ${esc(x.section)}</span><div class="muted">${x.absent}/${x.expected} (${x.absence_pct}%)</div></div>
            <span class="badge ${bcls}">${lbl}</span>
          </div>`;
        }).join('')}
      </div>
    </div>` : ''}`;
  el.querySelectorAll('.kpi-val').forEach(v => animateCounter(v, parseFloat(v.dataset.target || 0), v.dataset.suffix, parseInt(v.dataset.dec || 0)));
  el.querySelectorAll('.charts-grid > .chart-card').forEach((c, idx) => {
    c.classList.add('vai-stagger');
    c.style.setProperty('--stagger-i', idx);
  });
  initSortableCharts(el.querySelector('.charts-grid'));
  const qcnf = document.getElementById('quick-college-name-form');
  if (qcnf) qcnf.onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    try {
      await api('/settings', { method: 'PUT', body: { college_name: (fd.college_name || '').trim(), university_name: (fd.university_name || '').trim() } });
      toast(ar ? 'تم حفظ اسم الكلية بنجاح!' : 'College name saved!', 'success');
      loadDashboard();
    } catch (err) { toast(err.message, 'error'); }
  };
}

async function quickStartLectureModal() {
  const ar = state.lang === 'ar';
  const [instructors, subs, secs, cfg] = await Promise.all([
    api('/instructors').catch(() => []),
    api('/subjects').catch(() => []),
    api('/sections').catch(() => []),
    api('/settings').catch(() => ({ attendance_timing: 'start' })),
  ]);
  const depts = [...new Set(secs.map(x => x.department).filter(Boolean))].sort();
  const curUid = state.user?.user_id;
  const defTiming = cfg.attendance_timing || 'start';
  const isAdminView = hasPerm('manage_users');
  const noSubs = !subs.length;
  openModal(ar ? 'بدء محاضرة سريعة' : 'Quick Start Lecture', `<form id="qs-lec-form">
    ${isAdminView ? `<div class="field"><label class="field-lbl">${ar ? 'الأستاذ' : 'Professor'}</label>
      <select name="instructor_user_id">
        <option value="">${ar ? 'تلقائي (حسب المادة / الحساب الحالي)' : 'Auto (Subject / Current Account)'}</option>
        ${instructors.map(u => `<option value="${u.id}" ${u.id===curUid?'selected':''}>${esc(u.name)} (@${esc(u.username)})</option>`).join('')}
      </select>
    </div>` : ''}
    <div class="field"><label class="field-lbl">${ar ? 'المادة الدراسية *' : 'Subject *'}</label>
      <select name="subject_id" required ${noSubs ? 'disabled' : ''}>
        ${noSubs
          ? `<option value="">${ar ? 'لا توجد مواد مرتبطة بحسابك بعد' : 'No subjects assigned to your account'}</option>`
          : subs.map(s => `<option value="${s.id}">${esc(s.label)}</option>`).join('')}
      </select>
    </div>
    <div class="split-2">
      <div class="field"><label class="field-lbl">${ar ? 'القسم' : 'Department'}</label>
        <select id="qs-dept-sel"><option value="">${ar ? 'كل الأقسام' : 'All Departments'}</option>${depts.map(d => `<option value="${esc(d)}">${esc(d)}</option>`).join('')}</select>
      </div>
      <div class="field"><label class="field-lbl">${ar ? 'الشعبة *' : 'Section *'}</label>
        <select id="qs-sec-sel" name="section_id" required></select>
      </div>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'توقيت تسجيل الحضور *' : 'Attendance Timing *'}</label>
      <select name="attendance_timing">
        <option value="start" ${defTiming==='start'?'selected':''}>${ar ? 'بداية المحاضرة (مع احتساب التأخير)' : 'Start of Lecture (Apply Late Threshold)'}</option>
        <option value="end" ${defTiming==='end'?'selected':''}>${ar ? 'نهاية المحاضرة / عند الخروج (بدون تأخير)' : 'End of Lecture / Exit (No Late Threshold)'}</option>
      </select>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'القاعة (اختياري)' : 'Room (Optional)'}</label><input name="room" placeholder="${ar ? 'مثال: قاعة B-204' : 'e.g. Hall B-204'}"/></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px">
      <button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button>
      <button class="btn btn-primary" type="submit" ${noSubs ? 'disabled' : ''}>${ar ? 'بدء المحاضرة والماسح الآن' : 'Start Live Session Now'}</button>
    </div>
  </form>`);
  const dSel = document.getElementById('qs-dept-sel'), sSel = document.getElementById('qs-sec-sel');
  function syncQsSecs() {
    const ch = dSel.value;
    const list = ch ? secs.filter(x => x.department === ch) : secs;
    sSel.innerHTML = list.map(s => `<option value="${s.id}">${esc((ch ? s.name : s.label) + (s.stage ? ' · ' + s.stage : ''))}</option>`).join('') || `<option value="">${ar ? 'لا توجد شعب' : 'No sections'}</option>`;
  }
  dSel.onchange = syncQsSecs;
  syncQsSecs();
  document.getElementById('qs-lec-form').onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    try {
      const lec = await api('/lectures/quick-start', { method: 'POST', body: fd });
      closeModal();
      toast(ar ? 'بدأت المحاضرة مباشرةً — الماسح جاهز!' : 'Lecture is LIVE!', 'success');
      openScannerFor(lec.id);
    } catch (err) { modalError(err.message); }
  };
}

/* ---------- Unified Departments -> Sections -> Students ---------- */
async function loadDepartments() {
  const el = document.getElementById('page-departments');
  const ar = state.lang === 'ar';
  const canSec = hasPerm('manage_sections'), canStu = hasPerm('manage_students');

  if (!state.selDeptId) {
    const depts = await api('/departments');
    window._deptsCache = depts;
    el.innerHTML = `
      <div class="page-header">
        <div>
          <div class="page-title">${ar ? 'الأقسام' : 'Departments'}</div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${canStu ? `<a class="btn btn-ghost" href="/api/students/excel-template" download>${ar ? 'قالب Excel' : 'Excel Template'}</a>
          <button type="button" class="btn" onclick="openImportStudentsModal()">${icon('download', 14)} ${ar ? 'استيراد طلبة (Excel)' : 'Import Excel'}</button>
          <button type="button" class="btn btn-primary" onclick="editStudent()">${ar ? 'إضافة طالب' : 'Add Student'}</button>` : ''}
          ${canSec ? `<button class="btn" onclick="addDepartmentModal()">${ar ? 'إضافة قسم' : 'Add Department'}</button>` : ''}
        </div>
      </div>
      ${depts.length ? `<div class="card-grid">
        ${depts.map(d => `<div class="glass glass-hover entity-card" style="cursor:pointer" onclick="navigate('departments',{selDeptId:${d.id},selDeptName:${jsAttr(d.name)},selSecId:null,selSecName:''})">
          <div class="entity-card-head">
            <div class="entity-card-title">${esc(d.name)}</div>
            <span class="badge b-scheduled">${d.sections} ${ar ? 'شعبة' : 'sec'}</span>
          </div>
          <div class="muted" style="font-size:12.5px">${ar ? `عدد الطلبة المسجلين: ${d.students}` : `Enrolled students: ${d.students}`}</div>
          <div class="entity-card-foot">
            <span style="font-size:12.5px;font-weight:700;color:var(--cyan)">${ar ? 'فتح الشعب ←' : 'Open Sections →'}</span>
            ${canSec ? `<button type="button" class="btn btn-danger btn-sm" onclick="event.stopPropagation();delDepartment(${d.id},${d.sections || 0})">${ar ? 'حذف' : 'Delete'}</button>` : ''}
          </div>
        </div>`).join('')}
      </div>` : `<div class="glass empty-state">${icon('sections', 38)}<div class="section-title">${ar ? 'لا توجد أقسام بعد' : 'No Departments Yet'}</div><div class="muted">${ar ? 'أضف أول قسم ثم أضف بداخله الشعب والطلاب.' : 'Create your first department to organize sections and students.'}</div>${canSec ? `<button class="btn btn-primary" onclick="addDepartmentModal()">${ar ? 'إضافة قسم' : 'Add Department'}</button>` : ''}</div>`}`;
    return;
  }

  if (!state.selSecId) {
    const [secs, subs, mats] = await Promise.all([
      api(`/sections?department_id=${state.selDeptId}`),
      api('/subjects').catch(() => []),
      api(`/materials?department_id=${state.selDeptId}`).catch(() => []),
    ]);
    window._deptSectionsCache = secs; window._subjectsCache = subs;
    const deptName = state.selDeptName || (secs[0]?.department) || '';
    const canUploadMat = hasAny('manage_sections','manage_subjects','manage_lectures','manage_assigned_lectures','record_attendance');
    el.innerHTML = `
      <div style="display:flex;align-items:center;gap:8px;font-size:13px;margin-bottom:-6px;flex-wrap:wrap">
        <button class="btn btn-ghost btn-sm" onclick="navigate('departments',{selDeptId:null,selDeptName:'',selSecId:null,selSecName:''})">${ar ? '→ كل الأقسام' : '← All Departments'}</button>
        <span class="muted">/</span>
        <b>${esc(deptName)}</b>
      </div>
      <div class="page-header">
        <div>
          <div class="page-title">${esc(deptName)} — ${ar ? 'الشعب' : 'Sections'}</div>
          <div class="page-sub">${ar ? 'الشعب' : 'Sections'}</div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${canStu ? `<button type="button" class="btn btn-emerald" onclick="openImportStudentsModal(${jsAttr(deptName)})">${icon('download', 14)} ${ar ? 'استيراد طلبة لكل الشعب (Excel)' : 'Import All Sections (Excel)'}</button>
          <button type="button" class="btn" onclick="editStudent(null,null,${jsAttr(deptName)})">${ar ? 'إضافة طالب' : 'Add Student'}</button>` : ''}
          ${canSec ? `<button class="btn btn-primary" onclick="editSection(null,${jsAttr(deptName)})">${ar ? 'إضافة شعبة' : 'Add Section'}</button>` : ''}
        </div>
      </div>
      ${secs.length ? `<div class="card-grid">
        ${secs.map(s => `<div class="glass glass-hover entity-card" style="cursor:pointer" onclick="navigate('departments',{selDeptId:${state.selDeptId},selDeptName:${jsAttr(deptName)},selSecId:${s.id},selSecName:${jsAttr(s.name)}})">
          <div class="entity-card-head">
            <div style="min-width:0">
              <div class="entity-card-title">${ar ? 'الشعبة:' : 'Section:'} ${esc(s.name)}</div>
              ${s.stage ? `<div style="font-size:12px;color:var(--cyan);font-weight:600;margin-top:2px">${esc(s.stage)}</div>` : ''}
            </div>
            <span class="badge b-present">${s.students} ${ar ? 'طالب' : 'students'}</span>
          </div>
          <div class="muted" style="font-size:12px">${ar ? 'المواد:' : 'Subjects:'} ${esc(s.subjects)}</div>
          <div class="entity-card-foot">
            <span style="font-size:12.5px;font-weight:700;color:var(--cyan)">${ar ? 'عرض الطلاب ←' : 'View Students →'}</span>
            <div style="display:flex;gap:6px" onclick="event.stopPropagation()">
              <button class="btn btn-ghost btn-sm" onclick="printSectionCards(${s.id})">${ar ? 'بطاقات (A4)' : 'Cards (A4)'}</button>
              ${canSec ? `<button class="btn btn-ghost btn-sm" onclick="editSection(${s.id})">${ar ? 'تعديل' : 'Edit'}</button>
              <button class="btn btn-danger btn-sm" onclick="delSection(${s.id})">${ar ? 'حذف' : 'Delete'}</button>` : ''}
            </div>
          </div>
        </div>`).join('')}
      </div>` : `<div class="glass empty-state">${icon('sections', 38)}<div class="section-title">${ar ? 'لا توجد شعب في هذا القسم بعد' : 'No Sections in This Department'}</div><div class="muted">${ar ? 'أضف أول شعبة داخل هذا القسم لإضافة الطلاب إليها.' : 'Add a section to enroll students.'}</div>${canSec ? `<button class="btn btn-primary" onclick="editSection(null,${jsAttr(deptName)})">${ar ? 'إضافة شعبة' : 'Add Section'}</button>` : ''}</div>`}
      <div class="glass" style="padding:18px;margin-top:16px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:12px">
          <div>
            <div class="section-title">${ar ? 'الملفات والملازم الدراسية للقسم' : 'Department Files & Handouts'}</div>
            <div class="muted" style="font-size:12px">${ar ? 'ملفات PDF والمحاضرات المرفوعة لطلبة هذا القسم' : 'PDF lectures and study materials for students in this department'}</div>
          </div>
          ${canUploadMat ? `<button class="btn btn-primary btn-sm" onclick="openUploadMaterialModal(${state.selDeptId})">${ar ? '+ رفع ملف' : '+ Upload File'}</button>` : ''}
        </div>
        ${renderMaterialsCards(mats)}
      </div>`;
    return;
  }

  const [rows, allSecs] = await Promise.all([api(`/students?section_id=${state.selSecId}`), api('/sections').catch(() => [])]);
  window._studentsCache = rows; window._sectionsCache = allSecs;
  const curSec = allSecs.find(x => x.id === state.selSecId);
  const deptName = state.selDeptName || curSec?.department || '';
  const secName = state.selSecName || curSec?.name || '';
  el.innerHTML = `
    <div style="display:flex;align-items:center;gap:8px;font-size:13px;margin-bottom:-6px;flex-wrap:wrap">
      <button class="btn btn-ghost btn-sm" onclick="navigate('departments',{selDeptId:null,selDeptName:'',selSecId:null,selSecName:''})">${ar ? '→ كل الأقسام' : '← Departments'}</button>
      <span class="muted">/</span>
      <button class="btn btn-ghost btn-sm" onclick="navigate('departments',{selDeptId:${state.selDeptId},selDeptName:${jsAttr(deptName)},selSecId:null,selSecName:''})">${esc(deptName)}</button>
      <span class="muted">/</span>
      <b>${ar ? 'الشعبة' : 'Section'} ${esc(secName)}</b>
    </div>
    <div class="page-header">
      <div>
        <div class="page-title">${esc(deptName)} · ${ar ? 'الشعبة' : 'Section'} ${esc(secName)}${curSec?.stage ? ` · ${esc(curSec.stage)}` : ''}</div>
        <div class="page-sub">${ar ? `الطلبة المسجلون في هذه الشعبة (${rows.length})` : `Students enrolled in this section (${rows.length})`}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn btn-emerald" onclick="printSectionCards(${state.selSecId})">${ar ? 'حفظ / مشاركة PDF لبطاقات الشعبة (CR80)' : 'Export / Share Section Cards PDF (CR80)'}</button>
        ${canStu || canSec ? `<button class="btn" onclick="batchTransferModal(${state.selSecId},${jsAttr(deptName)},${jsAttr(secName)})">${ar ? 'نقل / ترحيل الطلبة' : 'Transfer / Promote'}</button>` : ''}
        ${canStu ? `<label class="btn" style="cursor:pointer">${ar ? 'استيراد Excel (.xlsx)' : 'Import Excel (.xlsx)'}<input type="file" accept=".xlsx" style="display:none" onchange="importStudentsExcel(this, ${jsAttr(deptName)}, ${state.selSecId})"/></label>
        <button class="btn btn-primary" onclick="editStudent(null,${state.selSecId},${jsAttr(deptName)})">${ar ? 'إضافة طالب للشعبة' : 'Add Student'}</button>` : ''}
      </div>
    </div>
    <div class="glass toolbar">
      <input id="st-q" placeholder="${ar ? 'ابحث باسم الطالب أو الرقم الجامعي...' : 'Search by name or Student ID...'}" oninput="clearTimeout(window._stSearchT);window._stSearchT=setTimeout(filterSectionStudents,220)"/>
      <select id="st-st" onchange="filterSectionStudents()"><option value="">All Statuses</option><option value="active">Active</option><option value="suspended">Suspended</option><option value="graduated">Graduated</option></select>
    </div>
    <div id="st-host"></div>`;
  renderStudentsTable(rows);
}

async function filterSectionStudents() {
  const q = encodeURIComponent(document.getElementById('st-q')?.value || '');
  const st = document.getElementById('st-st')?.value || '';
  const rows = await api(`/students?search=${q}&section_id=${state.selSecId || ''}&status=${st}`);
  window._studentsCache = rows;
  renderStudentsTable(rows);
}

function addDepartmentModal() {
  const ar = state.lang === 'ar';
  openModal(ar ? 'إضافة قسم جديد' : 'Add Department', `<form id="dept-form">
    <div class="field"><label class="field-lbl">${ar ? 'اسم القسم *' : 'Department Name *'}</label><input name="name" required placeholder="${ar ? 'مثال: علوم الحاسوب' : 'e.g. Computer Science'}"/></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button><button class="btn btn-primary" type="submit">${ar ? 'حفظ القسم' : 'Save Department'}</button></div>
  </form>`);
  document.getElementById('dept-form').onsubmit = async e => {
    e.preventDefault();
    try { await api('/departments', { method: 'POST', body: { name: e.target.name.value } }); closeModal(); toast(ar ? 'تمت إضافة القسم.' : 'Department created.', 'success'); refreshNavDeptTree(); loadDepartments(); }
    catch (err) { modalError(err.message); }
  };
}
async function delDepartment(id, secCount = 0) {
  const ar = state.lang === 'ar';
  const msg = secCount > 0
    ? (ar ? `يحتوي هذا القسم على ${secCount} شعبة. هل تريد حذف القسم وجميع شعبه وطلبته نهائياً؟` : `This department has ${secCount} section(s). Delete the department and all its sections and students?`)
    : (ar ? 'هل أنت متأكد من حذف هذا القسم؟' : 'Delete this department?');
  if (!(await vaiConfirm(msg))) return;
  try {
    await api(`/departments/${id}${secCount > 0 ? '?force=1' : ''}`, { method: 'DELETE' });
    toast(ar ? 'تم حذف القسم بنجاح.' : 'Department deleted.', 'warning');
    refreshNavDeptTree();
    loadDepartments();
  } catch (e) { toast(e.message, 'error'); }
}

/* ---------- Department Materials & PDF Handouts ---------- */
function fmtFileSize(bytes) {
  if (!bytes) return '0 KB';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
}

function renderMaterialsCards(mats) {
  const ar = state.lang === 'ar';
  const canDelAny = hasAny('manage_sections', 'manage_lectures');
  const uid = state.user?.user_id;
  if (!mats || !mats.length) {
    return `<div class="muted" style="padding:18px;text-align:center">${ar ? 'لا توجد ملفات أو ملازم مرفوعة لهذا القسم بعد.' : 'No PDF files or handouts uploaded yet.'}</div>`;
  }
  return `<div class="card-grid">
    ${mats.map(m => {
      const canDel = canDelAny || (uid && m.uploaded_by === uid);
      return `<div class="glass glass-hover entity-card">
        <div class="entity-card-head">
          <div class="entity-card-title">${esc(m.title)}</div>
          <span class="badge b-active">${esc(m.department)}</span>
        </div>
        ${m.description ? `<div class="muted" style="font-size:12.5px;line-height:1.5">${esc(m.description)}</div>` : ''}
        <div class="muted" style="font-size:11.5px;display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <span class="ico-inline">${icon('file', 13)} ${esc(m.filename)}</span>
          <span>• ${fmtFileSize(m.file_size)}</span>
          <span class="ico-inline">${icon('download', 13)} ${m.downloads_count || 0}</span>
        </div>
        <div class="muted" style="font-size:11px">${ar ? 'بواسطة:' : 'By:'} ${esc(m.uploader_name)} • ${esc(String(m.created_at || '').slice(0, 10))}</div>
        <div class="entity-card-foot">
          <a class="btn btn-primary btn-sm" href="/api/materials/${m.id}/download" download="${esc(m.filename)}">${ar ? 'تحميل PDF' : 'Download'}</a>
          ${canDel ? `<button class="btn btn-danger btn-sm" onclick="delMaterial(${m.id})">${ar ? 'حذف' : 'Delete'}</button>` : ''}
        </div>
      </div>`;
    }).join('')}
  </div>`;
}

/* ---------- Weekly Schedules (Image Upload + Interactive Builder) ---------- */
const _SCHED_DAYS = [
  ['sun', 'الأحد', 'Sunday'],
  ['mon', 'الإثنين', 'Monday'],
  ['tue', 'الثلاثاء', 'Tuesday'],
  ['wed', 'الأربعاء', 'Wednesday'],
  ['thu', 'الخميس', 'Thursday'],
  ['fri', 'الجمعة', 'Friday'],
  ['sat', 'السبت', 'Saturday'],
];
function _fmt12h(hhmm) {
  if (!hhmm || !hhmm.includes(':')) return hhmm || '—';
  const [hStr, mStr] = hhmm.split(':');
  const h = Number(hStr), m = Number(mStr);
  if (Number.isNaN(h) || Number.isNaN(m)) return hhmm;
  const ar = state.lang === 'ar';
  const per = h >= 12 ? (ar ? 'م' : 'PM') : (ar ? 'ص' : 'AM');
  const h12 = (h % 12) || 12;
  return `${String(h12).padStart(2, '0')}:${String(m).padStart(2, '0')} ${per}`;
}
function _fmtDateTime12h(str) {
  const raw = String(str || '').trim();
  if (!raw) return '—';
  const m = raw.match(/^(\d{4}-\d{2}-\d{2})[ T](\d{1,2}):(\d{2})/);
  if (!m) return raw;
  const [, datePart, hh, mm] = m;
  return `${datePart} · ${_fmt12h(`${String(hh).padStart(2, '0')}:${mm}`)}`;
}
async function loadSchedules() {
  const el = document.getElementById('page-schedules');
  const ar = state.lang === 'ar';
  const isStu = state.user?.role === 'Student';
  const canEdit = !isStu && hasAny('manage_sections', 'manage_lectures', 'manage_subjects');
  let depts = [], secs = [];
  if (!isStu) {
    [depts, secs] = await Promise.all([api('/departments').catch(() => []), api('/sections').catch(() => [])]);
  }
  const curDid = window._schedDeptId || (depts[0]?.id || null);
  const curSid = window._schedSecId || 0;
  window._schedDeptId = curDid;
  window._schedSecId = curSid;
  const qs = isStu ? '' : `?department_id=${curDid || ''}&section_id=${curSid || 0}`;
  const data = await api(`/schedules${qs}`).catch(() => ({ days: {}, has_image: false, can_edit: canEdit }));
  window._schedData = data;
  if (!window._schedDays) window._schedDays = {};
  const days = data.days || {};
  window._schedDays = JSON.parse(JSON.stringify(days));

  const filtSecs = curDid ? secs.filter(x => String(x.department_id) === String(curDid)) : [];
  const imgUrl = data.has_image
    ? `/api/schedules/image?department_id=${data.department_id}&section_id=${data.image_section_id ?? data.section_id}&t=${Date.now()}`
    : '';

  el.innerHTML = `
    <div class="page-header${isStu ? ' stu-sec-anim' : ''}">
      <div>
        <div class="page-title">${ar ? 'الجدول الأسبوعي' : 'Weekly Schedule'}</div>
        ${isStu ? `<div class="page-sub">${esc(data.department_name || '')}${data.section_name ? ' · ' + esc(data.section_name) : ''}</div>` : ''}
      </div>
      ${canEdit && data.department_id ? `<div style="display:flex;gap:8px;flex-wrap:wrap">
        <button type="button" class="btn btn-primary" onclick="saveWeeklySchedule()">${ar ? 'حفظ الجدول' : 'Save Schedule'}</button>
      </div>` : (isStu ? `<div class="stu-hero-badge">${icon('calendar', 14)}<span>${ar ? 'جدول شعبتك' : 'Your Schedule'}</span></div>` : '')}
    </div>
    ${!isStu ? `<div class="glass toolbar" style="gap:8px;flex-wrap:wrap;margin-bottom:14px">
      <select style="min-width:200px" onchange="window._schedDeptId=Number(this.value)||null;window._schedSecId=0;loadSchedules()">
        ${depts.length ? depts.map(d => `<option value="${d.id}" ${String(d.id)===String(curDid)?'selected':''}>${esc(d.name)}</option>`).join('') : `<option value="">${ar ? 'لا توجد أقسام بعد' : 'No departments'}</option>`}
      </select>
      <select style="min-width:170px" onchange="window._schedSecId=Number(this.value)||0;loadSchedules()">
        <option value="0" ${!curSid?'selected':''}>${ar ? 'جدول القسم العام (لكل الشعب)' : 'Whole Department'}</option>
        ${filtSecs.map(s => `<option value="${s.id}" ${String(s.id)===String(curSid)?'selected':''}>${esc(s.name)}${s.stage ? ' · ' + esc(s.stage) : ''}</option>`).join('')}
      </select>
    </div>` : ''}
    ${(canEdit || data.has_image) ? `<div class="glass ${isStu ? 'stu-sec-anim' : ''}" style="padding:18px;margin-bottom:4px;animation-delay:70ms">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:${data.has_image?'12px':'0'}">
        <div>
          <div class="section-title">${ar ? 'صورة الجدول الأسبوعي' : 'Schedule Image'}</div>
          ${data.image_updated_at ? `<div class="muted" style="font-size:11.5px">${ar ? 'آخر تحديث:' : 'Updated:'} ${esc(data.image_updated_at)}</div>` : ''}
        </div>
        ${canEdit && data.department_id ? `<div style="display:flex;gap:8px;flex-wrap:wrap">
          <label class="btn btn-sm btn-primary" style="cursor:pointer">${icon('camera', 14)} <span>${data.has_image ? (ar ? 'تغيير الصورة' : 'Replace Image') : (ar ? 'رفع صورة الجدول' : 'Upload Image')}</span>
            <input type="file" accept="image/png,image/jpeg,image/webp" style="display:none" onchange="uploadScheduleImage(this)"/>
          </label>
          ${data.has_image ? `<button type="button" class="btn btn-sm btn-danger" onclick="deleteScheduleImage()">${ar ? 'حذف الصورة' : 'Remove'}</button>` : ''}
        </div>` : ''}
      </div>
      ${data.has_image ? `<div style="text-align:center"><img src="${imgUrl}" alt="${ar ? 'الجدول الأسبوعي' : 'Weekly Schedule'}" style="max-width:100%;max-height:600px;border-radius:14px;border:1px solid var(--border-strong);cursor:zoom-in;box-shadow:0 12px 32px rgba(0,0,0,0.28)" onclick="window.open('${imgUrl}','_blank')"/></div>` : (canEdit ? `<div class="muted" style="font-size:12.5px;margin-top:8px">${ar ? 'يمكنك رفع صورة الجدول (PNG / JPG / WebP) ليظهر مباشرةً للطلبة.' : 'Upload a PNG/JPG/WebP photo of the schedule.'}</div>` : '')}
    </div>` : ''}
    <div id="sched-days-host" style="display:flex;flex-direction:column;gap:12px"></div>`;
  renderScheduleDays(canEdit && !!data.department_id);
}
function renderScheduleDays(canEdit) {
  const host = document.getElementById('sched-days-host');
  if (!host) return;
  const ar = state.lang === 'ar';
  const isStu = state.user?.role === 'Student';
  const todayKey = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'][new Date().getDay()];
  const days = window._schedDays || {};
  host.innerHTML = _SCHED_DAYS.map(([dk, arName, enName], dIdx) => {
    const info = days[dk] || { off: false, slots: [] };
    const isOff = !!info.off;
    const isToday = dk === todayKey;
    const slots = Array.isArray(info.slots) ? info.slots : [];
    const slotRows = slots.map((sl, i) => `
      <div class="feed-row" style="gap:10px;flex-wrap:wrap;align-items:center;justify-content:space-between">
        <div style="min-width:180px;flex:1">
          <b>${esc(sl.subject)}</b>
          <div class="muted" style="font-size:12px;margin-top:3px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
            ${!isStu ? `<span>${_fmt12h(sl.start)} — ${_fmt12h(sl.end)}</span>` : ''}
            ${sl.room ? `<span>${icon('pin', 12)} ${esc(sl.room)}</span>` : ''}
            ${sl.instructor ? `<span>· ${esc(sl.instructor)}</span>` : ''}
          </div>
        </div>
        ${isStu ? `<span class="stu-time-pill">${_fmt12h(sl.start)} — ${_fmt12h(sl.end)}</span>` : ''}
        ${canEdit ? `<button type="button" class="btn btn-sm btn-danger" onclick="removeScheduleSlot('${dk}',${i})">${ar ? 'حذف' : 'Remove'}</button>` : ''}
      </div>`).join('');
    return `<div class="glass ${isStu ? `stu-day-card${isOff ? ' is-off' : ''}${isToday ? ' is-today' : ''}` : ''}" style="${isStu ? `animation-delay:${dIdx * 50 + 80}ms;` : ''}padding:16px 18px;${isOff ? 'opacity:0.82' : ''}">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:${(!isOff && slots.length) ? '10px' : '0'}">
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
          <div class="section-title">${ar ? arName : enName}</div>
          ${isStu && isToday ? `<span class="badge b-present">${ar ? 'اليوم' : 'Today'}</span>` : ''}
          ${isOff ? `<span class="badge b-warning">${ar ? 'يوم أوف / لا يوجد دوام' : 'Day Off'}</span>` : `<span class="muted" style="font-size:12px">${slots.length} ${ar ? 'محاضرة' : 'lecture(s)'}</span>`}
        </div>
        ${canEdit ? `<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <label style="display:inline-flex;align-items:center;gap:6px;font-size:12.5px;cursor:pointer;margin:0;white-space:nowrap">
            <input type="checkbox" ${isOff ? 'checked' : ''} onchange="toggleScheduleDayOff('${dk}', this.checked)"/>
            <span>${ar ? 'يوم أوف (عطلة)' : 'Day Off'}</span>
          </label>
          ${!isOff ? `<button type="button" class="btn btn-sm btn-emerald" onclick="openAddScheduleSlot('${dk}','${ar ? arName : enName}')">${ar ? '+ إضافة محاضرة' : '+ Add Slot'}</button>` : ''}
        </div>` : ''}
      </div>
      ${isOff ? `<div class="muted" style="font-size:12.5px;margin-top:6px">${ar ? 'لا توجد محاضرات في هذا اليوم.' : 'No classes scheduled.'}</div>` : (slotRows ? `<div style="display:flex;flex-direction:column;gap:8px">${slotRows}</div>` : `<div class="muted" style="font-size:12.5px;margin-top:6px">${ar ? 'لم تتم إضافة محاضرات لهذا اليوم بعد.' : 'No slots added yet.'}</div>`)}
    </div>`;
  }).join('');
}
function toggleScheduleDayOff(dk, off) {
  if (!window._schedDays[dk]) window._schedDays[dk] = { off: false, slots: [] };
  window._schedDays[dk].off = !!off;
  renderScheduleDays(true);
}
function removeScheduleSlot(dk, idx) {
  window._schedDays[dk]?.slots?.splice(idx, 1);
  renderScheduleDays(true);
}
function openAddScheduleSlot(dk, dayLabel) {
  const ar = state.lang === 'ar';
  openModal(ar ? `إضافة محاضرة — ${dayLabel}` : `Add Lecture — ${dayLabel}`, `<form id="sched-slot-form">
    <div class="field"><label class="field-lbl">${ar ? 'اسم المحاضرة / المادة *' : 'Subject / Lecture *'}</label><input name="subject" required placeholder="${ar ? 'مثال: هندسة البرمجيات' : 'e.g. Software Engineering'}"/></div>
    <div class="split-2">
      <div class="field"><label class="field-lbl">${ar ? 'من الساعة *' : 'Start Time *'}</label><input name="start" type="time" required value="08:30"/></div>
      <div class="field"><label class="field-lbl">${ar ? 'إلى الساعة *' : 'End Time *'}</label><input name="end" type="time" required value="10:00"/></div>
    </div>
    <div class="split-2">
      <div class="field"><label class="field-lbl">${ar ? 'القاعة / المختبر' : 'Room / Lab'}</label><input name="room" placeholder="${ar ? 'مثال: قاعة 3' : 'e.g. Hall 3'}"/></div>
      <div class="field"><label class="field-lbl">${ar ? 'اسم التدريسي' : 'Instructor'}</label><input name="instructor" placeholder="${ar ? 'اختياري' : 'Optional'}"/></div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:12px">
      <button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button>
      <button type="submit" class="btn btn-primary">${ar ? 'إضافة للجدول' : 'Add Slot'}</button>
    </div>
  </form>`);
  document.getElementById('sched-slot-form').onsubmit = e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    if (!window._schedDays[dk]) window._schedDays[dk] = { off: false, slots: [] };
    window._schedDays[dk].off = false;
    window._schedDays[dk].slots.push({
      subject: (fd.subject || '').trim(),
      start: fd.start || '',
      end: fd.end || '',
      room: (fd.room || '').trim(),
      instructor: (fd.instructor || '').trim(),
    });
    window._schedDays[dk].slots.sort((a, b) => (a.start || '').localeCompare(b.start || ''));
    closeModal();
    renderScheduleDays(true);
  };
}
async function saveWeeklySchedule() {
  const ar = state.lang === 'ar';
  try {
    await api('/schedules', {
      method: 'PUT',
      body: {
        department_id: window._schedDeptId,
        section_id: window._schedSecId || 0,
        days: window._schedDays,
      },
    });
    toast(ar ? 'تم حفظ الجدول الأسبوعي بنجاح!' : 'Weekly schedule saved!', 'success');
  } catch (err) { toast(err.message, 'error'); }
}
async function uploadScheduleImage(input) {
  const file = input.files?.[0]; input.value = '';
  if (!file) return;
  const ar = state.lang === 'ar';
  if (file.size > 3_000_000) {
    toast(ar ? 'حجم الصورة كبير جداً. الحد الأقصى 3 MB.' : 'Image too large (max 3 MB).', 'error');
    return;
  }
  const reader = new FileReader();
  reader.onload = async () => {
    try {
      const b64 = String(reader.result || '').split(',')[1] || '';
      await api('/schedules/image', {
        method: 'POST',
        body: {
          department_id: window._schedDeptId,
          section_id: window._schedSecId || 0,
          image_b64: b64,
          mime_type: file.type || 'image/png',
        },
      });
      toast(ar ? 'تم رفع صورة الجدول بنجاح!' : 'Schedule image uploaded!', 'success');
      loadSchedules();
    } catch (err) { toast(err.message, 'error'); }
  };
  reader.readAsDataURL(file);
}
async function deleteScheduleImage() {
  const ar = state.lang === 'ar';
  if (!(await vaiConfirm(ar ? 'حذف صورة الجدول الأسبوعي؟' : 'Delete the schedule image?'))) return;
  try {
    await api(`/schedules/image?department_id=${window._schedDeptId}&section_id=${window._schedSecId || 0}`, { method: 'DELETE' });
    toast(ar ? 'تم حذف الصورة.' : 'Image removed.', 'info');
    loadSchedules();
  } catch (err) { toast(err.message, 'error'); }
}

async function loadMaterials() {
  const el = document.getElementById('page-materials');
  const ar = state.lang === 'ar';
  const isStu = state.user?.role === 'Student';
  const canUpload = !isStu && hasAny('manage_sections','manage_subjects','manage_lectures','manage_assigned_lectures','record_attendance');
  const selDept = window._matDeptId || '';
  const search = window._matSearch || '';
  const depts = isStu ? [] : await api('/departments').catch(() => []);
  window._deptsCache = depts.length ? depts : (window._deptsCache || []);
  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">${ar ? 'الملفات والملازم الدراسية' : 'Files & Handouts'}</div>
      </div>
      ${canUpload ? `<button class="btn btn-primary" onclick="openUploadMaterialModal(window._matDeptId || null)">${ar ? '+ رفع ملف PDF' : '+ Upload PDF'}</button>` : ''}
    </div>
    <div class="glass toolbar">
      <input id="mat-q-in" class="search-inp" style="flex:1;min-width:200px" value="${esc(search)}" placeholder="${ar ? 'ابحث بعنوان الملف أو اسمه...' : 'Search by title or filename...'}" oninput="window._matSearch=this.value;clearTimeout(window._matT);window._matT=setTimeout(refreshMaterialsList,240)"/>
      ${!isStu ? `<select style="min-width:200px" onchange="window._matDeptId=this.value;refreshMaterialsList()">
        <option value="">${ar ? 'كل الأقسام' : 'All Departments'}</option>
        ${depts.map(d => `<option value="${d.id}" ${String(selDept)===String(d.id)?'selected':''}>${esc(d.name)}</option>`).join('')}
      </select>` : ''}
    </div>
    <div class="glass" id="mat-cards-host" style="padding:18px"></div>`;
  await refreshMaterialsList();
}
async function refreshMaterialsList() {
  const host = document.getElementById('mat-cards-host');
  if (!host) return;
  const seq = (window._matSeq = (window._matSeq || 0) + 1);
  const selDept = window._matDeptId || '';
  const search = window._matSearch || '';
  try {
    const mats = await api(`/materials?${selDept ? `department_id=${selDept}&` : ''}${search ? `search=${encodeURIComponent(search)}` : ''}`);
    if (seq !== window._matSeq) return;
    host.innerHTML = renderMaterialsCards(mats);
  } catch (err) {
    if (seq === window._matSeq) host.innerHTML = `<div class="muted" style="padding:16px;text-align:center">${esc(err.message)}</div>`;
  }
}

async function openUploadMaterialModal(defaultDeptId = null) {
  const ar = state.lang === 'ar';
  const depts = window._deptsCache?.length ? window._deptsCache : await api('/departments').catch(() => []);
  if (!depts.length) { toast(ar ? 'أضف قسماً أولاً قبل رفع الملفات.' : 'Create a department first.', 'warning'); return; }
  openModal(ar ? 'رفع ملف PDF / ملزمة للقسم' : 'Upload Department Material', `<form id="mat-form">
    <div class="field"><label class="field-lbl">${ar ? 'القسم *' : 'Department *'}</label>
      <select name="department_id" required>${depts.map(d => `<option value="${d.id}" ${String(defaultDeptId)===String(d.id)?'selected':''}>${esc(d.name)}</option>`).join('')}</select>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'عنوان الملف / المحاضرة *' : 'Title *'}</label>
      <input name="title" required placeholder="${ar ? 'مثال: محاضرة 1 - مقدمة في الذكاء الاصطناعي' : 'e.g. Lecture 1 - Intro to AI'}"/>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'وصف الملف (اختياري)' : 'Description (optional)'}</label>
      <textarea name="description" rows="2" placeholder="${ar ? 'اكتب وصفاً أو ملاحظات للطلبة حول الملف...' : 'Write a description or notes for students...'}"></textarea>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'اختر ملف PDF (حتى 4 MB على السحابة) *' : 'Select PDF File *'}</label>
      <input name="file" type="file" accept=".pdf,.pptx,.docx,.zip" required/>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px">
      <button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button>
      <button class="btn btn-primary" type="submit" id="mat-sub-btn">${ar ? 'رفع الملف' : 'Upload'}</button>
    </div>
  </form>`);
  document.getElementById('mat-form').onsubmit = async e => {
    e.preventDefault();
    const f = e.target;
    const file = f.file.files?.[0];
    if (!file) { modalError(ar ? 'اختر ملفاً للرفع.' : 'Choose a file.'); return; }
    const btn = document.getElementById('mat-sub-btn');
    if (btn) { btn.disabled = true; btn.textContent = ar ? 'جارٍ الرفع...' : 'Uploading...'; }
    try {
      const b64 = await new Promise((resolve, reject) => {
        const rd = new FileReader();
        rd.onload = () => resolve(String(rd.result || ''));
        rd.onerror = () => reject(new Error('Failed to read file'));
        rd.readAsDataURL(file);
      });
      await api('/materials', {
        method: 'POST',
        body: {
          department_id: Number(f.department_id.value),
          title: f.title.value.trim(),
          description: f.description.value.trim(),
          filename: file.name,
          mime_type: file.type || 'application/pdf',
          file_b64: b64,
        },
      });
      closeModal();
      toast(ar ? 'تم رفع الملف بنجاح!' : 'Material uploaded.', 'success');
      if (state.page === 'departments') loadDepartments();
      else loadMaterials();
    } catch (err) {
      modalError(err.message);
      if (btn) { btn.disabled = false; btn.textContent = ar ? 'رفع الملف' : 'Upload'; }
    }
  };
}

async function delMaterial(id) {
  if (!(await vaiConfirm(state.lang === 'ar' ? 'هل تريد حذف هذا الملف؟' : 'Delete this file?'))) return;
  try {
    await api(`/materials/${id}`, { method: 'DELETE' });
    toast(state.lang === 'ar' ? 'تم حذف الملف.' : 'File deleted.', 'warning');
    if (state.page === 'departments') loadDepartments();
    else loadMaterials();
  } catch (e) { toast(e.message, 'error'); }
}

/* ---------- Exams Section (الامتحانات) ---------- */
function _examWeekdayLabel(isoDate, ar) {
  const m = String(isoDate || '').match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (!m) return '';
  const d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  if (Number.isNaN(d.getTime())) return '';
  const arDays = ['الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
  const enDays = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  return ar ? arDays[d.getDay()] : enDays[d.getDay()];
}

function _examTypeBadge(ex, ar) {
  const lbl = ar ? (ex.exam_type_label_ar || 'كوز') : (ex.exam_type_label_en || 'Quiz');
  const cls = ex.exam_type === 'midterm' ? 't-midterm' : (ex.exam_type === 'custom' ? 't-custom' : 't-quiz');
  return `<span class="exam-type-pill ${cls}">${esc(lbl)}</span>`;
}

function _examStatusBadge(ex, ar) {
  const eff = ex.effective_status || (ex.is_past ? 'ended' : 'scheduled');
  if (eff === 'in_progress') {
    return `<span class="badge b-present"><span class="exam-live-dot" aria-hidden="true"></span>${ar ? 'جاري الآن' : 'In Progress'}</span>`;
  }
  if (eff === 'cancelled') {
    return `<span class="badge b-absent">${ar ? 'امتحان ملغي' : 'Cancelled'}</span>`;
  }
  if (eff === 'postponed') {
    return `<span class="badge b-warning">${ar ? 'امتحان مؤجل' : 'Postponed'}</span>`;
  }
  if (eff === 'ended') {
    return `<span class="badge b-closed">${ar ? 'امتحان منتهي' : 'Ended'}</span>`;
  }
  if (ex.is_today) return `<span class="badge b-warning">${ar ? 'اليوم' : 'Today'}</span>`;
  if (ex.days_until === 1) return `<span class="badge b-warning">${ar ? 'غداً' : 'Tomorrow'}</span>`;
  if (ex.days_until === 2) return `<span class="badge b-scheduled">${ar ? 'بعد يومين' : 'In 2 days'}</span>`;
  return `<span class="badge b-scheduled">${ar ? `بعد ${ex.days_until} أيام` : `In ${ex.days_until} days`}</span>`;
}

function _ensureExamsAutoTick() {
  if (window._examsAutoTimer) return;
  window._examsAutoTimer = setInterval(() => {
    if (state.page !== 'exams' || !state.user) return;
    if (document.getElementById('modal-backdrop')?.classList.contains('open')) return;
    refreshExamsList(true);
  }, 30000);
}

function renderExamCard(ex, ar) {
  const eff = ex.effective_status || (ex.is_past ? 'ended' : 'scheduled');
  const hasRange = !!(ex.scope_from || ex.scope_to);
  const endDisplay = ex.end_time || ex.effective_end_time || '';
  const timeText = `${_fmt12h(ex.start_time)}${endDisplay ? ` — ${_fmt12h(endDisplay)}` : ''}`;
  const targetLabel = ex.section
    ? `${ar ? 'الشعبة:' : 'Section:'} ${ex.section}`
    : (ex.department ? `${ar ? 'قسم:' : 'Dept:'} ${ex.department} (${ar ? 'كل الشعب' : 'All'})` : (ar ? 'كل الشعب المرتبطة بالمادة' : 'All linked sections'));
  const cls = `glass glass-hover exam-card${eff === 'in_progress' ? ' is-live' : ''}${eff === 'ended' ? ' is-past' : ''}${eff === 'cancelled' ? ' is-cancelled' : ''}${eff === 'postponed' ? ' is-postponed' : ''}`;
  const statusNoteHTML = (eff === 'cancelled' || eff === 'postponed')
    ? `<div class="exam-status-note ${eff === 'cancelled' ? 'is-cancelled' : 'is-postponed'}">
        <span><b>${eff === 'cancelled' ? (ar ? 'امتحان ملغي' : 'Cancelled') : (ar ? 'امتحان مؤجل' : 'Postponed')}</b>${ex.status_note ? ` — ${esc(ex.status_note)}` : ''}</span>
      </div>`
    : '';
  const isManualOverride = ex.status === 'cancelled' || ex.status === 'postponed';

  return `<article class="${cls}" data-exam-id="${ex.id}">
    <div class="exam-card-head">
      <div class="exam-title-wrap">
        <div class="exam-title">${esc(ex.title)}</div>
        <div class="exam-subject-line">
          ${_examTypeBadge(ex, ar)}
          <span class="badge b-active">${esc(ex.subject)}</span>
          ${ex.subject_code ? `<span class="mono" style="font-size:11.5px">${esc(ex.subject_code)}</span>` : ''}
        </div>
      </div>
      ${_examStatusBadge(ex, ar)}
    </div>

    ${statusNoteHTML}

    <div class="exam-schedule-strip">
      <div class="exam-date-block">
        ${icon('calendar', 15)}
        <span class="exam-day-pill">${esc(ar ? ex.day_name_ar : ex.day_name_en)}</span>
        <span class="mono">${esc(ex.exam_date)}</span>
      </div>
      <span class="stu-time-pill">${icon('clock', 12)} <span>${timeText}</span></span>
    </div>

    <div class="exam-meta-row">
      <span class="exam-meta-item">${icon('user', 13)} <span>${esc(ex.instructor_name || '—')}</span></span>
      <span class="exam-meta-item">${icon('sections', 13)} <span>${esc(targetLabel)}</span></span>
      ${ex.room ? `<span class="exam-meta-item">${icon('pin', 13)} <span>${esc(ex.room)}</span></span>` : ''}
    </div>

    ${(hasRange || ex.caption) ? `<div class="exam-scope-box">
      ${hasRange ? `<div class="exam-range-row">
        ${ex.scope_from ? `<span class="exam-range-tag">${ar ? 'من:' : 'From:'} ${esc(ex.scope_from)}</span>` : ''}
        ${ex.scope_from && ex.scope_to ? `<span class="muted" aria-hidden="true">${ar ? '←' : '→'}</span>` : ''}
        ${ex.scope_to ? `<span class="exam-range-tag">${ar ? 'إلى:' : 'To:'} ${esc(ex.scope_to)}</span>` : ''}
      </div>` : ''}
      ${ex.caption ? `<div class="exam-caption">${esc(ex.caption)}</div>` : ''}
    </div>` : ''}

    ${ex.has_attachment ? `<div class="exam-file-box">
      <div class="exam-file-info">
        ${icon('file', 15)}
        <div style="min-width:0">
          <div class="exam-file-name" title="${esc(ex.attachment_filename)}">${esc(ex.attachment_filename)}</div>
          <div class="muted" style="font-size:11px">${fmtFileSize(ex.attachment_size)} · ${ar ? 'تحميلات' : 'Downloads'}: ${ex.downloads_count || 0}</div>
        </div>
      </div>
      <a class="btn btn-primary btn-sm" href="/api/exams/${ex.id}/attachment" download="${esc(ex.attachment_filename)}">${icon('download', 14)} <span>${ar ? 'تحميل المادة' : 'Download'}</span></a>
    </div>` : ''}

    <div class="exam-card-foot">
      <div class="muted" style="font-size:11px">${ex.created_by_name ? `${ar ? 'أضيف بواسطة:' : 'Added by:'} ${esc(ex.created_by_name)}` : ''}</div>
      <div class="exam-actions">
        ${ex.can_edit && !isManualOverride && eff !== 'ended' ? `<button type="button" class="btn btn-sm" onclick="openExamStatusModal(${ex.id}, 'postponed')">${ar ? 'تأجيل' : 'Postpone'}</button>
        <button type="button" class="btn btn-sm btn-ghost" style="color:var(--danger)" onclick="openExamStatusModal(${ex.id}, 'cancelled')">${ar ? 'إلغاء الامتحان' : 'Cancel Exam'}</button>` : ''}
        ${ex.can_edit && isManualOverride ? `<button type="button" class="btn btn-sm" onclick="restoreExamStatus(${ex.id})">${ar ? 'إعادة للتلقائي' : 'Restore Auto'}</button>` : ''}
        ${ex.can_manage_file ? `<label class="btn btn-sm" style="cursor:pointer;margin:0">
          ${icon('file', 13)} <span>${ex.has_attachment ? (ar ? 'تبديل الملف' : 'Replace File') : (ar ? 'رفع ملف المادة' : 'Attach File')}</span>
          <input type="file" accept=".pdf,.pptx,.ppt,.docx,.doc,.zip" style="display:none" onchange="quickUploadExamFile(${ex.id}, this)"/>
        </label>` : ''}
        ${ex.can_manage_file && ex.has_attachment ? `<button type="button" class="btn btn-sm btn-ghost" onclick="removeExamFile(${ex.id})" title="${ar ? 'حذف الملف المرفق' : 'Remove File'}">${ar ? 'إزالة الملف' : 'Remove File'}</button>` : ''}
        ${ex.can_edit ? `<button type="button" class="btn btn-sm" onclick="openExamModal(${ex.id})">${icon('edit', 13)} <span>${ar ? 'تعديل' : 'Edit'}</span></button>` : ''}
        ${ex.can_delete ? `<button type="button" class="btn btn-sm btn-danger" onclick="delExam(${ex.id})">${ar ? 'حذف' : 'Delete'}</button>` : ''}
      </div>
    </div>
  </article>`;
}

async function loadExams() {
  const el = document.getElementById('page-exams');
  if (!el) return;
  const ar = state.lang === 'ar';
  const isStu = state.user?.role === 'Student';
  const opts = await api('/exams/form-options').catch(() => ({
    can_create: false, can_manage_all: false, is_instructor_locked: false,
    subjects: [], departments: [], sections: [], instructors: [],
  }));
  window._examFormOpts = opts;
  const canCreate = !isStu && !!opts.can_create;
  const curScope = window._examScope || 'upcoming';
  const curType = window._examType || '';
  const curSearch = window._examSearch || '';
  const curSubj = window._examSubjId || '';
  const curSec = window._examSecId || '';

  el.innerHTML = `
    <div class="page-header${isStu ? ' stu-sec-anim' : ''}">
      <div>
        <div class="page-title">${ar ? 'الامتحانات' : 'Exams'}</div>
        <div class="page-sub">${ar
          ? (isStu ? 'مواعيد امتحاناتك، نوع الامتحان، حالته المباشرة، والملفات المرفقة من التدريسيين' : (opts.can_manage_all ? 'إضافة وجدولة الامتحانات (تتحول حالتها تلقائياً لجاري ومنتهي حسب الوقت) مع خيار الإلغاء والتأجيل' : 'إضافة امتحانات المواد المرتبطة بحسابك مع تحديد نوع الامتحان ونبذة من وإلى وملف المادة'))
          : (isStu ? 'Your exam schedule, live status, type, syllabus scope, and study files' : 'Schedule exams with automatic live status, types, scope notes, and optional files')}</div>
      </div>
      ${canCreate ? `<button type="button" class="btn btn-primary" onclick="openExamModal(null)">${icon('plus', 15)} <span>${ar ? 'إضافة امتحان' : 'Add Exam'}</span></button>` : ''}
    </div>

    <search class="exam-search-wrap">
      <form class="glass toolbar" style="gap:8px;flex-wrap:wrap" onsubmit="event.preventDefault();refreshExamsList()">
        <input id="exam-q-in" type="search" class="search-inp" style="flex:1;min-width:200px" value="${esc(curSearch)}"
          placeholder="${ar ? 'ابحث باسم الامتحان أو نوعه أو المادة أو التدريسي...' : 'Search title, type, subject, or instructor...'}"
          oninput="window._examSearch=this.value;clearTimeout(window._examT);window._examT=setTimeout(refreshExamsList,220)"/>
        <select aria-label="${ar ? 'الحالة والوقت' : 'Status Filter'}" style="min-width:145px" onchange="window._examScope=this.value;refreshExamsList()">
          <option value="upcoming" ${curScope==='upcoming'?'selected':''}>${ar ? 'الجارية والقادمة' : 'Live & Upcoming'}</option>
          <option value="active" ${curScope==='active'?'selected':''}>${ar ? 'الجارية الآن' : 'In Progress'}</option>
          <option value="all" ${curScope==='all'?'selected':''}>${ar ? 'كل الامتحانات' : 'All Exams'}</option>
          <option value="past" ${curScope==='past'?'selected':''}>${ar ? 'المنتهية والملغية' : 'Ended & Cancelled'}</option>
        </select>
        <select aria-label="${ar ? 'نوع الامتحان' : 'Exam Type'}" style="min-width:130px" onchange="window._examType=this.value;refreshExamsList()">
          <option value="">${ar ? 'كل الأنواع' : 'All Types'}</option>
          <option value="quiz" ${curType==='quiz'?'selected':''}>${ar ? 'كوز' : 'Quiz'}</option>
          <option value="midterm" ${curType==='midterm'?'selected':''}>${ar ? 'مد' : 'Midterm'}</option>
          <option value="custom" ${curType==='custom'?'selected':''}>${ar ? 'مخصص' : 'Custom'}</option>
        </select>
        ${!isStu && (opts.subjects || []).length ? `<select aria-label="${ar ? 'المادة' : 'Subject'}" style="min-width:165px" onchange="window._examSubjId=this.value;refreshExamsList()">
          <option value="">${ar ? 'كل المواد' : 'All Subjects'}</option>
          ${opts.subjects.map(s => `<option value="${s.id}" ${String(curSubj)===String(s.id)?'selected':''}>${esc(s.name)}${s.code ? ` (${esc(s.code)})` : ''}</option>`).join('')}
        </select>` : ''}
        ${!isStu && opts.can_manage_all && (opts.sections || []).length ? `<select aria-label="${ar ? 'الشعبة' : 'Section'}" style="min-width:150px" onchange="window._examSecId=this.value;refreshExamsList()">
          <option value="">${ar ? 'كل الشعب' : 'All Sections'}</option>
          ${opts.sections.map(s => `<option value="${s.id}" ${String(curSec)===String(s.id)?'selected':''}>${esc(s.department)} · ${esc(s.name)}</option>`).join('')}
        </select>` : ''}
      </form>
    </search>

    <div id="exams-host"></div>`;
  _ensureExamsAutoTick();
  await refreshExamsList();
}

async function refreshExamsList(silent = false) {
  const host = document.getElementById('exams-host');
  if (!host) return;
  const ar = state.lang === 'ar';
  const seq = (window._examSeq = (window._examSeq || 0) + 1);
  const qs = new URLSearchParams();
  if (window._examScope) qs.set('scope', window._examScope);
  if (window._examType) qs.set('exam_type', window._examType);
  if (window._examSearch) qs.set('search', window._examSearch);
  if (window._examSubjId) qs.set('subject_id', window._examSubjId);
  if (window._examSecId) qs.set('section_id', window._examSecId);
  try {
    const items = await api(`/exams?${qs.toString()}`);
    if (seq !== window._examSeq) return;
    window._examsCache = items || [];
    if (!items.length) {
      const canCreate = state.user?.role !== 'Student' && !!window._examFormOpts?.can_create;
      host.innerHTML = `<div class="glass empty-state" style="padding:40px 20px;text-align:center">
        ${icon('exam', 38)}
        <div style="font-weight:700;margin-top:8px">${ar ? 'لا توجد امتحانات حالياً' : 'No Exams Yet'}</div>
        <div class="muted" style="font-size:13px;margin-top:4px">${ar
          ? (window._examScope === 'past' ? 'لا توجد امتحانات منتهية أو ملغية في السجل.' : (window._examScope === 'active' ? 'لا يوجد امتحان جاري في هذا الوقت.' : 'عند إضافة امتحان من قبل التدريسي أو إدارة الكلية سيظهر هنا مع كافة تفاصيله.'))
          : 'Scheduled exams will appear here with full details and materials.'}</div>
        ${canCreate ? `<button type="button" class="btn btn-primary btn-sm" style="margin-top:14px" onclick="openExamModal(null)">${icon('plus', 14)} <span>${ar ? 'إضافة أول امتحان' : 'Add First Exam'}</span></button>` : ''}
      </div>`;
      return;
    }
    host.innerHTML = `<div class="exam-grid">${items.map(ex => renderExamCard(ex, ar)).join('')}</div>`;
  } catch (err) {
    if (!silent && seq === window._examSeq) {
      host.innerHTML = `<div class="glass muted" style="padding:18px;text-align:center">${esc(err.message)}</div>`;
    }
  }
}

async function openExamModal(examId = null) {
  const ar = state.lang === 'ar';
  const opts = await api('/exams/form-options').catch(() => window._examFormOpts || null);
  if (!opts || !opts.can_create) {
    toast(ar ? 'ليس لديك صلاحية إضافة أو تعديل الامتحانات.' : 'Permission denied.', 'error');
    return;
  }
  window._examFormOpts = opts;
  const subjects = opts.subjects || [];
  const allSections = opts.sections || [];
  const instructors = opts.instructors || [];
  if (!subjects.length) {
    toast(ar
      ? (opts.is_instructor_locked ? 'لا توجد مواد مرتبطة بحسابك حالياً. اطلب من إدارة الكلية ربط مادتك بحسابك أولاً.' : 'أضف مادة دراسية أولاً قبل إنشاء امتحان.')
      : 'No assigned subjects found.', 'warning');
    return;
  }

  const existing = examId ? (window._examsCache || []).find(x => x.id === examId) : null;
  const todayIso = new Date().toISOString().slice(0, 10);
  const initSubjId = existing?.subject_id || subjects[0].id;
  const initSubj = subjects.find(s => String(s.id) === String(initSubjId)) || subjects[0];
  const initInstId = existing?.instructor_user_id || initSubj?.instructor_user_id || (opts.is_instructor_locked ? state.user?.user_id : '');
  const initDate = existing?.exam_date || todayIso;
  const initType = existing?.exam_type || 'quiz';
  const initCustom = existing?.exam_type_custom || '';
  const initStatus = existing?.status || 'scheduled';
  const initStatusNote = existing?.status_note || '';

  const sectionOptionsHTML = (subjId, selectedSecId) => {
    const subj = subjects.find(s => String(s.id) === String(subjId));
    const linkedIds = new Set((subj?.section_ids || []).map(String));
    const list = linkedIds.size ? allSections.filter(sec => linkedIds.has(String(sec.id))) : allSections;
    return `<option value="">${ar ? 'كل الشعب المرتبطة بالمادة' : 'All linked sections'}</option>` +
      list.map(sec => `<option value="${sec.id}" ${String(selectedSecId)===String(sec.id)?'selected':''}>${esc(sec.department)} · ${esc(sec.name)}${sec.stage ? ` (${esc(sec.stage)})` : ''}</option>`).join('');
  };

  openModal(
    existing ? (ar ? 'تعديل تفاصيل الامتحان' : 'Edit Exam') : (ar ? 'إضافة امتحان جديد' : 'Add New Exam'),
    `<form id="exam-form" class="exam-form" novalidate>
      <fieldset class="exam-type-fieldset">
        <legend>${ar ? 'نوع الامتحان *' : 'Exam Type *'}</legend>
        <div class="exam-type-options">
          <label class="exam-type-opt">
            <input type="radio" name="exam_type" value="quiz" ${initType === 'quiz' ? 'checked' : ''}/>
            <span>${ar ? 'كوز' : 'Quiz'}</span>
          </label>
          <label class="exam-type-opt">
            <input type="radio" name="exam_type" value="midterm" ${initType === 'midterm' ? 'checked' : ''}/>
            <span>${ar ? 'مد' : 'Midterm'}</span>
          </label>
          <label class="exam-type-opt">
            <input type="radio" name="exam_type" value="custom" ${initType === 'custom' ? 'checked' : ''}/>
            <span>${ar ? 'اسم اختياري' : 'Custom'}</span>
          </label>
        </div>
      </fieldset>

      <div class="field" id="ex-type-custom-wrap" style="display:${initType === 'custom' ? 'block' : 'none'}">
        <label class="field-lbl" for="ex-type-custom">${ar ? 'اسم نوع الامتحان المخصص *' : 'Custom Exam Type Name *'}</label>
        <input id="ex-type-custom" name="exam_type_custom" type="text" maxlength="80" value="${esc(initCustom)}"
          ${initType === 'custom' ? 'required' : ''}
          placeholder="${ar ? 'مثال: عملي، شفهي، فاينل، سعي أول...' : 'e.g. Lab, Oral, Final...'}"/>
      </div>

      <div class="split-2">
        <div class="field">
          <label class="field-lbl" for="ex-subject">${ar ? 'المادة الدراسية *' : 'Subject *'}</label>
          <select id="ex-subject" name="subject_id" required>
            ${subjects.map(s => `<option value="${s.id}" ${String(s.id)===String(initSubjId)?'selected':''}>${esc(s.name)}${s.code ? ` (${esc(s.code)})` : ''}</option>`).join('')}
          </select>
        </div>
        <div class="field">
          <label class="field-lbl" for="ex-title">${ar ? 'عنوان الامتحان *' : 'Exam Title *'}</label>
          <input id="ex-title" name="title" type="text" required maxlength="200" value="${esc(existing?.title || '')}"
            placeholder="${ar ? 'مثال: امتحان نصف الفصل / كويز الفصل الأول' : 'e.g. Midterm Exam / Chapter 1 Quiz'}"/>
        </div>
      </div>

      <div class="split-2">
        <div class="field">
          <label class="field-lbl" for="ex-instructor">${ar ? 'التدريسي المسؤول' : 'Assigned Instructor'}</label>
          ${opts.is_instructor_locked
            ? `<input id="ex-instructor" type="text" value="${esc(state.user?.name || '')}" disabled aria-describedby="ex-inst-hint"/>
               <span id="ex-inst-hint" class="exam-field-hint">${ar ? 'يُربط تلقائياً بحسابك ومادتك المسندة.' : 'Automatically linked to your account.'}</span>`
            : `<select id="ex-instructor" name="instructor_user_id" aria-describedby="ex-inst-hint">
                <option value="">${ar ? 'تلقائي (حسب تدريسي المادة)' : 'Auto (Subject instructor)'}</option>
                ${instructors.map(u => `<option value="${u.id}" ${String(u.id)===String(initInstId)?'selected':''}>${esc(u.name)} — ${esc(u.role)}</option>`).join('')}
              </select>
              <span id="ex-inst-hint" class="exam-field-hint">${ar ? 'اختر حساب التدريسي الموجود ليتمكن أيضاً من رفع ملف المادة أو تعديل الحالة.' : 'Choose an existing teacher account.'}</span>`}
        </div>
        <div class="field">
          <label class="field-lbl" for="ex-section">${ar ? 'الشعبة المستهدفة' : 'Target Section'}</label>
          <select id="ex-section" name="section_id">
            ${sectionOptionsHTML(initSubjId, existing?.section_id || '')}
          </select>
        </div>
      </div>

      <div class="split-2">
        <div class="field">
          <label class="field-lbl" for="ex-date">${ar ? 'تاريخ ويوم الامتحان *' : 'Exam Date *'} <span class="exam-day-preview" id="ex-day-preview">${esc(_examWeekdayLabel(initDate, ar))}</span></label>
          <input id="ex-date" name="exam_date" type="date" required value="${esc(initDate)}"/>
        </div>
        <div class="field">
          <label class="field-lbl" for="ex-room">${ar ? 'القاعة / المختبر (اختياري)' : 'Room / Lab (optional)'}</label>
          <input id="ex-room" name="room" type="text" maxlength="64" value="${esc(existing?.room || '')}" placeholder="${ar ? 'مثال: قاعة 3 / مختبر الحاسوب' : 'e.g. Hall 3'}"/>
        </div>
      </div>

      <div class="split-2">
        <div class="field">
          <label class="field-lbl" for="ex-start">${ar ? 'وقت البدء *' : 'Start Time *'}</label>
          <input id="ex-start" name="start_time" type="time" required value="${esc(existing?.start_time || '09:00')}"/>
        </div>
        <div class="field">
          <label class="field-lbl" for="ex-end">${ar ? 'وقت الانتهاء (تلقائي ساعتان إن تُرك فارغاً)' : 'End Time (auto +2h if empty)'}</label>
          <input id="ex-end" name="end_time" type="time" value="${esc(existing?.end_time || '')}"/>
        </div>
      </div>

      ${existing ? `<div class="split-2">
        <div class="field">
          <label class="field-lbl" for="ex-status">${ar ? 'حالة الامتحان' : 'Exam Status'}</label>
          <select id="ex-status" name="status">
            <option value="scheduled" ${initStatus === 'scheduled' ? 'selected' : ''}>${ar ? 'تلقائي حسب الوقت (مجدول / جاري / منتهي)' : 'Auto by time'}</option>
            <option value="postponed" ${initStatus === 'postponed' ? 'selected' : ''}>${ar ? 'امتحان مؤجل' : 'Postponed'}</option>
            <option value="cancelled" ${initStatus === 'cancelled' ? 'selected' : ''}>${ar ? 'امتحان ملغي' : 'Cancelled'}</option>
          </select>
        </div>
        <div class="field" id="ex-status-note-wrap" style="display:${initStatus === 'cancelled' || initStatus === 'postponed' ? 'block' : 'none'}">
          <label class="field-lbl" for="ex-status-note">${ar ? 'سبب الإلغاء أو التأجيل (اختياري)' : 'Reason / Note (optional)'}</label>
          <input id="ex-status-note" name="status_note" type="text" maxlength="300" value="${esc(initStatusNote)}" placeholder="${ar ? 'مثال: بسبب عطلة رسمية أو تأجيل للأسبوع القادم' : 'e.g. Moved to next week'}"/>
        </div>
      </div>` : ''}

      <div class="split-2">
        <div class="field">
          <label class="field-lbl" for="ex-from">${ar ? 'نطاق المادة — من (اختياري)' : 'Syllabus From (optional)'}</label>
          <input id="ex-from" name="scope_from" type="text" maxlength="200" value="${esc(existing?.scope_from || '')}"
            placeholder="${ar ? 'مثال: المحاضرة 1 / الفصل الأول / ص 1' : 'e.g. Lecture 1 / Ch. 1'}"/>
        </div>
        <div class="field">
          <label class="field-lbl" for="ex-to">${ar ? 'نطاق المادة — إلى (اختياري)' : 'Syllabus To (optional)'}</label>
          <input id="ex-to" name="scope_to" type="text" maxlength="200" value="${esc(existing?.scope_to || '')}"
            placeholder="${ar ? 'مثال: المحاضرة 5 / الفصل الثالث / ص 48' : 'e.g. Lecture 5 / Ch. 3'}"/>
        </div>
      </div>

      <div class="field">
        <label class="field-lbl" for="ex-caption">${ar ? 'نبذة عن الامتحان / كابشن للطلبة (اختياري)' : 'Exam Caption / Notes (optional)'}</label>
        <textarea id="ex-caption" name="caption" rows="3" maxlength="2000"
          placeholder="${ar ? 'اكتب نبذة عن طبيعة الامتحان أو التعليمات أو المواضيع الداخلة من ... إلى ...' : 'Brief notes, topics covered, or instructions for students...'}">${esc(existing?.caption || '')}</textarea>
      </div>

      <div class="field">
        <label class="field-lbl" for="ex-file">${ar ? 'ملف المادة الامتحانية (اختياري — PDF / PPTX / DOCX / ZIP)' : 'Exam Study File (optional)'}</label>
        ${existing?.has_attachment ? `<div class="exam-file-current">
          <span style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${icon('file', 13)} ${esc(existing.attachment_filename)} (${fmtFileSize(existing.attachment_size)})</span>
          <label style="display:inline-flex;align-items:center;gap:5px;cursor:pointer;margin:0;white-space:nowrap;color:var(--danger)">
            <input type="checkbox" id="ex-rm-file" name="remove_attachment" value="1"/>
            <span>${ar ? 'حذف الملف' : 'Remove'}</span>
          </label>
        </div>` : ''}
        <input id="ex-file" name="file" type="file" accept=".pdf,.pptx,.ppt,.docx,.doc,.zip" aria-describedby="ex-file-hint"/>
        <span id="ex-file-hint" class="exam-field-hint">${ar ? 'يبدأ الامتحان تلقائياً عند حلول وقته ويظهر «جاري الآن»، ويُغلق تلقائياً بعد انتهاء وقته.' : 'Status automatically flips to In Progress at start time and Ended after end time.'}</span>
      </div>

      <label class="exam-notify-row" for="ex-notify">
        <input type="checkbox" id="ex-notify" name="notify" checked/>
        <span>${ar ? 'إرسال إشعار تلقائي للطلبة (داخل التطبيق + Push + تيليجرام)' : 'Notify target students automatically (In-App + Push + Telegram)'}</span>
      </label>

      <div id="ex-conflict-host" role="alert" aria-live="polite"></div>

      <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px">
        <button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button>
        <button type="submit" class="btn btn-primary" id="ex-sub-btn">${existing ? (ar ? 'حفظ التعديلات' : 'Save Changes') : (ar ? 'نشر الامتحان' : 'Publish Exam')}</button>
      </div>
    </form>`,
    { wide: true }
  );

  const formEl = document.getElementById('exam-form');
  const subjEl = document.getElementById('ex-subject');
  const secEl = document.getElementById('ex-section');
  const instEl = document.getElementById('ex-instructor');
  const dateEl = document.getElementById('ex-date');
  const startEl = document.getElementById('ex-start');
  const endEl = document.getElementById('ex-end');
  const dayPrev = document.getElementById('ex-day-preview');
  const customWrap = document.getElementById('ex-type-custom-wrap');
  const customIn = document.getElementById('ex-type-custom');
  const statusEl = document.getElementById('ex-status');
  const noteWrap = document.getElementById('ex-status-note-wrap');
  const conflictHost = document.getElementById('ex-conflict-host');
  let _lastConflicts = { conflicts: [], has_overlap: false, has_same_day: false };
  let _conflictSeq = 0;
  let _conflictTimer = null;

  const _renderConflicts = (data) => {
    _lastConflicts = data || { conflicts: [], has_overlap: false, has_same_day: false };
    if (!conflictHost) return;
    const list = _lastConflicts.conflicts || [];
    if (!list.length) {
      conflictHost.innerHTML = '';
      return;
    }
    const isOverlap = !!_lastConflicts.has_overlap;
    const headTxt = isOverlap
      ? (ar ? `⚠️ تحذير: يوجد تعارض بالوقت مع ${list.length} امتحان لنفس الشعبة!` : `Warning: Time conflict with ${list.length} exam(s) for the same section!`)
      : (ar ? `ℹ️ تنبيه: يوجد ${list.length} امتحان آخر لنفس الشعبة في نفس اليوم (بوقت مختلف)` : `Notice: ${list.length} other exam(s) on the same day for this section`);
    conflictHost.innerHTML = `<div class="exam-conflict-box ${isOverlap ? 'is-overlap' : 'is-same-day'}">
      <div class="exam-conflict-head">${headTxt}</div>
      <ul class="exam-conflict-list">
        ${list.map(c => {
          const tEnd = c.end_time || c.effective_end_time || '';
          const tStr = `${_fmt12h(c.start_time)}${tEnd ? ` - ${_fmt12h(tEnd)}` : ''}`;
          const lbl = ar ? (c.exam_type_label_ar || 'كوز') : (c.exam_type_label_en || 'Quiz');
          const sevBadge = c.severity === 'time_overlap'
            ? `<span class="badge b-absent">${ar ? 'تقاطع وقت' : 'Overlap'}</span>`
            : `<span class="badge b-warning">${ar ? 'نفس اليوم' : 'Same Day'}</span>`;
          return `<li class="exam-conflict-item">
            <div style="min-width:0;flex:1">
              <b>${esc(c.subject)}</b> — ${esc(c.title)} <span class="muted">(${esc(lbl)}${c.section ? ` · ${esc(c.section)}` : ''})</span>
              <div class="muted" style="font-size:11.5px">${esc(tStr)}${c.room ? ` · ${esc(c.room)}` : ''}${c.instructor_name ? ` · ${esc(c.instructor_name)}` : ''}</div>
            </div>
            ${sevBadge}
          </li>`;
        }).join('')}
      </ul>
    </div>`;
  };

  const _runConflictCheck = async () => {
    if (!subjEl?.value || !dateEl?.value || !startEl?.value) {
      _renderConflicts({ conflicts: [], has_overlap: false, has_same_day: false });
      return;
    }
    if (statusEl && (statusEl.value === 'cancelled' || statusEl.value === 'postponed')) {
      _renderConflicts({ conflicts: [], has_overlap: false, has_same_day: false });
      return;
    }
    const seq = ++_conflictSeq;
    try {
      const res = await api('/exams/check-conflicts', {
        method: 'POST',
        body: {
          subject_id: Number(subjEl.value),
          section_id: secEl?.value ? Number(secEl.value) : null,
          exam_date: dateEl.value,
          start_time: startEl.value,
          end_time: endEl?.value || '',
          exclude_exam_id: existing?.id || null,
        },
      });
      if (seq === _conflictSeq) _renderConflicts(res);
    } catch (_) {}
  };

  const _scheduleConflictCheck = () => {
    clearTimeout(_conflictTimer);
    _conflictTimer = setTimeout(_runConflictCheck, 220);
  };

  const _fmtNotifSuffix = (notif) => {
    if (!notif || !notif.sent) return '';
    const parts = [];
    if (notif.in_app) parts.push(ar ? 'داخل التطبيق' : 'in-app');
    if (notif.push_sent) parts.push(`Push: ${notif.push_sent}`);
    if (notif.telegram_sent) parts.push(`${ar ? 'تيليجرام' : 'TG'}: ${notif.telegram_sent}`);
    return parts.length ? (ar ? ` (تم إرسال إشعار: ${parts.join(' · ')})` : ` (Notified: ${parts.join(' · ')})`) : '';
  };

  formEl?.querySelectorAll('input[name="exam_type"]').forEach(r => {
    r.addEventListener('change', () => {
      const isCustom = r.value === 'custom' && r.checked;
      if (customWrap) customWrap.style.display = isCustom ? 'block' : 'none';
      if (customIn) {
        customIn.required = isCustom;
        if (isCustom) customIn.focus();
      }
    });
  });
  if (statusEl && noteWrap) {
    statusEl.addEventListener('change', () => {
      noteWrap.style.display = (statusEl.value === 'cancelled' || statusEl.value === 'postponed') ? 'block' : 'none';
      _scheduleConflictCheck();
    });
  }
  if (subjEl && secEl) {
    subjEl.addEventListener('change', () => {
      secEl.innerHTML = sectionOptionsHTML(subjEl.value, '');
      if (!opts.is_instructor_locked && instEl) {
        const chosen = subjects.find(s => String(s.id) === String(subjEl.value));
        if (chosen?.instructor_user_id) instEl.value = String(chosen.instructor_user_id);
      }
      _scheduleConflictCheck();
    });
    secEl.addEventListener('change', _scheduleConflictCheck);
  }
  if (dateEl && dayPrev) {
    dateEl.addEventListener('input', () => { dayPrev.textContent = _examWeekdayLabel(dateEl.value, ar); _scheduleConflictCheck(); });
    dateEl.addEventListener('change', () => { dayPrev.textContent = _examWeekdayLabel(dateEl.value, ar); _scheduleConflictCheck(); });
  }
  startEl?.addEventListener('change', _scheduleConflictCheck);
  startEl?.addEventListener('input', _scheduleConflictCheck);
  endEl?.addEventListener('change', _scheduleConflictCheck);
  endEl?.addEventListener('input', _scheduleConflictCheck);
  _runConflictCheck();

  formEl.onsubmit = async e => {
    e.preventDefault();
    const form = e.target;
    if (!form.checkValidity()) {
      const firstInvalid = form.querySelector(':invalid');
      if (firstInvalid) firstInvalid.focus();
      form.reportValidity();
      return;
    }
    const startVal = form.start_time.value;
    const endVal = form.end_time.value;
    if (endVal && endVal <= startVal) {
      modalError(ar ? 'وقت انتهاء الامتحان يجب أن يكون بعد وقت البدء.' : 'End time must be after start time.');
      form.end_time.focus();
      return;
    }

    const isSkippingConflict = statusEl && (statusEl.value === 'cancelled' || statusEl.value === 'postponed');
    if (!isSkippingConflict && _lastConflicts?.has_overlap) {
      const ok = await vaiConfirm(
        ar
          ? 'يوجد تعارض بالوقت مع امتحان آخر لنفس الشعبة! هل تريد الحفظ والنشر رغم التعارض؟'
          : 'This exam overlaps in time with another exam for the same section. Publish anyway?',
        { title: ar ? 'تأكيد مع وجود تعارض' : 'Time Conflict Warning', confirmText: ar ? 'نعم، احفظ رغم التعارض' : 'Save Anyway', danger: true }
      );
      if (!ok) return;
    }

    const btn = document.getElementById('ex-sub-btn');
    const origText = btn ? btn.textContent : '';
    if (btn) { btn.disabled = true; btn.textContent = ar ? 'جارٍ الحفظ...' : 'Saving...'; }

    try {
      const chosenType = form.querySelector('input[name="exam_type"]:checked')?.value || 'quiz';
      const payload = {
        subject_id: Number(form.subject_id.value),
        title: form.title.value.trim(),
        exam_type: chosenType,
        exam_type_custom: chosenType === 'custom' ? (form.exam_type_custom?.value.trim() || '') : '',
        section_id: form.section_id.value ? Number(form.section_id.value) : null,
        exam_date: form.exam_date.value,
        start_time: startVal,
        end_time: endVal || '',
        room: form.room.value.trim(),
        scope_from: form.scope_from.value.trim(),
        scope_to: form.scope_to.value.trim(),
        caption: form.caption.value.trim(),
        remove_attachment: !!document.getElementById('ex-rm-file')?.checked,
        notify: !!document.getElementById('ex-notify')?.checked,
      };
      if (existing && form.status) {
        payload.status = form.status.value;
        payload.status_note = form.status_note?.value.trim() || '';
      }
      if (!opts.is_instructor_locked && form.instructor_user_id) {
        payload.instructor_user_id = form.instructor_user_id.value ? Number(form.instructor_user_id.value) : null;
      }
      const file = form.file.files?.[0];
      if (file) {
        if (file.size > 10 * 1024 * 1024) {
          throw new Error(ar ? 'حجم الملف يتجاوز الحد الأقصى المسموح (10 MB).' : 'File exceeds 10 MB limit.');
        }
        payload.filename = file.name;
        payload.file_b64 = await new Promise((resolve, reject) => {
          const rd = new FileReader();
          rd.onload = () => resolve(String(rd.result || ''));
          rd.onerror = () => reject(new Error(ar ? 'تعذرت قراءة الملف.' : 'Failed to read file.'));
          rd.readAsDataURL(file);
        });
      }

      const saved = existing
        ? await api(`/exams/${existing.id}`, { method: 'PUT', body: payload })
        : await api('/exams', { method: 'POST', body: payload });
      const nSuffix = _fmtNotifSuffix(saved?.notification);
      toast(
        existing
          ? `${ar ? 'تم تحديث بيانات الامتحان بنجاح!' : 'Exam updated!'}${nSuffix}`
          : `${ar ? 'تم نشر الامتحان بنجاح وسيظهر للطلبة الآن!' : 'Exam published!'}${nSuffix}`,
        'success'
      );
      closeModal();
      await refreshExamsList();
    } catch (err) {
      modalError(err.message);
      if (btn) { btn.disabled = false; btn.textContent = origText; }
    }
  };
}

function openExamStatusModal(examId, targetStatus) {
  const ar = state.lang === 'ar';
  const ex = (window._examsCache || []).find(x => x.id === examId);
  const isCancel = targetStatus === 'cancelled';
  const title = isCancel
    ? (ar ? 'إلغاء الامتحان' : 'Cancel Exam')
    : (ar ? 'تأجيل الامتحان' : 'Postpone Exam');
  openModal(title, `<form id="ex-status-form" class="exam-form">
    <p class="muted" style="font-size:13px;margin:0 0 12px">${ar
      ? `سيظهر للطلبة تنبيه بأن امتحان «${esc(ex?.title || '')}» ${isCancel ? 'ملغي' : 'مؤجل'}.`
      : `Students will see "${esc(ex?.title || '')}" marked as ${isCancel ? 'Cancelled' : 'Postponed'}.`}</p>
    <div class="field">
      <label class="field-lbl" for="ex-st-note">${ar ? 'السبب أو الملاحظة للطلبة (اختياري)' : 'Reason / Note for students (optional)'}</label>
      <textarea id="ex-st-note" name="note" rows="3" maxlength="300" placeholder="${isCancel
        ? (ar ? 'مثال: تم إلغاء الكوز بناءً على توجيه القسم.' : 'e.g. Cancelled due to schedule change.')
        : (ar ? 'مثال: مؤجل إلى يوم الثلاثاء القادم بنفس الوقت.' : 'e.g. Postponed to next Tuesday.')}"></textarea>
    </div>
    <label class="exam-notify-row" for="ex-st-notify">
      <input type="checkbox" id="ex-st-notify" name="notify" checked/>
      <span>${ar ? 'إرسال إشعار عاجل للطلبة فوراً (Push + تيليجرام)' : 'Send urgent notification to students immediately'}</span>
    </label>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px">
      <button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'تراجع' : 'Close'}</button>
      <button type="submit" class="btn ${isCancel ? 'btn-danger' : 'btn-primary'}" id="ex-st-btn">${isCancel ? (ar ? 'تأكيد الإلغاء' : 'Confirm Cancel') : (ar ? 'تأكيد التأجيل' : 'Confirm Postpone')}</button>
    </div>
  </form>`);
  document.getElementById('ex-status-form').onsubmit = async e => {
    e.preventDefault();
    const btn = document.getElementById('ex-st-btn');
    if (btn) btn.disabled = true;
    try {
      const res = await api(`/exams/${examId}/status`, {
        method: 'POST',
        body: {
          status: targetStatus,
          note: e.target.note.value.trim(),
          notify: !!document.getElementById('ex-st-notify')?.checked,
        },
      });
      closeModal();
      const n = res?.notification;
      const nMsg = (n && n.sent && (n.push_sent || n.telegram_sent))
        ? (ar ? ` (Push: ${n.push_sent || 0} · تيليجرام: ${n.telegram_sent || 0})` : ` (Push: ${n.push_sent || 0})`)
        : '';
      toast((isCancel ? (ar ? 'تم وسم الامتحان كملغي وإبلاغ الطلبة.' : 'Exam cancelled.') : (ar ? 'تم تأجيل الامتحان وإبلاغ الطلبة.' : 'Exam postponed.')) + nMsg, 'warning');
      await refreshExamsList();
    } catch (err) {
      modalError(err.message);
      if (btn) btn.disabled = false;
    }
  };
}

async function restoreExamStatus(examId) {
  const ar = state.lang === 'ar';
  try {
    await api(`/exams/${examId}/status`, { method: 'POST', body: { status: 'scheduled', note: '' } });
    toast(ar ? 'تمت إعادة الامتحان إلى الحالة التلقائية حسب الوقت.' : 'Restored automatic schedule status.', 'success');
    await refreshExamsList();
  } catch (err) { toast(err.message, 'error'); }
}

async function quickUploadExamFile(examId, input) {
  const file = input?.files?.[0];
  if (input) input.value = '';
  if (!file) return;
  const ar = state.lang === 'ar';
  if (file.size > 10 * 1024 * 1024) {
    toast(ar ? 'حجم الملف يتجاوز الحد الأقصى (10 MB).' : 'File too large (max 10 MB).', 'error');
    return;
  }
  try {
    toast(ar ? 'جارٍ رفع ملف المادة الامتحانية...' : 'Uploading exam file...', 'info');
    const b64 = await new Promise((resolve, reject) => {
      const rd = new FileReader();
      rd.onload = () => resolve(String(rd.result || ''));
      rd.onerror = () => reject(new Error(ar ? 'تعذرت قراءة الملف.' : 'Failed to read file.'));
      rd.readAsDataURL(file);
    });
    await api(`/exams/${examId}/attachment`, {
      method: 'POST',
      body: { filename: file.name, file_b64: b64 },
    });
    toast(ar ? 'تم رفع ملف المادة الامتحانية بنجاح!' : 'Exam material uploaded!', 'success');
    await refreshExamsList();
  } catch (err) { toast(err.message, 'error'); }
}

async function removeExamFile(examId) {
  const ar = state.lang === 'ar';
  if (!(await vaiConfirm(ar ? 'هل تريد إزالة الملف المرفق بهذا الامتحان؟' : 'Remove the attached file?'))) return;
  try {
    await api(`/exams/${examId}/attachment`, { method: 'DELETE' });
    toast(ar ? 'تمت إزالة الملف.' : 'File removed.', 'warning');
    await refreshExamsList();
  } catch (err) { toast(err.message, 'error'); }
}

async function delExam(examId) {
  const ar = state.lang === 'ar';
  if (!(await vaiConfirm(ar ? 'هل تريد حذف هذا الامتحان نهائياً؟' : 'Delete this exam permanently?'))) return;
  try {
    await api(`/exams/${examId}`, { method: 'DELETE' });
    toast(ar ? 'تم حذف الامتحان.' : 'Exam deleted.', 'warning');
    await refreshExamsList();
  } catch (err) { toast(err.message, 'error'); }
}

const STAGES_AR = ['المرحلة الأولى', 'المرحلة الثانية', 'المرحلة الثالثة', 'المرحلة الرابعة', 'المرحلة الخامسة', 'المرحلة السادسة'];

async function openStudentTelegramBot(btn) {
  const ar = state.lang === 'ar';
  const orig = btn ? btn.innerHTML : '';
  if (btn) { btn.disabled = true; btn.textContent = ar ? 'جارٍ التجهيز...' : 'Preparing...'; }
  try {
    const res = await api('/telegram/student-link', { method: 'POST', body: {} });
    if (!res || !res.url) {
      throw new Error(ar ? 'تعذّر إنشاء رابط بوت تيليجرام.' : 'Could not create Telegram bot link.');
    }
    const tgUrl = res.tg_url || res.url;
    const webUrl = res.url;
    const botLbl = res.bot_username ? `@${esc(res.bot_username)}` : 'VAI System';
    openModal(ar ? 'ربط حسابك ببوت تيليجرام' : 'Connect Telegram Bot', `
      <div style="text-align:center;padding:8px 4px">
        <div class="muted" style="margin-bottom:14px;line-height:1.6">
          ${ar
            ? `اضغط لفتح بوت <b>${botLbl}</b> في تطبيق تيليجرام ثم اضغط <b>Start</b>.`
            : `Tap below to open <b>${botLbl}</b> in Telegram, then tap <b>Start</b>.`}
        </div>
        <a class="btn btn-primary" style="width:100%;height:44px;justify-content:center;text-decoration:none" href="${esc(tgUrl)}" onclick="setTimeout(closeModal,800)">
          ${icon('send', 16)} <span>${ar ? 'فتح تطبيق تيليجرام مباشرة' : 'Open Telegram App'}</span>
        </a>
        <div style="margin-top:10px">
          <a class="btn btn-ghost btn-sm" style="width:100%;justify-content:center;text-decoration:none" href="${esc(webUrl)}" target="_blank" rel="noopener">
            ${ar ? 'فتح عبر المتصفح (في حال استخدام VPN)' : 'Open via Browser (VPN)'}
          </a>
        </div>
      </div>
    `);
    // Modal button is explicit user gesture for tg:// (avoids OS error popups when Telegram isn't installed)
  } catch (err) {
    toast(err.message || (ar ? 'حدث خطأ أثناء الاتصال بالخادم.' : 'Server error'), 'error');
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = orig; }
  }
}

function copyStudentPortalLink() {
  const url = `${window.location.origin}/student`;
  const ar = state.lang === 'ar';
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(url).then(
      () => toast(ar ? `تم نسخ رابط بوابة الطلبة: ${url}` : `Copied Student Portal link: ${url}`, 'success'),
      () => prompt(ar ? 'انسخ رابط بوابة الطلبة:' : 'Copy Student Portal link:', url)
    );
  } else {
    prompt(ar ? 'انسخ رابط بوابة الطلبة:' : 'Copy Student Portal link:', url);
  }
}

async function loadStudents() {
  const el = document.getElementById('page-students');
  const ar = state.lang === 'ar';
  if (!hasPerm('manage_students')) {
    el.innerHTML = `<div class="glass empty-state">${icon('shield', 38)}<div class="section-title">${ar ? 'غير مصرح' : 'Access Restricted'}</div><div class="muted">${ar ? 'هذا القسم متاح لصاحب الحساب الرئيسي فقط.' : 'This section is available to the college account owner only.'}</div></div>`;
    return;
  }
  prewarmFaceApi(300);
  const [depts, secs, students] = await Promise.all([
    api('/departments').catch(() => []),
    api('/sections').catch(() => []),
    api('/students').catch(() => []),
  ]);
  window._sectionsCache = secs;
  window._studentsCache = students;
  window._allStudentsDepts = depts;
  const f = state._allStFilter || (state._allStFilter = { q: '', deptId: '', secId: '', gender: '', status: '' });
  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">${ar ? 'الطلاب' : 'Students'}</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button type="button" class="btn btn-ghost btn-sm" onclick="copyStudentPortalLink()">${icon('send', 15)}<span>${ar ? 'نسخ رابط بوابة الطلبة' : 'Copy Student Link'}</span></button>
        <a class="btn btn-ghost btn-sm" href="/api/students/excel-template" download>${icon('download', 15)}<span>${ar ? 'قالب Excel' : 'Template'}</span></a>
        <button type="button" class="btn btn-ghost btn-sm" id="all-st-export-btn" onclick="exportAllStudentsExcel()">${icon('download', 15)}<span>${ar ? 'تصدير كل الطلبة (Excel)' : 'Export Excel'}</span></button>
        <button type="button" class="btn" onclick="openImportStudentsModal()">${icon('materials', 15)}<span>${ar ? 'استيراد Excel' : 'Import Excel'}</span></button>
        <button type="button" class="btn btn-primary" onclick="editStudent()">${icon('plus', 15)}<span>${ar ? 'إضافة طالب' : 'Add Student'}</span></button>
      </div>
    </div>
    <div class="glass toolbar" style="gap:8px;flex-wrap:wrap;margin-bottom:14px">
      <input id="all-st-q" placeholder="${ar ? 'ابحث باسم الطالب أو الرقم الجامعي...' : 'Search by name or student ID...'}" value="${esc(f.q)}" style="flex:1;min-width:200px"/>
      <select id="all-st-dept" style="min-width:165px">
        <option value="">${ar ? 'كل الأقسام' : 'All Departments'}</option>
        ${depts.map(d => `<option value="${d.id}" ${String(f.deptId)===String(d.id)?'selected':''}>${esc(d.name)}</option>`).join('')}
      </select>
      <select id="all-st-sec" style="min-width:155px"></select>
      <select id="all-st-gen" style="min-width:120px">
        <option value="">${ar ? 'كل الأجناس' : 'All Genders'}</option>
        <option value="ذكر" ${f.gender==='ذكر'?'selected':''}>${ar ? 'ذكر' : 'Male'}</option>
        <option value="أنثى" ${f.gender==='أنثى'?'selected':''}>${ar ? 'أنثى' : 'Female'}</option>
      </select>
      <select id="all-st-st" style="min-width:125px">
        <option value="">${ar ? 'كل الحالات' : 'All Statuses'}</option>
        <option value="active" ${f.status==='active'?'selected':''}>${ar ? 'نشط' : 'Active'}</option>
        <option value="suspended" ${f.status==='suspended'?'selected':''}>${ar ? 'معلّق' : 'Suspended'}</option>
        <option value="graduated" ${f.status==='graduated'?'selected':''}>${ar ? 'متخرج' : 'Graduated'}</option>
        <option value="withdrawn" ${f.status==='withdrawn'?'selected':''}>${ar ? 'منسحب' : 'Withdrawn'}</option>
      </select>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px;flex-wrap:wrap">
      <div class="muted" id="all-st-count"></div>
      <div class="muted" style="font-size:12px">${ar ? 'رابط دخول الطالب المعزول:' : 'Student Portal URL:'} <code class="mono" style="color:var(--cyan)">/student</code></div>
    </div>
    <div id="all-st-host"></div>`;

  const dSel = document.getElementById('all-st-dept');
  const sSel = document.getElementById('all-st-sec');
  const qIn = document.getElementById('all-st-q');
  const gSel = document.getElementById('all-st-gen');
  const stSel = document.getElementById('all-st-st');

  function syncAllStSecs(keepSec = false) {
    const depId = dSel.value;
    const filtered = depId ? secs.filter(x => String(x.department_id) === String(depId)) : secs;
    const prev = keepSec ? f.secId : '';
    sSel.innerHTML = `<option value="">${ar ? 'كل الشعب' : 'All Sections'}</option>` +
      filtered.map(s => `<option value="${s.id}" ${String(prev)===String(s.id)?'selected':''}>${esc(depId ? s.name : s.label)}</option>`).join('');
    if (!keepSec) f.secId = '';
  }

  function applyAllStFilter() {
    f.q = (qIn.value || '').trim();
    f.deptId = dSel.value;
    f.secId = sSel.value;
    f.gender = gSel.value;
    f.status = stSel.value;
    const q = f.q.toLowerCase();
    const list = (window._studentsCache || []).filter(s => {
      if (f.deptId && String(s.department_id) !== String(f.deptId)) return false;
      if (f.secId && String(s.section_id) !== String(f.secId)) return false;
      if (f.gender && (s.gender || '') !== f.gender) return false;
      if (f.status && s.status !== f.status) return false;
      if (q) {
        const hay = `${s.full_name || ''} ${s.student_number || ''} ${s.department || ''} ${s.section || ''} ${s.phone || ''} ${s.email || ''}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    const cnt = document.getElementById('all-st-count');
    if (cnt) cnt.textContent = ar ? `عدد الطلبة: ${list.length} من ${window._studentsCache.length}` : `Showing ${list.length} of ${window._studentsCache.length} students`;
    renderStudentsTable(list, 'all-st-host');
  }

  dSel.onchange = () => { syncAllStSecs(false); applyAllStFilter(); };
  sSel.onchange = applyAllStFilter;
  gSel.onchange = applyAllStFilter;
  stSel.onchange = applyAllStFilter;
  qIn.oninput = applyAllStFilter;
  syncAllStSecs(true);
  applyAllStFilter();
}

function exportAllStudentsExcel() {
  const f = state._allStFilter || {};
  const qs = new URLSearchParams();
  if (f.q) qs.set('search', f.q);
  if (f.deptId) qs.set('department_id', f.deptId);
  if (f.secId) qs.set('section_id', f.secId);
  if (f.gender) qs.set('gender', f.gender);
  if (f.status) qs.set('status', f.status);
  const url = '/api/students/export-excel' + (qs.toString() ? '?' + qs.toString() : '');
  const a = document.createElement('a');
  a.href = url;
  a.download = 'VAI_All_Students.xlsx';
  document.body.appendChild(a);
  a.click();
  a.remove();
}

function _syncBulkBar(hostId) {
  const ar = state.lang === 'ar';
  const chks = [...document.querySelectorAll(`.st-chk-${hostId}`)];
  const checked = chks.filter(c => c.checked);
  const allBox = document.getElementById(`chk-all-${hostId}`);
  const delBtn = document.getElementById(`btn-del-sel-${hostId}`);
  if (allBox) {
    allBox.checked = chks.length > 0 && checked.length === chks.length;
    allBox.indeterminate = checked.length > 0 && checked.length < chks.length;
  }
  if (delBtn) {
    delBtn.style.display = checked.length > 0 ? 'inline-flex' : 'none';
    delBtn.textContent = ar ? `حذف المحدد (${checked.length})` : `Delete Selected (${checked.length})`;
  }
}
function _toggleAllStudents(hostId, on) {
  document.querySelectorAll(`.st-chk-${hostId}`).forEach(c => { c.checked = !!on; });
  _syncBulkBar(hostId);
}
async function bulkDeleteStudents(hostId, deleteAll = false) {
  const ar = state.lang === 'ar';
  const chks = [...document.querySelectorAll(`.st-chk-${hostId}`)];
  const ids = (deleteAll ? chks : chks.filter(c => c.checked)).map(c => Number(c.dataset.sid)).filter(Boolean);
  if (!ids.length) return;
  const msg = deleteAll
    ? (ar ? `هل أنت متأكد من حذف جميع الطلبة المعروضين (${ids.length} طالب) مع سجلات حضورهم وحساباتهم؟ لا يمكن التراجع عن هذا الإجراء.` : `Delete ALL ${ids.length} listed student(s) and their attendance records? This cannot be undone.`)
    : (ar ? `هل أنت متأكد من حذف ${ids.length} طالب محدد مع سجلات حضورهم وحساباتهم؟` : `Delete ${ids.length} selected student(s) and their attendance records?`);
  if (!(await vaiConfirm(msg))) return;
  try {
    const r = await api('/students/bulk-delete', { method: 'POST', body: { student_ids: ids } });
    toast(ar ? `تم حذف ${r.deleted} طالب بنجاح.` : `Deleted ${r.deleted} student(s).`, 'warning');
    refreshNavDeptTree();
    if (state.page === 'students') loadStudents(); else loadDepartments();
  } catch (err) {
    toast(err.message, 'error');
  }
}

function renderStudentsTable(rows, hostId = 'st-host') {
  const host = document.getElementById(hostId), can = hasPerm('manage_students');
  if (!host) return;
  const ar = state.lang === 'ar';
  if (!rows.length) {
    host.innerHTML = `<div class="glass empty-state">${icon('students', 38)}<div class="section-title">${ar ? 'لا يوجد طلبة بعد' : 'No Students Yet'}</div><div class="muted">${ar ? 'أضف أول طالب لبدء تتبع الحضور ببطاقات QR و NFC.' : 'Add your first student to begin tracking QR & NFC attendance.'}</div>${can ? `<button class="btn btn-primary" onclick="editStudent(null, state.selSecId || null, state.selDeptName || '')">${ar ? 'إضافة طالب' : 'Add Student'}</button>` : ''}</div>`;
    return;
  }
  const bulkBar = can ? `<div class="glass" style="padding:10px 14px;margin-bottom:10px;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
    <label style="display:inline-flex;align-items:center;gap:8px;cursor:pointer;font-size:13px;font-weight:600;margin:0">
      <input type="checkbox" id="chk-all-${hostId}" onchange="_toggleAllStudents('${hostId}', this.checked)"/>
      <span>${ar ? `تحديد الكل (${rows.length})` : `Select All (${rows.length})`}</span>
    </label>
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      <button type="button" class="btn btn-danger btn-sm" id="btn-del-sel-${hostId}" style="display:none" onclick="bulkDeleteStudents('${hostId}', false)"></button>
      <button type="button" class="btn btn-danger btn-sm" onclick="bulkDeleteStudents('${hostId}', true)">${ar ? `حذف الكل (${rows.length})` : `Delete All (${rows.length})`}</button>
    </div>
  </div>` : '';
  host.innerHTML = `${bulkBar}<div class="record-list" role="list">
    ${rows.map(s => {
      const init = (s.full_name || 'S').trim().slice(0, 1).toUpperCase();
      return `<div class="glass record-row st-${esc(s.status)}" role="listitem">
        <div class="record-lead">
          ${can ? `<input type="checkbox" class="st-chk-${hostId}" data-sid="${s.id}" onchange="_syncBulkBar('${hostId}')" aria-label="${esc(s.full_name)}" style="width:17px;height:17px;cursor:pointer;flex-shrink:0"/>` : ''}
          <div class="record-avatar">${esc(init)}</div>
          <div class="record-main">
            <div class="record-title-row">
              <span class="record-title">${esc(s.full_name)}</span>
              <code class="mono" style="font-size:11.8px;color:var(--cyan)">${esc(s.student_number)}</code>
              <span class="badge b-${esc(s.status)}">${esc(ar ? (AR_DICT[s.status] || s.status) : s.status)}</span>
            </div>
            <div class="record-meta">
              <span class="meta-chip">${icon('building', 13)} ${esc(s.department)}</span>
              <span class="meta-chip">${icon('sections', 13)} ${esc(s.section)}${s.stage ? ` · ${esc(s.stage)}` : ''}</span>
              ${s.gender ? `<span class="meta-chip">${icon('user', 13)} ${esc(s.gender)}</span>` : ''}
              ${s.nfc_uid ? `<span class="meta-chip">${icon('nfc', 13)} <code class="mono" style="font-size:11.5px">${esc(s.nfc_uid)}</code></span>` : ''}
              ${s.has_face ? `<span class="meta-chip" style="color:var(--emerald);border-color:rgba(52,211,153,0.35)">${icon('face', 13)} ${ar ? 'بصمة وجه' : 'Face Enrolled'}</span>` : ''}
            </div>
          </div>
        </div>
        <div class="record-aside">
          <div class="record-actions">
            <button type="button" class="btn btn-ghost btn-sm" onclick="viewProfile(${s.id})">${ar ? 'الملف' : 'Profile'}</button>
            <button type="button" class="btn btn-primary btn-sm" onclick="viewIdCard(${s.id})">${ar ? 'بطاقة QR' : 'ID Card (QR)'}</button>
            ${can ? `<button type="button" class="btn btn-ghost btn-sm" onclick="openFaceEnrollModal(${s.id},${jsAttr(s.full_name)},${!!s.has_face})">${ar ? (s.has_face ? 'تحديث الوجه' : 'بصمة الوجه') : (s.has_face ? 'Update Face' : 'Enroll Face')}</button><button type="button" class="btn btn-ghost btn-sm" onclick="transferSingleModal(${s.id},${jsAttr(s.full_name)})">${ar ? 'نقل' : 'Transfer'}</button><button type="button" class="btn btn-ghost btn-sm" onclick="editStudent(${s.id})">${ar ? 'تعديل' : 'Edit'}</button><button type="button" class="btn btn-danger btn-sm" onclick="delStudent(${s.id})">${ar ? 'حذف' : 'Delete'}</button>` : ''}
          </div>
        </div>
      </div>`;
    }).join('')}
  </div>`;
}

async function transferSingleModal(studentId, studentName) {
  const ar = state.lang === 'ar';
  const secs = await api('/sections').catch(() => window._sectionsCache || []);
  const depts = [...new Set(secs.map(x => x.department).filter(Boolean))].sort();
  openModal(`${ar ? 'نقل الطالب' : 'Transfer Student'} — ${studentName}`, `<form id="tr1-form">
    <div class="field"><label class="field-lbl">${ar ? 'القسم المستهدف' : 'Target Department'}</label>
      <select id="tr1-dept"><option value="">${ar ? 'كل الأقسام' : 'All Departments'}</option>${depts.map(d => `<option value="${esc(d)}">${esc(d)}</option>`).join('')}</select>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'الشعبة المستهدفة *' : 'Target Section *'}</label>
      <select id="tr1-sec" name="to_section_id" required></select>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px"><button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button><button class="btn btn-primary" type="submit">${ar ? 'تأكيد النقل' : 'Confirm Transfer'}</button></div>
  </form>`);
  const dSel = document.getElementById('tr1-dept'), sSel = document.getElementById('tr1-sec');
  function syncTr1() {
    const ch = dSel.value;
    const list = ch ? secs.filter(x => x.department === ch) : secs;
    sSel.innerHTML = list.map(s => `<option value="${s.id}">${esc((ch ? s.name : s.label) + (s.stage ? ' · ' + s.stage : ''))}</option>`).join('');
  }
  dSel.onchange = syncTr1; syncTr1();
  document.getElementById('tr1-form').onsubmit = async e => {
    e.preventDefault();
    try {
      await api('/sections/transfer', { method: 'POST', body: { to_section_id: Number(sSel.value), student_ids: [studentId] } });
      closeModal();
      toast(ar ? 'تم نقل الطالب مع جميع بياناته.' : 'Student transferred.', 'success');
      refreshNavDeptTree();
      if (state.page === 'students') loadStudents(); else loadDepartments();
    } catch (err) { modalError(err.message); }
  };
}

async function batchTransferModal(fromSecId, deptName, secName) {
  const ar = state.lang === 'ar';
  const [secs, students] = await Promise.all([api('/sections').catch(() => []), api(`/students?section_id=${fromSecId}`)]);
  const otherSecs = secs.filter(x => x.id !== fromSecId);
  const depts = [...new Set(otherSecs.map(x => x.department).filter(Boolean))].sort();
  openModal(ar ? `نقل / ترحيل طلبة (${deptName} · ${secName})` : `Transfer / Promote (${secName})`, `<form id="trb-form">
    <div class="field"><label class="field-lbl">${ar ? 'القسم المستهدف' : 'Target Department'}</label>
      <select id="trb-dept"><option value="">${ar ? 'كل الأقسام' : 'All Departments'}</option>${depts.map(d => `<option value="${esc(d)}">${esc(d)}</option>`).join('')}</select>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'الشعبة / المرحلة المستهدفة *' : 'Target Section / Stage *'}</label>
      <select id="trb-sec" name="to_section_id" required></select>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'اختر الطلبة المراد نقلهم' : 'Select Students to Transfer'}</label>
      <div style="margin-bottom:6px"><button type="button" class="btn btn-ghost btn-sm" onclick="document.querySelectorAll('#trb-form input[name=st]').forEach(c=>c.checked=true)">${ar ? 'تحديد الكل' : 'Select All'}</button></div>
      <div class="check-list" style="max-height:200px">${students.map(st => `<label class="check-row"><input type="checkbox" name="st" value="${st.id}" checked/><span><b>${esc(st.full_name)}</b> (${esc(st.student_number)})</span></label>`).join('') || `<span class="muted">${ar ? 'لا يوجد طلاب' : 'No students'}</span>`}</div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:12px"><button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button><button class="btn btn-primary" type="submit">${ar ? 'نقل / ترحيل الآن' : 'Transfer Now'}</button></div>
  </form>`);
  const dSel = document.getElementById('trb-dept'), sSel = document.getElementById('trb-sec');
  function syncTrb() {
    const ch = dSel.value;
    const list = ch ? otherSecs.filter(x => x.department === ch) : otherSecs;
    sSel.innerHTML = list.map(s => `<option value="${s.id}">${esc((ch ? s.name : s.label) + (s.stage ? ' · ' + s.stage : ''))}</option>`).join('') || `<option value="">${ar ? 'أنشئ شعبة أخرى أولًا' : 'Create another section first'}</option>`;
  }
  dSel.onchange = syncTrb; syncTrb();
  document.getElementById('trb-form').onsubmit = async e => {
    e.preventDefault();
    const ids = [...e.target.querySelectorAll('input[name=st]:checked')].map(c => Number(c.value));
    if (!ids.length) { modalError(ar ? 'اختر طالبًا واحدًا على الأقل.' : 'Select at least one student.'); return; }
    try {
      const r = await api('/sections/transfer', { method: 'POST', body: { from_section_id: fromSecId, to_section_id: Number(sSel.value), student_ids: ids } });
      closeModal();
      toast(ar ? `تم نقل/ترحيل ${r.count} طالب مع جميع بياناتهم.` : `Transferred ${r.count} student(s).`, 'success');
      refreshNavDeptTree();
      loadDepartments();
    } catch (err) { modalError(err.message); }
  };
}
async function editStudent(id = null, presetSecId = null, presetDept = '') {
  const ar = state.lang === 'ar';
  const s = id ? (window._studentsCache || []).find(x => x.id === id) : null;
  const normName = v => String(v || '').trim().replace(/\s+/g, ' ').toLowerCase();
  const [deptRows, rawSecs] = await Promise.all([
    api('/departments').catch(() => []),
    api('/sections').catch(() => []),
  ]);
  let secs = (Array.isArray(rawSecs) && rawSecs.length)
    ? rawSecs
    : (Array.isArray(window._sectionsCache) && window._sectionsCache.length
        ? window._sectionsCache
        : (Array.isArray(window._deptSectionsCache) ? window._deptSectionsCache : []));
  if (!secs.length && deptRows.some(d => (d.sections || 0) > 0)) {
    const perDept = await Promise.all(
      deptRows.filter(d => (d.sections || 0) > 0).map(d => api(`/sections?department_id=${d.id}`).catch(() => []))
    );
    secs = perDept.flat();
  }
  window._sectionsCache = secs;
  const deptByNorm = new Map();
  for (const d of deptRows) {
    if (d?.name) deptByNorm.set(normName(d.name), d);
  }
  const deptSet = new Set([
    ...deptRows.map(d => d.name).filter(Boolean),
    ...secs.map(x => x.department).filter(Boolean),
  ]);
  const depts = [...deptSet].sort((a, b) => a.localeCompare(b, 'ar'));
  const rawPresetDept = (s && s.department && s.department !== '—') ? s.department : (presetDept || '');
  const curDept = (rawPresetDept && deptByNorm.get(normName(rawPresetDept))?.name) || rawPresetDept || (!s && depts.length === 1 ? depts[0] : '');
  if (curDept && !depts.includes(curDept)) depts.push(curDept);
  const noDepts = depts.length === 0;
  const curStage = (s?.stage || '').trim();
  const stageOpts = (curStage && !STAGES_AR.includes(curStage) ? [curStage, ...STAGES_AR] : STAGES_AR);

  openModal(s ? (ar ? 'تعديل بيانات الطالب' : 'Edit Student') : (ar ? 'إضافة طالب' : 'Add Student'), `<form id="st-form">
    <div class="field"><label class="field-lbl">${ar ? 'الرقم الجامعي *' : 'Student ID *'}</label><input name="student_number" required value="${esc(s?.student_number || '')}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'اسم الطالب الكامل *' : 'Full Name *'}</label><input name="full_name" required value="${esc(s?.full_name || '')}"/></div>
    <div class="field">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:5px">
        <label class="field-lbl" style="margin:0">${ar ? 'القسم' : 'Department'}</label>
        <button type="button" class="btn btn-ghost btn-sm" id="btn-inline-dept" style="display:${noDepts ? 'none' : 'inline-flex'};padding:3px 10px;font-size:11.5px;color:var(--cyan)">${ar ? '+ قسم جديد' : '+ New Department'}</button>
      </div>
      <select id="st-dept-sel" name="department" style="${noDepts ? 'display:none' : ''}"><option value="">${ar ? 'اختر القسم' : 'Select Department'}</option>${depts.map(d => `<option value="${esc(d)}" ${curDept===d?'selected':''}>${esc(d)}</option>`).join('')}</select>
      <div id="st-new-dept-wrap" style="display:${noDepts ? 'block' : 'none'};margin-top:${noDepts ? '0' : '6px'}">
        <input id="st-new-dept" name="new_department" placeholder="${ar ? 'اكتب اسم القسم الجديد...' : 'Enter new department name...'}" autocomplete="off"/>
      </div>
    </div>
    <div class="split-2">
      <div class="field">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:5px">
          <label class="field-lbl" style="margin:0">${ar ? 'الشعبة' : 'Section'}</label>
          <button type="button" class="btn btn-ghost btn-sm" id="btn-inline-sec" style="display:${noDepts ? 'none' : 'inline-flex'};padding:3px 10px;font-size:11.5px;color:var(--cyan)">${ar ? '+ شعبة جديدة' : '+ New Section'}</button>
        </div>
        <select id="st-sec-sel" name="section_id" style="${noDepts ? 'display:none' : ''}"></select>
        <div id="st-new-sec-wrap" style="display:${noDepts ? 'block' : 'none'};margin-top:${noDepts ? '0' : '6px'}">
          <input id="st-new-sec" name="new_section" placeholder="${ar ? 'مثال: 1 أو A' : 'e.g. 1 or A'}" autocomplete="off"/>
        </div>
      </div>
      <div class="field"><label class="field-lbl">${ar ? 'المرحلة الدراسية' : 'Academic Stage'}</label><select id="st-stage-sel" name="stage"><option value="">${ar ? 'حسب الشعبة / غير محدد' : 'From Section / Unset'}</option>${stageOpts.map(st => `<option value="${esc(st)}" ${curStage===st?'selected':''}>${esc(st)}</option>`).join('')}</select></div>
    </div>
    <div class="split-2">
      <div class="field"><label class="field-lbl">${ar ? 'الجنس' : 'Gender'}</label>
        <select name="gender">
          <option value="">${ar ? 'غير محدد' : 'Unspecified'}</option>
          <option value="ذكر" ${s?.gender==='ذكر'?'selected':''}>${ar ? 'ذكر' : 'Male'}</option>
          <option value="أنثى" ${s?.gender==='أنثى'?'selected':''}>${ar ? 'أنثى' : 'Female'}</option>
        </select>
      </div>
      <div class="field"><label class="field-lbl">${ar ? 'رقم الهاتف' : 'Phone'}</label><input name="phone" value="${esc(s?.phone || '')}"/></div>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'البريد الإلكتروني' : 'Email'}</label><input name="email" value="${esc(s?.email || '')}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'معرف بطاقة NFC' : 'NFC Card UID'}</label><div style="display:flex;gap:8px"><input id="nfc-in" name="nfc_uid" value="${esc(s?.nfc_uid || '')}" placeholder="04:A1:B2:C3..."/><button type="button" class="btn" onclick="enrollNfcUid()">${ar ? 'مسح NFC' : 'Tap NFC'}</button></div></div>
    <div class="field"><label class="field-lbl">${ar ? 'الحالة' : 'Status'}</label><select name="status">${['active','suspended','graduated','withdrawn'].map(x => `<option value="${x}" ${s?.status===x?'selected':''}>${ar ? (AR_DICT[x] || x) : x}</option>`).join('')}</select></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button><button class="btn btn-primary" id="st-submit-btn" type="submit">${ar ? 'حفظ الطالب' : 'Save Student'}</button></div>
  </form>`);

  const deptSel = document.getElementById('st-dept-sel');
  const secSel = document.getElementById('st-sec-sel');
  const newDeptWrap = document.getElementById('st-new-dept-wrap');
  const newDeptIn = document.getElementById('st-new-dept');
  const newSecWrap = document.getElementById('st-new-sec-wrap');
  const newSecIn = document.getElementById('st-new-sec');
  const btnDept = document.getElementById('btn-inline-dept');
  const btnSec = document.getElementById('btn-inline-sec');

  let inlineDeptOn = noDepts;
  let inlineSecOn = noDepts;
  let prevDeptVal = curDept;
  let prevSecVal = String(s?.section_id || presetSecId || '');

  function getFilteredSections(chosenDept) {
    if (!chosenDept) return [...secs];
    const targetNorm = normName(chosenDept);
    const targetDeptObj = deptByNorm.get(targetNorm);
    const targetId = targetDeptObj ? Number(targetDeptObj.id) : null;
    return secs
      .filter(x => (targetId && Number(x.department_id) === targetId) || normName(x.department) === targetNorm)
      .sort((a, b) => String(a.name || '').localeCompare(String(b.name || ''), 'ar', { numeric: true }));
  }

  function setInlineDept(on) {
    inlineDeptOn = !!on;
    deptSel.style.display = inlineDeptOn ? 'none' : '';
    newDeptWrap.style.display = inlineDeptOn ? 'block' : 'none';
    btnDept.textContent = inlineDeptOn ? (ar ? '← اختيار قسم موجود' : '← Choose existing') : (ar ? '+ قسم جديد' : '+ New Department');
    if (inlineDeptOn) {
      if (deptSel.value) prevDeptVal = deptSel.value;
      if (secSel.value) prevSecVal = secSel.value;
      deptSel.value = '';
      setInlineSec(true);
      btnSec.style.display = 'none';
      setTimeout(() => newDeptIn.focus(), 40);
    } else {
      newDeptIn.value = '';
      btnSec.style.display = noDepts ? 'none' : 'inline-flex';
      if (prevDeptVal && depts.includes(prevDeptVal)) deptSel.value = prevDeptVal;
      setInlineSec(false);
    }
  }
  function setInlineSec(on) {
    inlineSecOn = !!on;
    secSel.style.display = inlineSecOn ? 'none' : '';
    newSecWrap.style.display = inlineSecOn ? 'block' : 'none';
    btnSec.textContent = inlineSecOn ? (ar ? '← اختيار من الشعب الموجودة' : '← Choose existing section') : (ar ? '+ شعبة جديدة' : '+ New Section');
    if (inlineSecOn) {
      if (secSel.value) prevSecVal = secSel.value;
      secSel.value = '';
    } else {
      newSecIn.value = '';
    }
  }
  btnDept.onclick = () => {
    setInlineDept(!inlineDeptOn);
    if (!inlineDeptOn) syncSections(prevSecVal || null);
  };
  btnSec.onclick = () => {
    const next = !inlineSecOn;
    setInlineSec(next);
    if (!next) syncSections(prevSecVal || null);
  };

  function syncSections(selectedSecId = null) {
    const chosenDept = deptSel.value;
    const filtered = getFilteredSections(chosenDept);
    const placeholder = filtered.length
      ? (ar ? `اختر من الشعب الموجودة (${filtered.length})` : `Choose existing section (${filtered.length})`)
      : (ar ? 'لا توجد شعب — أضف شعبة جديدة' : 'No sections yet');
    secSel.innerHTML = `<option value="">${placeholder}</option>` + filtered.map(x => {
      const baseLbl = chosenDept ? (ar ? `الشعبة ${x.name}` : `Section ${x.name}`) : x.label;
      const fullLbl = x.stage ? `${baseLbl} (${x.stage})` : baseLbl;
      return `<option value="${x.id}" ${Number(selectedSecId)===x.id?'selected':''}>${esc(fullLbl)}</option>`;
    }).join('');
    if (!inlineDeptOn) {
      btnSec.style.display = filtered.length ? 'inline-flex' : 'none';
      if (chosenDept && filtered.length === 0) {
        setInlineSec(true);
      } else if (filtered.length > 0 && inlineSecOn) {
        setInlineSec(false);
      }
    }
  }
  deptSel.onchange = () => {
    if (inlineDeptOn) return;
    prevDeptVal = deptSel.value;
    syncSections(null);
  };
  secSel.onchange = () => {
    if (inlineDeptOn || !secSel.value) return;
    prevSecVal = secSel.value;
    const picked = secs.find(x => String(x.id) === String(secSel.value));
    if (picked?.department && !deptSel.value) {
      const matched = deptByNorm.get(normName(picked.department))?.name || picked.department;
      if (depts.includes(matched)) {
        deptSel.value = matched;
        prevDeptVal = matched;
      }
    }
  };
  syncSections(s?.section_id || presetSecId || null);
  if (noDepts) setTimeout(() => newDeptIn.focus(), 80);

  document.getElementById('st-form').onsubmit = async e => {
    e.preventDefault();
    const submitBtn = document.getElementById('st-submit-btn');
    const fd = Object.fromEntries(new FormData(e.target));
    fd.new_department = (inlineDeptOn ? (newDeptIn.value || '').trim() : '');
    fd.new_section = (inlineSecOn ? (newSecIn.value || '').trim() : '');
    if (fd.new_department) fd.department = '';
    if (fd.new_section) fd.section_id = '';
    if (submitBtn) submitBtn.disabled = true;
    try {
      await api(s ? `/students/${s.id}` : '/students', { method: s ? 'PUT' : 'POST', body: fd });
      closeModal();
      toast(ar ? 'تم حفظ بيانات الطالب بنجاح.' : 'Student saved.', 'success');
      refreshNavDeptTree();
      if (state.page === 'students') loadStudents(); else loadDepartments();
    } catch (err) {
      if (submitBtn) submitBtn.disabled = false;
      modalError(err.message);
    }
  };
}
let _enrollNfcCtrl = null;
async function enrollNfcUid() {
  const ar = state.lang === 'ar';
  const inp = document.getElementById('nfc-in');
  if ('NDEFReader' in window) {
    try {
      if (_enrollNfcCtrl) { try { _enrollNfcCtrl.abort(); } catch (_) {} }
      _enrollNfcCtrl = new AbortController();
      const ndef = new NDEFReader();
      await ndef.scan({ signal: _enrollNfcCtrl.signal });
      toast(ar ? 'قرّب بطاقة NFC من الهاتف الآن...' : 'Hold NFC card near phone...', 'info');
      ndef.onreading = ev => {
        if (ev.serialNumber && inp) {
          inp.value = ev.serialNumber;
          toast(ar ? 'تمت قراءة معرف بطاقة NFC!' : 'NFC UID captured!', 'success');
          if (_enrollNfcCtrl) { try { _enrollNfcCtrl.abort(); } catch (_) {} _enrollNfcCtrl = null; }
        }
      };
      ndef.onreadingerror = () => {
        toast(ar ? 'هذه البطاقة مشفّرة أو ليست بصيغة NDEF — استخدم بطاقة NTAG213/215 أو قارئ NFC USB.' : 'Card is encrypted / non-NDEF; use an NTAG213/215 tag or USB NFC reader.', 'warning');
      };
      return;
    } catch (_) {}
  }
  if (inp) { inp.focus(); toast(ar ? 'وجّه البطاقة لقارئ NFC أو أدخل المعرف يدويًا.' : 'Tap card on USB NFC reader or type UID.', 'info'); }
}
function showImportReportModal(data) {
  const ar = state.lang === 'ar';
  const dist = data.by_section && Object.keys(data.by_section).length
    ? Object.entries(data.by_section).map(([k, v]) => `<span class="meta-chip">${ar ? 'شعبة' : 'Sec'} ${esc(k)}: <b>${v}</b></span>`).join(' ')
    : '';
  const rows = (data.skipped_rows || []).map(r => `<tr>
    <td class="mono">${esc(r.row)}</td>
    <td>${esc(r.name || '—')}</td>
    <td style="color:var(--amber)">${esc(r.reason || '')}</td>
  </tr>`).join('');
  openModal(ar ? 'تقرير استيراد ملف Excel' : 'Excel Import Report', `
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px">
      <span class="badge b-present" style="font-size:13px;padding:6px 12px">${ar ? `تمت الإضافة: ${data.added}` : `Added: ${data.added}`}</span>
      <span class="badge b-warning" style="font-size:13px;padding:6px 12px">${ar ? `تم التخطي: ${data.skipped}` : `Skipped: ${data.skipped}`}</span>
    </div>
    ${dist ? `<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">${dist}</div>` : ''}
    ${rows ? `<div style="max-height:280px;overflow-y:auto"><table><thead><tr><th>${ar ? 'الصف' : 'Row'}</th><th>${ar ? 'اسم الطالب' : 'Student'}</th><th>${ar ? 'سبب التخطي' : 'Reason'}</th></tr></thead><tbody>${rows}</tbody></table></div>` : ''}
    <div style="display:flex;justify-content:flex-end;margin-top:14px"><button type="button" class="btn btn-primary" onclick="closeModal()">${ar ? 'إغلاق' : 'Close'}</button></div>
  `);
}
async function openImportStudentsModal(defaultDept = '', defaultSecId = null) {
  const ar = state.lang === 'ar';
  const secs = await api('/sections').catch(() => window._sectionsCache || []);
  const depts = [...new Set(secs.map(x => x.department).filter(Boolean))].sort();
  if (defaultDept && !depts.includes(defaultDept)) depts.push(defaultDept);
  openModal(ar ? 'استيراد الطلبة من ملف Excel' : 'Import Students from Excel', `<form id="imp-stu-form">
    <div class="muted" style="margin-bottom:12px;line-height:1.6">
      ${ar
        ? 'يتعرّف النظام تلقائياً على الأعمدة: <b>التسلسل (ت)</b>، <b>اسم الطالب</b>، <b>الجنس (ذكر/أنثى)</b>، <b>الشعبة / رقم الشعبة</b>، <b>القسم</b>، و<b>الرقم الجامعي</b> — حتى لو كانت هناك عناوين فوق الجدول.'
        : 'Automatically detects: <b>Serial (No)</b>, <b>Student Name</b>, <b>Gender</b>, <b>Section</b>, <b>Department</b>, and <b>Student ID</b> — even with title rows above headers.'}
    </div>
    <div class="split-2">
      <div class="field"><label class="field-lbl">${ar ? 'القسم الافتراضي (عند عدم وجوده بالملف)' : 'Default Department'}</label>
        <select id="imp-dept-sel"><option value="">${ar ? 'تلقائي من الملف' : 'From Excel file'}</option>${depts.map(d => `<option value="${esc(d)}" ${d===defaultDept?'selected':''}>${esc(d)}</option>`).join('')}</select>
      </div>
      <div class="field"><label class="field-lbl">${ar ? 'الشعبة الافتراضية (اختياري)' : 'Default Section (optional)'}</label>
        <select id="imp-sec-sel"></select>
      </div>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'ملف Excel (.xlsx) *' : 'Excel File (.xlsx) *'}</label>
      <input id="imp-file-in" type="file" accept=".xlsx" required/>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:14px;flex-wrap:wrap">
      <a class="btn btn-ghost btn-sm" href="/api/students/excel-template" download>${ar ? 'تحميل قالب جاهز' : 'Download Template'}</a>
      <div style="display:flex;gap:8px">
        <button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button>
        <button class="btn btn-primary" type="submit" id="imp-sub-btn">${ar ? 'استيراد الطلبة الآن' : 'Import Now'}</button>
      </div>
    </div>
  </form>`);
  const dSel = document.getElementById('imp-dept-sel'), sSel = document.getElementById('imp-sec-sel');
  function syncImpSecs(pickId = null) {
    const ch = dSel.value;
    const filtered = ch ? secs.filter(x => x.department === ch) : secs;
    sSel.innerHTML = `<option value="">${ar ? 'حسب عمود الشعبة في الملف' : 'Use Excel Section column'}</option>` +
      filtered.map(s => `<option value="${s.id}" ${Number(pickId)===s.id?'selected':''}>${esc(ch ? s.name : s.label)}</option>`).join('');
  }
  dSel.onchange = () => syncImpSecs(null);
  syncImpSecs(defaultSecId);
  document.getElementById('imp-stu-form').onsubmit = async e => {
    e.preventDefault();
    const f = document.getElementById('imp-file-in')?.files?.[0];
    if (!f) { modalError(ar ? 'اختر ملف Excel أولاً.' : 'Select an Excel file.'); return; }
    const btn = document.getElementById('imp-sub-btn');
    if (btn) { btn.disabled = true; btn.textContent = ar ? 'جارٍ الاستيراد...' : 'Importing...'; }
    try {
      const qs = new URLSearchParams();
      if (dSel.value) qs.set('department', dSel.value);
      if (sSel.value) qs.set('section_id', sSel.value);
      const url = '/api/students/import-excel' + (qs.toString() ? '?' + qs.toString() : '');
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'X-VAI-CSRF': '1', 'X-VAI-Study': state.studyMode || 'morning' },
        body: await f.arrayBuffer(),
      });
      const data = await res.json().catch(() => ({}));
      if (res.status === 401) { resetSessionState(); showAuth(); return; }
      if (!res.ok) throw new Error(localizeMsg(data.error || 'Import failed'));
      closeModal();
      const dist = data.by_section && Object.keys(data.by_section).length
        ? Object.entries(data.by_section).map(([k, v]) => `${ar ? 'شعبة' : 'Sec'} ${k}: ${v}`).join(' · ')
        : '';
      toast(ar ? `تم استيراد ${data.added} طالب بنجاح${dist ? ' (' + dist + ')' : ''}${data.skipped ? ' — تم تخطي ' + data.skipped + ' مكرر' : ''}.` : `Imported ${data.added} student(s)${dist ? ' (' + dist + ')' : ''} (${data.skipped} skipped).`, 'success');
      refreshNavDeptTree();
      if (state.page === 'students') loadStudents(); else loadDepartments();
      if (data.skipped_rows && data.skipped_rows.length) {
        showImportReportModal(data);
      }
    } catch (err) {
      modalError(err.message);
      if (btn) { btn.disabled = false; btn.textContent = ar ? 'استيراد الطلبة الآن' : 'Import Now'; }
    }
  };
}
async function importStudentsExcel(input, defaultDept = '', defaultSecId = null) {
  const file = input.files?.[0]; if (!file) return;
  const ar = state.lang === 'ar';
  try {
    const qs = new URLSearchParams();
    const dept = defaultDept || state.selDeptName || '';
    const secId = defaultSecId != null ? defaultSecId : (state.selSecId || null);
    if (dept) qs.set('department', dept);
    if (secId) qs.set('section_id', String(secId));
    const url = '/api/students/import-excel' + (qs.toString() ? '?' + qs.toString() : '');
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'X-VAI-CSRF': '1', 'X-VAI-Study': state.studyMode || 'morning' },
      body: await file.arrayBuffer(),
    });
    const data = await res.json().catch(() => ({}));
    if (res.status === 401) { resetSessionState(); showAuth(); return; }
    if (!res.ok) throw new Error(localizeMsg(data.error || 'Import failed'));
    toast(ar ? `تم استيراد ${data.added} طالب بنجاح (${data.skipped} مكرر).` : `Imported ${data.added} student(s) (${data.skipped} skipped).`, 'success');
    refreshNavDeptTree();
    if (state.page === 'students') loadStudents(); else loadDepartments();
    if (data.skipped_rows && data.skipped_rows.length) {
      showImportReportModal(data);
    }
  } catch (err) { toast(err.message, 'error'); }
  input.value = '';
}
async function delStudent(id) {
  if (!(await vaiConfirm(state.lang==='ar'?'هل أنت متأكد من حذف هذا الطالب وسجلاته؟':'Delete this student and their records?'))) return;
  try { await api(`/students/${id}`, { method: 'DELETE' }); toast('Student removed.', 'warning'); refreshNavDeptTree(); if (state.page === 'students') loadStudents(); else loadDepartments(); }
  catch (e) { toast(e.message, 'error'); }
}
function buildLuxuryCardFaces(d, s, ar) {
  const lbl = ar
    ? { title: 'بطاقة حضور المحاضرات', name: 'اسم الطالب', id: 'الرقم الجامعي', dept: 'القسم', sec: 'الشعبة',
        backTitle: 'تنويه وتعليمات الاستخدام',
        note: 'هذه البطاقة مخصصة لتسجيل حضور المحاضرات فقط ولا تُعد هوية جامعية رسمية.',
        tip1: 'وجّه رمز QR على الوجه الأمامي لكاميرا أو قارئ المحاضرة لتسجيل الحضور.',
        tip2: 'يمكن استخدام نفس الرمز للدخول إلى بوابة الطالب لمتابعة الحضور والغياب.' }
    : { title: 'Lecture Attendance Card', name: 'Student Name', id: 'Student ID', dept: 'Department', sec: 'Section',
        backTitle: 'Notice & Usage Guidelines',
        note: 'This card is strictly for lecture attendance recording only and is not an official university ID.',
        tip1: 'Present the front QR code to the lecture scanner to record attendance.',
        tip2: 'Use the same QR code to sign in to the VAI Student Portal.' };
  const dir = ar ? 'rtl' : 'ltr';
  const topOrg = d.university_name || d.college_name || 'VAI';
  const subOrg = (d.university_name && d.college_name) ? d.college_name : '';
  const front = `<div class="vai-card-face vai-card-front" dir="${dir}">
    <div class="vai-card-guilloche" aria-hidden="true"></div>
    <div class="vai-card-head">
      <div style="min-width:0">
        <div style="font-size:13.5px;font-weight:800;color:#f8fafc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(topOrg)}</div>
        <div style="display:flex;align-items:center;gap:6px;margin-top:4px;flex-wrap:wrap">
          ${subOrg ? `<span style="font-size:11px;color:#cbd5e1">${esc(subOrg)}</span><span style="color:#64748b">·</span>` : ''}
          <span class="vai-card-seal">${lbl.title}</span>
        </div>
      </div>
      <div style="flex-shrink:0;display:flex;flex-direction:column;align-items:center;gap:2px">${vaiLogoSVG(25)}</div>
    </div>
    <div style="padding:16px 18px 18px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex:1">
      <div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:10px">
        <div>
          <div style="font-size:10px;color:#94a3b8;font-weight:600">${lbl.name}</div>
          <div style="font-size:17.5px;font-weight:800;color:#ffffff;margin-top:2px;line-height:1.25;text-shadow:0 1px 10px rgba(2,6,23,0.45)">${esc(s.full_name)}</div>
        </div>
        <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end">
          <div>
            <div style="font-size:10px;color:#94a3b8;font-weight:600">${lbl.id}</div>
            <div class="vai-card-id-chip">${esc(s.student_number)}</div>
          </div>
          <div>
            <div style="font-size:10px;color:#94a3b8;font-weight:600">${lbl.sec}</div>
            <div style="font-size:13.5px;font-weight:700;color:#e2e8f0;margin-top:3px">${esc(s.section)}</div>
          </div>
        </div>
        <div>
          <div style="font-size:10px;color:#94a3b8;font-weight:600">${lbl.dept}</div>
          <div style="font-size:12.5px;font-weight:600;color:#e2e8f0;margin-top:1px">${esc(s.department)}${s.stage ? ` · ${esc(s.stage)}` : ''}</div>
        </div>
      </div>
      <div style="flex-shrink:0;display:flex;flex-direction:column;align-items:center;gap:5px">
        <div class="vai-card-qr-frame">${d.qr_svg}</div>
        <span style="font-size:9px;font-weight:700;color:#7dd3fc;opacity:0.85;letter-spacing:0.6px;font-family:var(--mono)">VAI · PASS</span>
      </div>
    </div>
  </div>`;
  const back = `<div class="vai-card-face vai-card-back" dir="${dir}">
    <div class="vai-card-guilloche" aria-hidden="true"></div>
    <div class="vai-card-head" style="padding:12px 18px 9px">
      <div style="font-size:12px;font-weight:700;color:#7dd3fc">${lbl.backTitle}</div>
      <div>${vaiLogoSVG(20)}</div>
    </div>
    <div class="vai-card-stripe" aria-hidden="true"></div>
    <div style="padding:12px 18px;display:flex;flex-direction:column;gap:10px;flex:1;justify-content:center">
      <div style="padding:10px 12px;border-radius:11px;background:rgba(251,191,36,0.12);border:1px solid rgba(251,191,36,0.36);color:#fde68a;font-size:11.5px;font-weight:700;text-align:center;line-height:1.55">${lbl.note}</div>
      <div style="font-size:11px;color:#e2e8f0;line-height:1.65;display:flex;flex-direction:column;gap:4px">
        <div>• ${lbl.tip1}</div>
        <div>• ${lbl.tip2}</div>
      </div>
    </div>
    <div style="padding:8px 18px;background:rgba(15,23,42,0.58);border-top:1px solid rgba(186,230,253,0.14);display:flex;align-items:center;justify-content:space-between;font-size:10px;color:#94a3b8">
      <span>VAI — Verified Attendance Intelligence</span>
      <span style="font-family:var(--mono);color:#7dd3fc">${esc(s.student_number)}</span>
    </div>
  </div>`;
  return { front, back, lbl };
}

function buildPrintableCR80Pair(d, s, ar) {
  const lbl = ar
    ? { title: 'بطاقة حضور المحاضرات', name: 'اسم الطالب', id: 'الرقم الجامعي', dept: 'القسم', sec: 'الشعبة',
        backTitle: 'تنويه وتعليمات الاستخدام',
        note: 'هذه البطاقة مخصصة لتسجيل حضور المحاضرات فقط ولا تُعد هوية جامعية رسمية.',
        tip1: 'وجّه رمز QR على الوجه الأمامي لكاميرا أو قارئ المحاضرة لتسجيل الحضور.',
        tip2: 'يمكن استخدام نفس الرمز للدخول إلى بوابة الطالب لمتابعة الحضور والغياب.' }
    : { title: 'Lecture Attendance Card', name: 'Student Name', id: 'Student ID', dept: 'Department', sec: 'Section',
        backTitle: 'Notice & Usage Guidelines',
        note: 'This card is strictly for lecture attendance recording only and is not an official university ID.',
        tip1: 'Present the front QR code to the lecture scanner to record attendance.',
        tip2: 'Use the same QR code to sign in to the VAI Student Portal.' };
  const dir = ar ? 'rtl' : 'ltr';
  const topOrg = d.university_name || d.college_name || 'VAI';
  const subOrg = (d.university_name && d.college_name) ? d.college_name : '';
  const front = `<div class="cr80-face cr80-front" dir="${dir}">
    <div class="cr80-top">
      <div class="cr80-brand">
        <div class="cr80-uni">${esc(topOrg)}</div>
        <div class="cr80-sub">${subOrg ? `<span>${esc(subOrg)}</span> · ` : ''}<span class="cr80-pill">${lbl.title}</span></div>
      </div>
      <div class="cr80-logo">${vaiLogoSVG(17)}</div>
    </div>
    <div class="cr80-body">
      <div class="cr80-info">
        <div class="cr80-fld"><div class="cr80-k">${lbl.name}</div><div class="cr80-name">${esc(s.full_name)}</div></div>
        <div class="cr80-row2">
          <div class="cr80-fld"><div class="cr80-k">${lbl.id}</div><div class="cr80-id">${esc(s.student_number)}</div></div>
          <div class="cr80-fld"><div class="cr80-k">${lbl.sec}</div><div class="cr80-v">${esc(s.section)}</div></div>
        </div>
        <div class="cr80-fld"><div class="cr80-k">${lbl.dept}</div><div class="cr80-v">${esc(s.department)}${s.stage ? ` · ${esc(s.stage)}` : ''}</div></div>
      </div>
      <div class="cr80-qr">${d.qr_svg}</div>
    </div>
  </div>`;
  const back = `<div class="cr80-face cr80-back" dir="${dir}">
    <div class="cr80-btop"><span class="cr80-btitle">${lbl.backTitle}</span>${vaiLogoSVG(15)}</div>
    <div class="cr80-bbody">
      <div class="cr80-note">${lbl.note}</div>
      <div class="cr80-tips"><div>• ${lbl.tip1}</div><div>• ${lbl.tip2}</div></div>
    </div>
    <div class="cr80-bfoot"><span>VAI — Verified Attendance Intelligence</span><span class="cr80-mono">${esc(s.student_number)}</span></div>
  </div>`;
  return `<div class="cr80-pair">${front}<div class="cr80-fold"></div>${back}</div>`;
}

function buildCR80PrintDocument(title, pairsList, ar, fileName) {
  // Exact ISO/IEC 7810 ID-1 (CR80 — Iraqi National ID standard): 85.6mm x 54mm per face.
  // 4 foldable double-sided cards per A4 page with zero clipping and clean page breaks.
  const pages = [];
  for (let i = 0; i < pairsList.length; i += 4) {
    pages.push(`<div class="a4-sheet">${pairsList.slice(i, i + 4).join('')}</div>`);
  }
  const safeFile = String(fileName || 'VAI-Cards-CR80.html').replace(/[\\/:*?"<>|]/g, '_');
  return `<!DOCTYPE html><html dir="${ar?'rtl':'ltr'}"><head><meta charset="UTF-8"><title>${esc(title)}</title>
    <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;600;700;800&display=swap" rel="stylesheet"/>
    <style>
      *{-webkit-print-color-adjust:exact;print-color-adjust:exact;box-sizing:border-box;margin:0;padding:0}
      body{font-family:"Tajawal","Segoe UI",sans-serif;background:#e2e8f0;color:#0f172a;padding:14px 0 32px}
      .bar{position:sticky;top:10px;z-index:20;max-width:210mm;margin:0 auto 14px;background:#0f172a;color:#f8fafc;padding:10px 16px;border-radius:12px;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;box-shadow:0 10px 26px rgba(0,0,0,0.22)}
      .bar-t{font-size:13px;font-weight:700}.bar-s{font-size:11px;color:#94a3b8}
      .bar-acts{display:flex;gap:8px;flex-wrap:wrap}
      .pbtn{border:none;border-radius:9px;padding:7px 14px;font-family:inherit;font-size:12.5px;font-weight:700;cursor:pointer}
      .pbtn-pri{background:linear-gradient(135deg,#38bdf8,#a78bfa);color:#fff}
      .pbtn-sec{background:rgba(52,211,153,0.18);color:#34d399;border:1px solid rgba(52,211,153,0.4)}
      .a4-sheet{width:210mm;min-height:297mm;margin:0 auto 14px;padding:10mm 12mm;background:#ffffff;box-shadow:0 8px 28px rgba(15,23,42,0.14);display:flex;flex-direction:column;align-items:center;gap:6mm;page-break-after:always}
      .a4-sheet:last-child{page-break-after:auto}
      .cr80-pair{display:flex;align-items:center;justify-content:center;padding:2.5mm;border:0.35mm dashed #94a3b8;border-radius:3mm;page-break-inside:avoid;break-inside:avoid}
      .cr80-fold{width:0;height:54mm;border-inline-start:0.4mm dashed #64748b;margin:0 2.5mm}
      .cr80-face{position:relative;width:85.6mm;height:54mm;border-radius:3.2mm;overflow:hidden;display:flex;flex-direction:column;justify-content:space-between;
        background:radial-gradient(circle at 88% 14%,rgba(56,189,248,0.18),transparent 44%),radial-gradient(circle at 12% 88%,rgba(167,139,250,0.16),transparent 46%),linear-gradient(135deg,#070d19 0%,#0f1c34 55%,#171636 100%);
        color:#f8fafc;border:0.35mm solid #38bdf8}
      .cr80-face::before{content:"";position:absolute;top:0;left:0;right:0;height:0.8mm;background:linear-gradient(90deg,#38bdf8,#a78bfa,#34d399)}
      .cr80-top{padding:2.4mm 3.4mm 1.8mm;background:rgba(15,23,42,0.48);border-bottom:0.25mm solid rgba(226,232,240,0.12);display:flex;align-items:center;justify-content:space-between;gap:2mm}
      .cr80-brand{min-width:0}.cr80-uni{font-size:8.2pt;font-weight:800;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
      .cr80-sub{font-size:6.6pt;color:#94a3b8;margin-top:0.5mm;display:flex;align-items:center;gap:1.2mm;flex-wrap:wrap}
      .cr80-pill{color:#38bdf8;font-weight:700}
      .cr80-logo{flex-shrink:0}
      .cr80-body{flex:1;padding:2.4mm 3.4mm 2.8mm;display:flex;align-items:center;justify-content:space-between;gap:3mm}
      .cr80-info{flex:1;min-width:0;display:flex;flex-direction:column;gap:1.7mm}
      .cr80-row2{display:flex;gap:3.5mm;align-items:flex-start}
      .cr80-k{font-size:6pt;color:#94a3b8;font-weight:600;line-height:1.1}
      .cr80-name{font-size:9.8pt;font-weight:800;color:#fff;line-height:1.2;margin-top:0.4mm;word-break:break-word}
      .cr80-id{display:inline-block;font-size:7.6pt;font-weight:700;color:#38bdf8;background:rgba(56,189,248,0.14);border:0.25mm solid rgba(56,189,248,0.35);padding:0.4mm 1.8mm;border-radius:1.4mm;margin-top:0.5mm;font-family:monospace}
      .cr80-v{font-size:7.5pt;font-weight:700;color:#e2e8f0;margin-top:0.4mm;line-height:1.2}
      .cr80-qr{width:25mm;height:25mm;flex-shrink:0;background:#fff;padding:1.1mm;border-radius:2.2mm;border:0.45mm solid rgba(56,189,248,0.6)}
      .cr80-qr svg{width:100%;height:100%;display:block}
      .cr80-btop{padding:2.2mm 3.4mm 1.6mm;border-bottom:0.25mm solid rgba(226,232,240,0.1);display:flex;align-items:center;justify-content:space-between}
      .cr80-btitle{font-size:7.6pt;font-weight:700;color:#38bdf8}
      .cr80-bbody{flex:1;padding:2.2mm 3.4mm;display:flex;flex-direction:column;justify-content:center;gap:2mm}
      .cr80-note{padding:1.8mm 2.4mm;border-radius:2mm;background:rgba(251,191,36,0.12);border:0.25mm solid rgba(251,191,36,0.38);color:#fde68a;font-size:7.2pt;font-weight:700;text-align:center;line-height:1.45}
      .cr80-tips{font-size:6.6pt;color:#cbd5e1;line-height:1.45;display:flex;flex-direction:column;gap:0.8mm}
      .cr80-bfoot{padding:1.6mm 3.4mm;background:rgba(15,23,42,0.55);border-top:0.25mm solid rgba(226,232,240,0.1);display:flex;justify-content:space-between;font-size:6pt;color:#94a3b8}
      .cr80-mono{font-family:monospace;color:#38bdf8}
      @page{size:A4 portrait;margin:0}
      @media print{body{background:#fff;padding:0}.bar{display:none!important}.a4-sheet{margin:0;box-shadow:none}}
    </style></head>
    <body>
      <div class="bar">
        <div>
          <div class="bar-t">${esc(title)} (${pairsList.length} ${ar ? 'بطاقة' : 'card(s)'})</div>
          <div class="bar-s">${ar ? 'المقاس القياسي للبطاقات (CR80 — 85.6 × 54 ملم) · 4 بطاقات بكل صفحة A4' : 'Standard CR80 Card Size (85.6 × 54 mm) · 4 double-sided cards per A4 page'}</div>
        </div>
        <div class="bar-acts">
          <button class="pbtn pbtn-pri" onclick="window.print()">${ar ? 'حفظ كملف PDF / طباعة' : 'Save as PDF / Print'}</button>
          <button class="pbtn pbtn-sec" onclick="shareCardsFile()">${ar ? 'مشاركة ملف البطاقات' : 'Share Cards File'}</button>
        </div>
      </div>
      ${pages.join('')}
      <script>
        async function shareCardsFile(){
          try{
            const fname = ${JSON.stringify(safeFile).replace(/</g, '\\u003c')};
            const docTitle = ${JSON.stringify(String(title || 'VAI Cards')).replace(/</g, '\\u003c')};
            const blob = new Blob([document.documentElement.outerHTML], {type:'text/html;charset=utf-8'});
            const file = new File([blob], fname, {type:'text/html'});
            if(navigator.canShare && navigator.canShare({files:[file]})){
              await navigator.share({title: docTitle, files:[file]});
              return;
            }
            const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=fname; a.click();
          }catch(e){}
        }
      <\/script>
    </body></html>`;
}

function openPrintOrDownload(html, filename, preOpenedWin = null) {
  const w = preOpenedWin || window.open('', '_blank', 'width=980,height=820');
  if (w && !w.closed) {
    w.document.open();
    w.document.write(html);
    w.document.close();
    return;
  }
  const blob = new Blob([html], { type: 'text/html;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename || 'VAI-Cards.html';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  toast(state.lang === 'ar' ? 'تم تحميل ملف البطاقات للطباعة (المتصفح منع النافذة المنبثقة).' : 'Cards file downloaded (popup was blocked).', 'info');
}

async function viewIdCard(id) {
  const d = await api(`/students/${id}/id-card`), s = d.student;
  const ar = state.lang === 'ar';
  const { front, back, lbl } = buildLuxuryCardFaces(d, s, ar);
  window._lastCardPrint = { d, s, ar, title: `${s.full_name} — ${lbl.title}` };
  const cardHTML = `
    <div style="text-align:center;margin-bottom:10px" class="muted">${ar ? 'اضغط على البطاقة لقلبها ومعاينة الوجهين · القياس الموحّد (85.6 × 54 ملم)' : 'Click to flip · Standard CR80 (85.6 × 54 mm)'}</div>
    <div class="vai-card-scene" oncontextmenu="return false" onclick="document.getElementById('vai-card-3d')?.classList.toggle('flipped')">
      <div id="vai-card-3d" class="vai-card-3d">${front}${back}</div>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:16px;flex-wrap:wrap">
      <button class="btn" onclick="document.getElementById('vai-card-3d')?.classList.toggle('flipped')">${ar ? 'قلب البطاقة (أمامي / خلفي)' : 'Flip Card'}</button>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn btn-primary" onclick="printIdCard()">${ar ? 'طباعة / PDF (CR80)' : 'Print / PDF (CR80)'}</button>
      </div>
    </div>`;
  openModal(`${s.full_name} — ${lbl.title}`, cardHTML, { wide: true });
}
function printIdCard() {
  const p = window._lastCardPrint; if (!p) return;
  const pair = buildPrintableCR80Pair(p.d, p.s, p.ar);
  const fname = `VAI-${p.s.student_number}-CR80.html`;
  const html = buildCR80PrintDocument(p.title, [pair], p.ar, fname);
  openPrintOrDownload(html, fname);
}
async function viewProfile(id) {
  const ar = state.lang === 'ar';
  const d = await api(`/students/${id}/profile`), s = d.student, st = d.stats;
  openModal(`${s.full_name} — ${ar ? 'ملف الطالب' : 'Student Profile'}`, `
    <div class="split-2" style="margin-bottom:14px">
      <div class="muted">${ar ? 'الرقم الجامعي:' : 'Student ID:'} <b style="color:var(--text)">${esc(s.student_number)}</b></div>
      <div class="muted">${ar ? 'القسم:' : 'Department:'} <b style="color:var(--text)">${esc(s.department)}</b></div>
      <div class="muted">${ar ? 'الشعبة:' : 'Section:'} <b style="color:var(--text)">${esc(s.section)}${s.stage ? ` · ${esc(s.stage)}` : ''}</b></div>
      ${s.gender ? `<div class="muted">${ar ? 'الجنس:' : 'Gender:'} <b style="color:var(--text)">${esc(s.gender)}</b></div>` : ''}
      <div class="muted">${ar ? 'بطاقة NFC:' : 'NFC Card:'} <b style="color:var(--text)">${esc(s.nfc_uid || (ar ? 'غير مرتبطة' : 'Not linked'))}</b></div>
    </div>
    <div class="kpi-grid cols-4" style="margin-bottom:14px">
      <div class="glass" style="padding:10px 12px"><div class="kpi-label">${ar ? 'النسبة' : 'Rate'}</div><div style="font-size:20px;font-weight:700;color:var(--cyan)">${st.rate ?? '—'}%</div></div>
      <div class="glass" style="padding:10px 12px"><div class="kpi-label">${ar ? 'حاضر' : 'Present'}</div><div style="font-size:20px;font-weight:700;color:var(--emerald)">${st.present}</div></div>
      <div class="glass" style="padding:10px 12px"><div class="kpi-label">${ar ? 'متأخر' : 'Late'}</div><div style="font-size:20px;font-weight:700;color:var(--amber)">${st.late}</div></div>
      <div class="glass" style="padding:10px 12px"><div class="kpi-label">${ar ? 'غائب' : 'Absent'}</div><div style="font-size:20px;font-weight:700;color:var(--danger)">${st.absent}</div></div>
    </div>
    <div class="section-title" style="margin-bottom:6px">${ar ? 'الحضور الشهري' : 'Monthly Attendance'}</div>
    <div style="height:170px">${barChartSVG(d.monthly, 'var(--cyan)', 'var(--violet)')}</div>
    <div class="vai-dev-modal-wrap">${devCreditHTML()}</div>`, { wide: true });
}

/* ---------- Subjects ---------- */
async function loadSubjects() {
  const el = document.getElementById('page-subjects'), can = hasPerm('manage_subjects');
  const ar = state.lang === 'ar';
  const [rows, secs] = await Promise.all([api('/subjects'), api('/sections').catch(() => [])]);
  window._subjectsCache = rows; window._sectionsCache = secs;
  el.innerHTML = `<div class="page-header"><div><div class="page-title">Subjects</div></div>
    ${can ? `<button class="btn btn-primary" onclick="editSubject()">Add Subject</button>` : ''}</div>
    ${rows.length ? `<div class="card-grid">
      ${rows.map(s => `<div class="glass glass-hover entity-card">
        <div class="entity-card-head">
          <div class="entity-card-title">${esc(s.name)}</div>
          <span class="code-pill">${esc(s.code)}</span>
        </div>
        <div class="record-meta" style="flex-direction:column;align-items:flex-start;gap:6px">
          <span class="meta-chip">${icon('user', 14)} ${ar ? 'الأستاذ:' : 'Instructor:'} <b style="color:var(--text)">${esc(s.instructor || (ar ? 'غير محدد' : 'Unassigned'))}</b></span>
          <span class="meta-chip">${icon('sections', 14)} ${ar ? 'الشعب:' : 'Sections:'} <span>${esc(s.sections || (ar ? 'غير مرتبطة' : 'None'))}</span></span>
        </div>
        <div class="entity-card-foot">
          <span class="record-stat">${icon('lectures', 13)} ${s.lectures} ${ar ? 'محاضرة' : 'lec.'}</span>
          ${can ? `<div style="display:flex;gap:6px;flex-wrap:wrap"><button type="button" class="btn btn-ghost btn-sm" onclick="editSubject(${s.id})">${ar ? 'تعديل' : 'Edit'}</button><button type="button" class="btn btn-danger btn-sm" onclick="delSubject(${s.id})">${ar ? 'حذف' : 'Delete'}</button></div>` : ''}
        </div>
      </div>`).join('')}
    </div>` : `<div class="glass empty-state">${icon('subjects', 38)}<div class="section-title">No Subjects Yet</div><div class="muted">Create your first academic subject.</div>${can ? `<button class="btn btn-primary" onclick="editSubject()">Add Subject</button>` : ''}</div>`}`;
}
async function editSubject(id = null) {
  const ar = state.lang === 'ar';
  const s = id ? (window._subjectsCache || []).find(x => x.id === id) : null;
  const [secs, instrs] = await Promise.all([
    window._sectionsCache?.length ? Promise.resolve(window._sectionsCache) : api('/sections').catch(() => []),
    api('/instructors').catch(() => []),
  ]);
  window._sectionsCache = secs;
  openModal(s ? (ar ? 'تعديل مادة' : 'Edit Subject') : (ar ? 'إضافة مادة' : 'Add Subject'), `<form id="sub-form">
    <div class="field"><label class="field-lbl">Subject Code *</label><input name="code" required value="${esc(s?.code || '')}" placeholder="e.g. CS301"/></div>
    <div class="field"><label class="field-lbl">Subject Name *</label><input name="name" required value="${esc(s?.name || '')}" placeholder="e.g. Software Engineering"/></div>
    ${instrs.length ? `<div class="field"><label class="field-lbl">${ar ? 'حساب الأستاذ (اختياري)' : 'Instructor Account (optional)'}</label>
      <select name="instructor_user_id" onchange="const opt=this.selectedOptions[0];const inp=this.form.instructor_name;if(opt?.dataset?.name && !inp.value.trim())inp.value=opt.dataset.name">
        <option value="">${ar ? '— بدون ربط بحساب —' : '— Unassigned —'}</option>
        ${instrs.map(u => `<option value="${u.id}" data-name="${esc(u.name)}" ${Number(s?.instructor_user_id)===u.id?'selected':''}>${esc(u.name)} (@${esc(u.username)})</option>`).join('')}
      </select>
    </div>` : ''}
    <div class="field"><label class="field-lbl">Instructor Name</label><input name="instructor_name" value="${esc(s?.instructor_name || '')}"/></div>
    <div class="field"><label class="field-lbl">Assigned Sections</label><div class="check-list">${secs.map(x => `<label class="check-row"><input type="checkbox" name="sec" value="${x.id}" ${(s?.section_ids||[]).includes(x.id)?'checked':''}/>${esc(x.label)}</label>`).join('') || `<span class="muted">${ar ? 'أضف شعباً أولاً' : 'Create sections first'}</span>`}</div></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button><button class="btn btn-primary" type="submit">Save Subject</button></div>
  </form>`);
  document.getElementById('sub-form').onsubmit = async e => {
    e.preventDefault(); const f = e.target;
    const section_ids = [...f.querySelectorAll('input[name=sec]:checked')].map(c => Number(c.value));
    const instructor_user_id = f.instructor_user_id ? (Number(f.instructor_user_id.value) || null) : (s?.instructor_user_id || null);
    try { await api(s ? `/subjects/${s.id}` : '/subjects', { method: s ? 'PUT' : 'POST', body: { code: f.code.value, name: f.name.value, instructor_name: f.instructor_name.value, instructor_user_id, section_ids } }); closeModal(); toast('Subject saved.', 'success'); loadSubjects(); }
    catch (err) { modalError(err.message); }
  };
}
async function delSubject(id) { if (!(await vaiConfirm(state.lang==='ar'?'هل أنت متأكد من حذف هذه المادة الدراسية؟':'Delete this subject?'))) return; try { await api(`/subjects/${id}`, { method: 'DELETE' }); toast('Subject deleted.', 'warning'); loadSubjects(); } catch (e) { toast(e.message, 'error'); } }

/* ---------- Sections ---------- */
async function editSection(id = null, presetDept = '') {
  const s = id ? (window._sectionsCache || []).find(x => x.id === id) : null;
  const subs = window._subjectsCache?.length ? window._subjectsCache : await api('/subjects').catch(() => []);
  window._subjectsCache = subs;
  const ar = state.lang === 'ar';
  openModal(s ? (ar ? 'تعديل شعبة' : 'Edit Section') : (ar ? 'إضافة شعبة' : 'Add Section'), `<form id="sec-form">
    <div class="split-2">
      <div class="field"><label class="field-lbl">Section Name or Number *</label><input name="name" required value="${esc(s?.name || '')}" placeholder="e.g. 1, 2, A, or Section A"/></div>
      <div class="field"><label class="field-lbl">${ar ? 'المرحلة الدراسية' : 'Academic Stage'}</label>
        <select name="stage"><option value="">${ar ? 'غير محدد' : 'Unset'}</option>${STAGES_AR.map(st => `<option value="${esc(st)}" ${s?.stage===st?'selected':''}>${esc(st)}</option>`).join('')}</select>
      </div>
    </div>
    <div class="field"><label class="field-lbl">Department *</label><input name="department" required value="${esc(s?.department || presetDept || '')}" placeholder="e.g. Computer Science"/></div>
    <div class="field"><label class="field-lbl">Linked Subjects</label><div class="check-list">${subs.map(x => `<label class="check-row"><input type="checkbox" name="sub" value="${x.id}" ${(s?.subject_ids||[]).includes(x.id)?'checked':''}/>${esc(x.label)}</label>`).join('') || `<span class="muted">${ar ? 'لا توجد مواد دراسية بعد' : 'No subjects yet'}</span>`}</div></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button><button class="btn btn-primary" type="submit">Save Section</button></div>
  </form>`);
  document.getElementById('sec-form').onsubmit = async e => {
    e.preventDefault(); const f = e.target;
    const subject_ids = [...f.querySelectorAll('input[name=sub]:checked')].map(c => Number(c.value));
    try { await api(s ? `/sections/${s.id}` : '/sections', { method: s ? 'PUT' : 'POST', body: { name: f.name.value, department: f.department.value, stage: f.stage.value, subject_ids } }); closeModal(); toast('Section saved.', 'success'); refreshNavDeptTree(); loadDepartments(); }
    catch (err) { modalError(err.message); }
  };
}
async function delSection(id) { if (!(await vaiConfirm(state.lang==='ar'?'هل أنت متأكد من حذف هذه الشعبة؟':'Delete this section?'))) return; try { await api(`/sections/${id}`, { method: 'DELETE' }); toast('Section deleted.', 'warning'); refreshNavDeptTree(); loadDepartments(); } catch (e) { toast(e.message, 'error'); } }
async function printSectionCards(secId) {
  const preWin = window.open('', '_blank', 'width=980,height=820');
  try {
    const d = await api(`/sections/${secId}/id-cards`);
    if (!d.cards.length) {
      if (preWin && !preWin.closed) preWin.close();
      toast(state.lang === 'ar' ? 'لا يوجد طلبة نشطون في هذه الشعبة.' : 'No active students in this section.', 'warning');
      return;
    }
    const ar = state.lang === 'ar';
    const pairs = d.cards.map(c => buildPrintableCR80Pair({ ...d, qr_svg: c.qr_svg }, c.student, ar));
    const title = `${d.department ? d.department + ' · ' : ''}${d.section} — ${ar ? 'بطاقات حضور المحاضرات' : 'Lecture Attendance Cards'}`;
    const fname = `VAI-${d.section}-Cards-CR80.html`;
    const html = buildCR80PrintDocument(title, pairs, ar, fname);
    openPrintOrDownload(html, fname, preWin);
  } catch (err) {
    if (preWin && !preWin.closed) preWin.close();
    toast(err.message, 'error');
  }
}

/* ---------- Lectures ---------- */
async function loadLectures() {
  const el = document.getElementById('page-lectures');
  const ar = state.lang === 'ar';
  const can = hasAny('manage_lectures','manage_assigned_lectures'), canRec = hasPerm('record_attendance');
  const [rows, subs, secs] = await Promise.all([api('/lectures'), api('/subjects').catch(()=>[]), api('/sections').catch(()=>[])]);
  window._lecturesCache = rows; window._subjectsCache = subs; window._sectionsCache = secs;
  el.innerHTML = `<div class="page-header"><div><div class="page-title">Lectures</div></div>
    ${can ? `<button class="btn btn-primary" onclick="editLecture()">Create Lecture</button>` : ''}</div>
    ${rows.length ? `<div class="record-list" role="list">
      ${rows.map(l => `<div class="glass record-row st-${esc(l.status)}" role="listitem">
        <div class="record-lead">
          <span class="code-pill">${esc(l.subject_code)}</span>
          <div class="record-main">
            <div class="record-title-row">
              <span class="record-title">${esc(l.subject)}</span>
              <span class="badge b-${esc(l.status)}">${esc(ar ? (AR_DICT[l.status] || l.status) : l.status)}</span>
            </div>
            <div class="record-meta">
              <span class="meta-chip">${icon('sections', 13)} <b style="color:var(--text-2)">${esc(l.section)}</b>${l.department ? ` · ${esc(l.department)}` : ''}</span>
              <span class="meta-chip">${icon('calendar', 13)} <span class="mono">${esc(l.date)}</span></span>
              <span class="meta-chip">${icon('clock', 13)} <span class="mono">${esc(String(l.start_time||'').slice(0,5))}–${esc(String(l.end_time||'').slice(0,5))}</span></span>
              ${l.room && l.room !== '—' ? `<span class="meta-chip">${icon('pin', 13)} ${esc(l.room)}</span>` : ''}
            </div>
          </div>
        </div>
        <div class="record-aside">
          <span class="record-stat" title="${ar ? 'الحاضرون من إجمالي الشعبة' : 'Attended / Enrolled'}">${icon('students', 13)} ${l.attended}/${l.enrolled}</span>
          <div class="record-actions">
            ${canRec && l.status==='scheduled' ? `<button type="button" class="btn btn-emerald btn-sm" onclick="startLecture(${l.id})">${ar ? 'بدء' : 'Start'}</button>` : ''}
            ${canRec && l.status==='active' ? `<button type="button" class="btn btn-primary btn-sm" onclick="openScannerFor(${l.id})">${ar ? 'الماسح' : 'Scanner'}</button><button type="button" class="btn btn-ghost btn-sm" onclick="closeLecture(${l.id})">${ar ? 'إنهاء' : 'Close'}</button>` : ''}
            <a class="btn btn-ghost btn-sm" href="/api/lectures/${l.id}/print" target="_blank">${ar ? 'طباعة / PDF' : 'Print / PDF'}</a>
            <a class="btn btn-ghost btn-sm" href="/api/lectures/${l.id}/excel" download>${icon('download', 13)} ${ar ? 'إكسل' : 'Excel'}</a>
            ${can ? `<button type="button" class="btn btn-danger btn-sm" onclick="delLecture(${l.id})">${ar ? 'حذف' : 'Delete'}</button>` : ''}
          </div>
        </div>
      </div>`).join('')}
    </div>` : `<div class="glass empty-state">${icon('lectures', 38)}<div class="section-title">No Lectures Scheduled</div><div class="muted">Create a lecture and start its session to launch VAI Scanner.</div>${can ? `<button class="btn btn-primary" onclick="editLecture()">Create Lecture</button>` : ''}</div>`}`;
}
function editLecture() {
  const subs = window._subjectsCache || [], secs = window._sectionsCache || [];
  const depts = [...new Set(secs.map(x => x.department).filter(Boolean))].sort();
  const today = _localDateISO(0);
  const ar = state.lang === 'ar';
  const noSubs = !subs.length;
  openModal('Create Lecture', `<form id="lec-form">
    <div class="field"><label class="field-lbl">Subject *</label><select name="subject_id" required ${noSubs ? 'disabled' : ''}>${noSubs ? `<option value="">${ar ? 'لا توجد مواد مرتبطة بحسابك بعد' : 'No assigned subjects'}</option>` : subs.map(s => `<option value="${s.id}">${esc(s.label)}</option>`).join('')}</select></div>
    <div class="split-2">
      <div class="field"><label class="field-lbl">Department</label><select id="lec-dept-sel"><option value="">${ar ? 'كل الأقسام' : 'All Departments'}</option>${depts.map(d => `<option value="${esc(d)}">${esc(d)}</option>`).join('')}</select></div>
      <div class="field"><label class="field-lbl">Section *</label><select id="lec-sec-sel" name="section_id" required></select></div>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'الوقت' : 'Schedule Time'}</label>
      <select id="lec-time-mode" name="time_mode">
        <option value="instant" selected>${ar ? 'فوري (منذ الآن) / تجاهل تحديد الساعة' : 'Immediate (From Now) / Ignore Time'}</option>
        <option value="custom">${ar ? 'تحديد التاريخ والساعة يدويًا' : 'Custom Date & Time'}</option>
      </select>
    </div>
    <div id="lec-custom-time" style="display:none">
      <div class="field"><label class="field-lbl">Date *</label><input id="lec-date-in" name="date" type="date" value="${today}"/></div>
      <div class="split-2"><div class="field"><label class="field-lbl">Start *</label><input id="lec-start-in" name="start_time" type="time" value="09:00"/></div>
        <div class="field"><label class="field-lbl">End *</label><input id="lec-end-in" name="end_time" type="time" value="10:30"/></div></div>
    </div>
    <div class="field"><label class="field-lbl">Room</label><input name="room" placeholder="e.g. Hall B-204"/></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button><button class="btn btn-primary" type="submit" ${noSubs ? 'disabled' : ''}>Save Lecture</button></div>
  </form>`);
  const deptSel = document.getElementById('lec-dept-sel');
  const secSel = document.getElementById('lec-sec-sel');
  const modeSel = document.getElementById('lec-time-mode');
  const customBox = document.getElementById('lec-custom-time');
  modeSel.onchange = () => {
    const isCustom = modeSel.value === 'custom';
    customBox.style.display = isCustom ? 'block' : 'none';
    ['lec-date-in', 'lec-start-in', 'lec-end-in'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.required = isCustom;
    });
  };
  function syncLecSections() {
    const chosen = deptSel.value;
    const list = chosen ? secs.filter(x => x.department === chosen) : secs;
    secSel.innerHTML = list.map(s => `<option value="${s.id}">${esc((chosen ? s.name : s.label) + (s.stage ? ' · ' + s.stage : ''))}</option>`).join('') || `<option value="">${ar ? 'لا توجد شعب' : 'No sections'}</option>`;
  }
  deptSel.onchange = syncLecSections;
  syncLecSections();
  document.getElementById('lec-form').onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    fd.instant = fd.time_mode === 'instant';
    try { await api('/lectures', { method: 'POST', body: fd }); closeModal(); toast('Lecture created.', 'success'); loadLectures(); }
    catch (err) { modalError(err.message); }
  };
}
async function startLecture(id) {
  try { await api(`/lectures/${id}/start`, { method: 'POST' }); toast('Session is now LIVE.', 'success'); openScannerFor(id); }
  catch (e) { toast(e.message, 'error'); }
}
async function closeLecture(id) {
  const ar = state.lang === 'ar';
  const ok = await vaiConfirm(
    ar ? 'هل أنت متأكد من إنهاء هذه المحاضرة؟ سيتم تسجيل الطلبة غير المسجلين غائباً تلقائياً.' : 'End this lecture session? Unmarked students will be automatically marked absent.',
    { title: ar ? 'إنهاء المحاضرة' : 'End Lecture', confirmText: ar ? 'إنهاء الجلسة' : 'Close Session', danger: true }
  );
  if (!ok) return false;
  try {
    await api(`/lectures/${id}/close`, { method: 'POST' });
    if (Number(state.activeLectureId) === Number(id)) state.activeLectureId = null;
    toast(ar ? 'تم إنهاء الجلسة وتسجيل الغياب التلقائي.' : 'Session closed.', 'info');
    if (state.page === 'lectures') loadLectures();
    return true;
  } catch (e) { toast(e.message, 'error'); return false; }
}
async function delLecture(id) { if (!(await vaiConfirm(state.lang==='ar'?'هل أنت متأكد من حذف هذه المحاضرة؟':'Delete this lecture?'))) return; try { await api(`/lectures/${id}`, { method: 'DELETE' }); toast('Lecture deleted.', 'warning'); loadLectures(); } catch (e) { toast(e.message, 'error'); } }
function openScannerFor(id) { state.activeLectureId = id; state.attendanceTab = 'scanner'; navigate('attendance'); }

/* ---------- Attendance & VAI SCANNER ---------- */
async function loadAttendance() {
  const el = document.getElementById('page-attendance'), canRec = hasPerm('record_attendance');
  const isStu = state.user?.role === 'Student';
  const ar = state.lang === 'ar';
  if (!canRec) state.attendanceTab = 'records';
  el.innerHTML = `<div class="page-header${isStu ? ' stu-sec-anim' : ''}"><div><div class="page-title">${isStu ? (ar ? 'سجل الحضور الشخصي' : 'My Attendance Log') : 'Attendance'}</div></div>
    <div class="tabs">${canRec ? `<button class="tab-btn ${state.attendanceTab==='scanner'?'active':''}" onclick="state.attendanceTab='scanner';loadAttendance()">VAI Scanner</button>
      <button class="tab-btn ${state.attendanceTab==='rollcall'?'active':''}" onclick="state.attendanceTab='rollcall';loadAttendance()">Quick Roll-Call</button>` : ''}
      <button class="tab-btn ${state.attendanceTab==='records'?'active':''}" onclick="state.attendanceTab='records';loadAttendance()">${isStu ? (ar ? 'السجلات' : 'Records') : 'Attendance Records'}</button>
    </div></div><div id="att-body"></div>`;
  if (state.attendanceTab === 'scanner' && canRec) await renderScanner();
  else if (state.attendanceTab === 'rollcall' && canRec) await renderQuickRollCall();
  else await renderAttendanceRecords();
}

async function renderQuickRollCall() {
  stopQrCamera();
  stopFaceScanner();
  const host = document.getElementById('att-body');
  const ar = state.lang === 'ar';
  const lecs = await api('/lectures');
  if (!lecs.some(l => l.id === state.activeLectureId)) {
    state.activeLectureId = lecs.length ? (lecs.find(l => l.status === 'active') || lecs[0]).id : null;
  }
  const data = state.activeLectureId ? await api(`/attendance/roster/${state.activeLectureId}`).catch(() => null) : null;
  window._rcRoster = data?.students || [];
  const c = data?.counts || { present: 0, late: 0, excused: 0, absent: 0, unmarked: 0 };

  host.innerHTML = `
    <div class="glass toolbar" style="margin-bottom:12px">
      <select onchange="state.activeLectureId=Number(this.value);renderQuickRollCall()">
        ${lecs.length ? lecs.map(l => `<option value="${l.id}" ${l.id===state.activeLectureId?'selected':''}>${l.status==='active'?'[LIVE] ':''}${esc(l.label)}</option>`).join('') : `<option value="">${ar ? 'لا توجد محاضرات' : 'No lectures'}</option>`}
      </select>
      <input id="rc-q" placeholder="${ar ? 'ابحث باسم الطالب أو الرقم الجامعي...' : 'Search student name or ID...'}" oninput="filterRollCallRows()"/>
      <div id="rc-counters" style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
        <span class="badge b-present">${ar ? 'حاضر' : 'Present'}: ${c.present}</span>
        <span class="badge b-late">${ar ? 'متأخر' : 'Late'}: ${c.late}</span>
        <span class="badge b-excused">${ar ? 'مجاز' : 'Excused'}: ${c.excused}</span>
        <span class="badge b-absent">${ar ? 'غائب' : 'Absent'}: ${c.absent}</span>
      </div>
    </div>
    <div id="rc-table-host"></div>`;
  filterRollCallRows();
}

function filterRollCallRows() {
  const ar = state.lang === 'ar';
  const q = (document.getElementById('rc-q')?.value || '').trim().toLowerCase();
  const list = (window._rcRoster || []).filter(s => !q || s.full_name.toLowerCase().includes(q) || s.student_number.toLowerCase().includes(q));
  const host = document.getElementById('rc-table-host');
  if (!list.length) {
    host.innerHTML = `<div class="glass empty-state" style="padding:36px 20px">${icon('students', 34)}<div class="muted">${ar ? 'لا يوجد طلاب في شعبة هذه المحاضرة.' : 'No students in this lecture section.'}</div></div>`;
    return;
  }
  host.innerHTML = `<div class="record-list" role="list">
    ${list.map(s => {
      const init = (s.full_name || 'S').trim().slice(0, 1).toUpperCase();
      return `<div class="glass record-row st-${esc(s.status)}" id="rc-row-${s.student_id}" role="listitem">
        <div class="record-lead">
          <div class="record-avatar">${esc(init)}</div>
          <div class="record-main">
            <div class="record-title-row">
              <span class="record-title">${esc(s.full_name)}</span>
              <code class="mono" style="font-size:11.8px;color:var(--muted)">${esc(s.student_number)}</code>
              <span id="rc-st-${s.student_id}" class="badge b-${s.status === 'unmarked' ? 'closed' : esc(s.status)}">${s.status === 'unmarked' ? (ar ? 'غير محدد' : 'Unmarked') : esc(ar ? (AR_DICT[s.status] || s.status) : s.status)}</span>
            </div>
          </div>
        </div>
        <div class="record-aside">
          <div class="record-actions">
            <button type="button" class="rc-btn ${s.status==='present'?'on-present':''}" onclick="quickMark(${s.student_id},'present')">${ar ? 'حاضر' : 'Present'}</button>
            <button type="button" class="rc-btn ${s.status==='late'?'on-late':''}" onclick="quickMark(${s.student_id},'late')">${ar ? 'متأخر' : 'Late'}</button>
            <button type="button" class="rc-btn ${s.status==='excused'?'on-excused':''}" onclick="quickMark(${s.student_id},'excused')">${ar ? 'مجاز' : 'Excused'}</button>
            <button type="button" class="rc-btn ${s.status==='absent'?'on-absent':''}" onclick="quickMark(${s.student_id},'absent')">${ar ? 'غائب' : 'Absent'}</button>
          </div>
        </div>
      </div>`;
    }).join('')}
  </div>`;
}

async function quickMark(studentId, status) {
  if (!state.activeLectureId) return;
  try {
    await api('/attendance/mark', { method: 'POST', body: { lecture_id: state.activeLectureId, student_id: studentId, status } });
    const item = (window._rcRoster || []).find(x => x.student_id === studentId);
    if (item) item.status = status;
    const ar = state.lang === 'ar';
    const c = { present: 0, late: 0, excused: 0, absent: 0 };
    (window._rcRoster || []).forEach(x => { if (c[x.status] !== undefined) c[x.status]++; });
    const ctr = document.getElementById('rc-counters');
    if (ctr) ctr.innerHTML = `<span class="badge b-present">${ar ? 'حاضر' : 'Present'}: ${c.present}</span><span class="badge b-late">${ar ? 'متأخر' : 'Late'}: ${c.late}</span><span class="badge b-excused">${ar ? 'مجاز' : 'Excused'}: ${c.excused}</span><span class="badge b-absent">${ar ? 'غائب' : 'Absent'}: ${c.absent}</span>`;
    filterRollCallRows();
  } catch (err) { toast(err.message, 'error'); }
}

async function renderScanner() {
  stopQrCamera();
  stopFaceScanner();
  stopNfcReader();
  const host = document.getElementById('att-body');
  const lecs = await api('/lectures');
  const openLecs = lecs.filter(l => l.status !== 'closed');
  if (!openLecs.some(l => l.id === state.activeLectureId)) {
    state.activeLectureId = openLecs.length ? (openLecs.find(l => l.status === 'active') || openLecs[0]).id : null;
  }
  const snap = state.activeLectureId ? await api(`/attendance/session/${state.activeLectureId}`).catch(() => null) : null;
  window._scanSnap = snap ? {
    lecture_id: snap.lecture?.id,
    lecture_status: snap.lecture?.status,
    present: Number(snap.present || 0),
    late: Number(snap.late || 0),
    remaining: Number(snap.remaining || 0),
    enrolled: Number(snap.enrolled || 0),
    feed: Array.isArray(snap.feed) ? snap.feed.slice() : [],
  } : null;
  if (window._recentScans) window._recentScans.clear();
  const isLive = snap && snap.lecture.status === 'active';
  const mode = (state.scanMode === 'nfc' || state.scanMode === 'face') ? state.scanMode : 'camera';
  state.scanMode = mode;
  const ar = state.lang === 'ar';
  const modeMeta = {
    camera: { icon: 'camera', ready: ar ? 'جاهز لمسح QR بالكاميرا' : 'Ready for Camera QR', label: ar ? 'كاميرا QR' : 'Camera QR' },
    face: { icon: 'face', ready: ar ? 'جاهز للتعرف على الوجوه' : 'Ready for Face Recognition', label: ar ? 'بصمة الوجه' : 'Face ID' },
    nfc: { icon: 'nfc', ready: ar ? 'جاهز لقراءة بطاقة NFC' : 'Ready for NFC Tap', label: ar ? 'قارئ NFC' : 'NFC Reader' },
  };
  const curMeta = modeMeta[mode];

  host.innerHTML = `
    <div class="glass toolbar" style="margin-bottom:14px">
      <select id="sc-lec" onchange="state.activeLectureId=Number(this.value);renderScanner()">
        ${openLecs.length ? openLecs.map(l => `<option value="${l.id}" ${l.id===state.activeLectureId?'selected':''}>${l.status==='active'?(ar?'[مباشر] ':'[LIVE] '):''}${esc(l.label)}</option>`).join('') : `<option value="">${ar ? 'لا توجد محاضرات مفتوحة' : 'No open lectures'}</option>`}
      </select>
      ${snap && !isLive ? `<button class="btn btn-emerald" onclick="startLecture(${snap.lecture.id})">Start Session</button>` : ''}
      ${isLive ? `<button class="btn" onclick="openRemainingModal(${snap.lecture.id})">${icon('students', 15)}<span>${ar ? 'الغائبون / المتبقون' : 'Remaining / Absent'}</span></button>` : ''}
      ${isLive ? `<button class="btn btn-danger" onclick="closeLecture(${snap.lecture.id}).then(ok => { if (ok) renderScanner(); })">${ar ? 'إنهاء الجلسة' : 'Close Session'}</button>` : ''}
      ${snap ? `<a class="btn" href="/api/lectures/${snap.lecture.id}/excel" download>Export Lecture Excel</a>` : ''}
      <button type="button" class="btn btn-ghost btn-sm" id="sc-offline-badge" style="display:none;border-color:rgba(245,158,11,0.5);color:var(--amber)" onclick="flushOfflineScanQueue(true)"></button>
    </div>
    <div class="scanner-layout">
      <div class="glass scanner-stage" id="scanner-stage-card">
        <div style="width:100%;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            ${(['camera','face','nfc']).map(m => `<button type="button" class="tab-btn ${mode===m?'active':''}" style="display:inline-flex;align-items:center;gap:6px;padding:7px 14px;font-size:12.5px" onclick="setScanMode('${m}')">${icon(modeMeta[m].icon, 16)}<span>${modeMeta[m].label}</span></button>`).join('')}
          </div>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
            <span id="sc-head" style="font-size:13.5px;font-weight:700;color:${isLive?'var(--cyan)':'var(--muted)'}">${isLive ? curMeta.ready : (ar ? 'الجلسة لم تبدأ بعد' : 'Session Not Started')}</span>
            <span id="sc-sub" class="muted" style="font-size:12px">${isLive ? esc(snap.lecture.subject_code + ' · ' + snap.lecture.section) : (ar ? 'ابدأ المحاضرة للتفعيل' : 'Start session')}</span>
            <button type="button" class="btn btn-ghost btn-sm" id="sound-btn" onclick="state.soundMuted=!state.soundMuted;this.textContent=state.soundMuted?(state.lang==='ar'?'صوت: صامت':'Sound: Off'):(state.lang==='ar'?'صوت: مفعل':'Sound: On')">${state.soundMuted ? (ar ? 'صوت: صامت' : 'Sound: Off') : (ar ? 'صوت: مفعل' : 'Sound: On')}</button>
          </div>
        </div>
        ${mode === 'camera' ? `
        <div class="cam-frame-wrap ${isLive ? 'state-ready' : 'state-idle'}" id="scanner-ring" onclick="if(!_camStream)toggleQrCamera()">
          <div class="cam-frame-inner" id="cam-box">
            <video id="qr-video" autoplay playsinline muted></video>
            <canvas id="qr-canvas" style="display:none"></canvas>
            <div class="cam-placeholder">
              ${icon('camera', 44)}
              <div style="font-size:13px;font-weight:700;color:var(--text)">${ar ? 'اضغط لتشغيل الكاميرا' : 'Tap to Start Camera'}</div>
            </div>
            <div class="cam-corner tl"></div><div class="cam-corner tr"></div>
            <div class="cam-corner bl"></div><div class="cam-corner br"></div>
            <div class="scan-laser"></div>
            <div id="cam-status" style="display:none;position:absolute;bottom:10px;left:50%;transform:translateX(-50%);z-index:3;background:rgba(15,23,42,0.86);color:#38bdf8;font-size:12px;font-weight:700;padding:4px 14px;border-radius:99px;white-space:nowrap;max-width:94%;overflow:hidden;text-overflow:ellipsis;pointer-events:none"></div>
          </div>
        </div>` : mode === 'face' ? `
        <div class="cam-frame-wrap face-wide ${isLive ? 'state-ready' : 'state-idle'}" id="scanner-ring" onclick="if(!_faceStream)toggleFaceScanner()">
          <div class="cam-frame-inner" id="face-box">
            <video id="face-video" autoplay playsinline muted></video>
            <canvas id="face-overlay" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none;z-index:2"></canvas>
            <div id="face-live-hud" class="face-live-hud" style="display:none"></div>
            <div class="cam-placeholder">
              ${icon('face', 52)}
              <div style="font-size:15px;font-weight:800;color:var(--text)">${ar ? 'اضغط لتشغيل بصمة الوجه' : 'Tap to Start Face ID'}</div>
            </div>
            <div class="cam-corner tl"></div><div class="cam-corner tr"></div>
            <div class="cam-corner bl"></div><div class="cam-corner br"></div>
            <div class="scan-laser"></div>
            <div id="cam-status" style="display:none;position:absolute;bottom:10px;left:50%;transform:translateX(-50%);z-index:3;background:rgba(15,23,42,0.86);color:#38bdf8;font-size:12.5px;font-weight:700;padding:5px 15px;border-radius:99px;white-space:nowrap;max-width:94%;overflow:hidden;text-overflow:ellipsis;pointer-events:none"></div>
          </div>
        </div>` : `
        <div class="scanner-ring-wrap" onclick="toggleNfcReader()" style="cursor:pointer">
          <div class="radar-wave"></div><div class="radar-wave w2"></div><div class="radar-wave w3"></div>
          <div class="scanner-ring ${isLive ? 'state-ready' : 'state-idle'}" id="scanner-ring">
            <div id="scanner-center-icon" style="color:var(--sc);opacity:0.92">${icon('nfc', 76)}</div>
            <div class="scan-laser"></div>
          </div>
        </div>`}
        <div id="sc-result" class="scan-result-hero">
          <div>
            <div class="scan-hero-name" style="color:var(--muted)">${ar ? 'بانتظار تسجيل حضور الطالب...' : 'Waiting for check-in...'}</div>
            <div class="scan-hero-meta">${ar ? 'سيظهر اسم الطالب هنا بوضوح فور تسجيل حضوره' : 'Student name will appear clearly here on scan'}</div>
          </div>
        </div>
        <div id="sc-recent-chips" class="scan-recent-strip"></div>

        ${mode === 'camera' ? `
        <div class="glass" style="width:100%;padding:10px 12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <select id="cam-sel" onchange="if(_camStream){stopQrCamera();toggleQrCamera();}" style="flex:1;min-width:180px"><option value="">Default Camera (Laptop / USB)</option></select>
          <button type="button" class="btn btn-primary btn-sm" id="cam-toggle-btn" onclick="toggleQrCamera()">Start Camera QR</button>
          <input id="qr-scan-in" type="hidden"/>
        </div>` : mode === 'face' ? `
        <div class="glass" style="width:100%;padding:10px 12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <select id="face-cam-sel" onchange="if(_faceStream){stopFaceScanner();toggleFaceScanner();}" style="flex:1;min-width:180px"><option value="">${ar ? 'الكاميرا الافتراضية' : 'Default Camera'}</option></select>
          <button type="button" class="btn btn-ghost btn-sm" id="face-mirror-btn" onclick="toggleFaceScannerMirror()" title="${ar ? 'عكس اتجاه الكاميرا (مرآة)' : 'Flip camera mirror'}">⇄ ${ar ? 'مرآة' : 'Mirror'}</button>
          <button type="button" class="btn btn-primary btn-sm" id="face-toggle-btn" onclick="toggleFaceScanner()">${ar ? 'تشغيل كاميرا بصمة الوجه' : 'Start Face ID Camera'}</button>
          <span class="meta-chip" id="face-enrolled-badge" style="font-size:12px">${ar ? 'بصمات الشعبة: —' : 'Enrolled faces: —'}</span>
        </div>` : `
        <div class="glass" style="width:100%;padding:10px 12px;display:flex;flex-direction:column;gap:8px">
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
            <button type="button" class="btn btn-primary btn-sm" id="nfc-toggle-btn" onclick="toggleNfcReader()">${ar ? 'تفعيل قارئ NFC بالهاتف' : 'Start Phone NFC'}</button>
          </div>
          <form onsubmit="event.preventDefault();triggerNfcScan()" style="display:flex;gap:8px">
            <input id="nfc-scan-in" placeholder="${ar ? 'معرف بطاقة NFC أو الرقم الجامعي...' : 'NFC UID or Student ID...'}" autocomplete="off"/>
            <button class="btn btn-emerald" type="submit">${ar ? 'تسجيل NFC' : 'Tap NFC'}</button>
          </form>
        </div>`}
      </div>
      <aside class="glass scanner-side-panel" id="sc-side-panel" aria-label="${ar ? 'قائمة الحضور المباشر' : 'Live Check-Ins'}">
        <div class="scanner-side-head">
          <div class="section-title">${ar ? 'قائمة الحضور المباشر' : 'Live Check-Ins'}</div>
          <span class="scanner-live-pill"><span class="exam-live-dot" aria-hidden="true"></span><span>${ar ? 'مباشر — الأحدث بالأعلى' : 'Live · Newest First'}</span></span>
        </div>
        <div id="sc-stats" class="scanner-kpi-strip">
          <div class="scanner-kpi-tile"><div class="scanner-kpi-num" style="color:var(--emerald)">${snap ? snap.present : 0}</div><div class="scanner-kpi-lbl">${ar ? 'حاضر' : 'Present'}</div></div>
          <div class="scanner-kpi-tile"><div class="scanner-kpi-num" style="color:var(--amber)">${snap ? snap.late : 0}</div><div class="scanner-kpi-lbl">${ar ? 'متأخر' : 'Late'}</div></div>
          <div class="scanner-kpi-tile"><div class="scanner-kpi-num" style="color:var(--cyan)">${snap ? snap.remaining : 0}</div><div class="scanner-kpi-lbl">${ar ? 'المتبقي' : 'Left'}</div></div>
          <div class="scanner-kpi-tile"><div class="scanner-kpi-num">${snap ? snap.enrolled : 0}</div><div class="scanner-kpi-lbl">${ar ? 'الإجمالي' : 'Total'}</div></div>
        </div>
        <div id="sc-feed" class="scanner-feed-scroll" role="list" aria-live="polite"></div>
      </aside>
    </div>`;
  _renderScanStatsAndFeed();
  if (mode === 'nfc' && isLive) setTimeout(() => document.getElementById('nfc-scan-in')?.focus(), 80);
  if (mode === 'camera') populateCameraList();
  if (mode === 'face') {
    _fillCameraSelect('face-cam-sel');
    // Pre-warm Face ID models in background so Start Camera is instant
    ensureFaceApi().catch(() => {});
    if (state.activeLectureId) {
      api(`/attendance/faces/${state.activeLectureId}`).then(d => {
        const b = document.getElementById('face-enrolled-badge');
        if (b && d) b.textContent = ar ? `بصمات الشعبة: ${d.enrolled_faces} / ${d.enrolled_total}` : `Enrolled: ${d.enrolled_faces} / ${d.enrolled_total}`;
      }).catch(() => {});
    }
  }
  _updateOfflineBadge();
  if (navigator.onLine && _getOfflineQueue().length) flushOfflineScanQueue(false);
}

const _OFFLINE_SCAN_KEY = 'vai_offline_scans_v1';
function _getOfflineQueue() {
  try { return JSON.parse(localStorage.getItem(_OFFLINE_SCAN_KEY) || '[]') || []; } catch (_) { return []; }
}
function _saveOfflineQueue(q) {
  try { localStorage.setItem(_OFFLINE_SCAN_KEY, JSON.stringify(q)); } catch (_) {}
  _updateOfflineBadge();
}
function _updateOfflineBadge() {
  const b = document.getElementById('sc-offline-badge');
  if (!b) return;
  const n = _getOfflineQueue().length;
  const ar = state.lang === 'ar';
  if (n > 0) {
    b.style.display = 'inline-flex';
    b.textContent = ar ? `بانتظار المزامنة: ${n} — اضغط للإرسال` : `Offline queue: ${n} — Sync`;
  } else {
    b.style.display = 'none';
  }
}
function _enqueueOfflineScan(item) {
  const q = _getOfflineQueue();
  q.push({ ...item, at: new Date().toISOString() });
  _saveOfflineQueue(q);
  const ar = state.lang === 'ar';
  playScanTone('warning');
  const ring = document.getElementById('scanner-ring'), head = document.getElementById('sc-head'), sub = document.getElementById('sc-sub'), box = document.getElementById('sc-result');
  setRingState(ring, 'state-warning');
  if (head) { head.textContent = ar ? 'حُفظ محلياً (لا يوجد إنترنت)' : 'Saved Offline'; head.style.color = 'var(--amber)'; }
  if (sub) sub.textContent = ar ? `سيُرفع تلقائياً عند عودة الشبكة (${q.length} بالانتظار)` : `Will sync automatically (${q.length} queued)`;
  if (box) box.innerHTML = `<b style="color:var(--amber)">${ar ? 'وضع عدم الاتصال' : 'Offline Mode'}</b> — ${ar ? 'تم حفظ البطاقة بأمان في الجهاز.' : 'Scan queued locally.'}`;
}
function _isNetworkError(err) {
  if (!navigator.onLine) return true;
  const m = String(err?.message || '').toLowerCase();
  return err?.name === 'TypeError' || m.includes('failed to fetch') || m.includes('network') || m.includes('unable to reach');
}
let _flushingOffline = false;
async function flushOfflineScanQueue(manual = false) {
  if (_flushingOffline) return;
  const q = _getOfflineQueue();
  if (!q.length) { _updateOfflineBadge(); return; }
  if (!navigator.onLine) {
    if (manual) toast(state.lang === 'ar' ? 'لا يوجد اتصال بالإنترنت حالياً.' : 'Currently offline.', 'warning');
    return;
  }
  _flushingOffline = true;
  const remaining = [];
  let synced = 0;
  for (const item of q) {
    try {
      const endpoint = item.method === 'nfc' ? '/attendance/scan-nfc' : (item.method === 'face' ? '/attendance/scan-face' : '/attendance/scan-qr');
      const body = item.method === 'nfc'
        ? { lecture_id: item.lecture_id, nfc_uid: item.nfc_uid || '', qr_payload: item.qr_payload || '' }
        : (item.method === 'face'
          ? { lecture_id: item.lecture_id, descriptor: item.descriptor }
          : { lecture_id: item.lecture_id, qr_payload: item.qr_payload || '' });
      await api(endpoint, { method: 'POST', body });
      synced++;
    } catch (err) {
      if (_isNetworkError(err)) {
        remaining.push(item);
      }
    }
  }
  _saveOfflineQueue(remaining);
  _flushingOffline = false;
  if (synced > 0) {
    const ar = state.lang === 'ar';
    toast(ar ? `تمت مزامنة ${synced} عملية حضور محفوظة محلياً بنجاح.` : `Synced ${synced} offline scan(s).`, 'success');
    if (state.activeLectureId && state.page === 'attendance' && state.attendanceTab === 'scanner') {
      const snap = await api(`/attendance/session/${state.activeLectureId}`).catch(() => null);
      if (snap) {
        window._scanSnap = {
          lecture_id: snap.lecture?.id, present: Number(snap.present || 0),
          late: Number(snap.late || 0), remaining: Number(snap.remaining || 0),
          enrolled: Number(snap.enrolled || 0), feed: Array.isArray(snap.feed) ? snap.feed.slice() : [],
        };
        _renderScanStatsAndFeed();
      }
    }
  }
}
window.addEventListener('online', () => { flushOfflineScanQueue(false); });

async function openRemainingModal(lectureId) {
  const ar = state.lang === 'ar';
  let data;
  try {
    data = await api(`/attendance/roster/${lectureId}`);
  } catch (err) { toast(err.message, 'error'); return; }
  const rows = (data.students || data.roster || []).filter(r => r.status === 'unmarked' || r.status === 'absent');
  const unmarkedCount = rows.filter(r => r.status === 'unmarked').length;
  const renderRows = () => rows.length ? rows.map(r => `
    <div class="feed-row" id="rem-row-${r.student_id}" style="gap:8px;flex-wrap:wrap">
      <div style="min-width:160px;flex:1"><b>${esc(r.full_name)}</b> <span class="muted mono" style="font-size:11.5px">${esc(r.student_number)}</span>
        <div><span class="badge ${r.status==='absent'?'b-absent':'b-closed'}" id="rem-st-${r.student_id}">${esc(ar ? (r.status==='absent'?'غائب':'لم يُسجَّل بعد') : r.status)}</span></div>
      </div>
      <div style="display:flex;gap:4px;flex-wrap:wrap">
        <button type="button" class="btn btn-sm btn-emerald" onclick="quickConfirmRem(${lectureId},${r.student_id},'present')">${ar ? 'حاضر' : 'Present'}</button>
        <button type="button" class="btn btn-sm" onclick="quickConfirmRem(${lectureId},${r.student_id},'late')">${ar ? 'متأخر' : 'Late'}</button>
        <button type="button" class="btn btn-sm btn-ghost" onclick="quickConfirmRem(${lectureId},${r.student_id},'excused')">${ar ? 'مجاز' : 'Excused'}</button>
        <button type="button" class="btn btn-sm btn-danger" onclick="quickConfirmRem(${lectureId},${r.student_id},'absent')">${ar ? 'غائب' : 'Absent'}</button>
      </div>
    </div>`).join('') : `<div class="muted" style="text-align:center;padding:18px">${ar ? 'تم تسجيل حضور جميع طلبة الشعبة بالكامل!' : 'All students in this section are already checked in!'}</div>`;
  openModal(ar ? `الغائبون والمتبقون (${rows.length})` : `Remaining / Absent (${rows.length})`, `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap">
      <span class="muted">${ar ? `لم يُسجَّلوا بعد: ${unmarkedCount} · الغائبون: ${rows.length - unmarkedCount}` : `Unmarked: ${unmarkedCount} · Absent: ${rows.length - unmarkedCount}`}</span>
      ${unmarkedCount > 0 ? `<button type="button" class="btn btn-danger btn-sm" id="rem-mark-all-btn" onclick="markAllRemainingAbsent(${lectureId})">${ar ? 'تأكيد كل المتبقين غائباً' : 'Mark All Remaining Absent'}</button>` : ''}
    </div>
    <div style="max-height:380px;overflow-y:auto" id="rem-list-host">${renderRows()}</div>
    <div style="display:flex;justify-content:flex-end;margin-top:12px"><button type="button" class="btn btn-primary" onclick="closeModal()">${ar ? 'إغلاق' : 'Done'}</button></div>
  `);
  window._remRowsCache = rows;
}
async function quickConfirmRem(lectureId, studentId, status) {
  const ar = state.lang === 'ar';
  try {
    await api('/attendance/mark', { method: 'POST', body: { lecture_id: lectureId, student_id: studentId, status } });
    if (Array.isArray(window._remRowsCache)) {
      const hit = window._remRowsCache.find(x => Number(x.student_id) === Number(studentId));
      if (hit) hit.status = status;
    }
    const rowEl = document.getElementById(`rem-row-${studentId}`);
    if (status === 'present' || status === 'late' || status === 'excused') {
      if (rowEl) rowEl.remove();
    } else {
      const stEl = document.getElementById(`rem-st-${studentId}`);
      if (stEl) { stEl.className = 'badge b-absent'; stEl.textContent = ar ? 'غائب' : 'absent'; }
    }
    const snap = await api(`/attendance/session/${lectureId}`).catch(() => null);
    if (snap) {
      window._scanSnap = {
        lecture_id: snap.lecture?.id, present: Number(snap.present || 0),
        late: Number(snap.late || 0), remaining: Number(snap.remaining || 0),
        enrolled: Number(snap.enrolled || 0), feed: Array.isArray(snap.feed) ? snap.feed.slice() : [],
      };
      _renderScanStatsAndFeed();
    }
    playScanTone('success');
  } catch (err) { toast(err.message, 'error'); }
}
async function markAllRemainingAbsent(lectureId) {
  const ar = state.lang === 'ar';
  const rows = (window._remRowsCache || []).filter(r => r.status === 'unmarked');
  if (!rows.length) return;
  if (!(await vaiConfirm(ar ? `هل أنت متأكد من تسجيل ${rows.length} طالب متبقٍ كغائبين؟` : `Mark ${rows.length} remaining student(s) absent?`))) return;
  const btn = document.getElementById('rem-mark-all-btn');
  if (btn) { btn.disabled = true; btn.textContent = ar ? 'جارٍ التأكيد...' : 'Marking...'; }
  try {
    for (const r of rows) {
      await api('/attendance/mark', { method: 'POST', body: { lecture_id: lectureId, student_id: r.student_id, status: 'absent' } });
    }
    toast(ar ? `تم تأكيد ${rows.length} طالب كغائبين.` : `Marked ${rows.length} student(s) absent.`, 'success');
    closeModal();
    renderScanner();
  } catch (err) {
    toast(err.message, 'error');
    if (btn) btn.disabled = false;
  }
}
function setScanMode(mode) {
  stopQrCamera();
  stopFaceScanner();
  stopNfcReader();
  state.scanMode = mode;
  renderScanner();
}

/* ---------- Student Face ID Enrollment & Turbo Face Attendance Scanner ---------- */
let _feStream = null, _feGen = 0, _feFacing = 'user', _fePreviewRaf = null, _feCapturing = false;
function _getFeMirrorPref() {
  try { return localStorage.getItem('vai_fe_mirror') || 'auto'; } catch (_) { return 'auto'; }
}
function _applyFeMirror(vid, stream) {
  if (!vid) return false;
  const pref = _getFeMirrorPref();
  const mirrored = pref === 'on' ? true : (pref === 'off' ? false : _shouldMirrorTrack(stream, _feFacing));
  vid.classList.toggle('cam-mirrored', mirrored);
  const btn = document.getElementById('fe-mirror-btn');
  if (btn) btn.setAttribute('aria-pressed', mirrored ? 'true' : 'false');
  return mirrored;
}
function toggleFeMirror() {
  const vid = document.getElementById('fe-video');
  const cur = vid ? vid.classList.contains('cam-mirrored') : (_getFeMirrorPref() !== 'off');
  const next = !cur;
  try { localStorage.setItem('vai_fe_mirror', next ? 'on' : 'off'); } catch (_) {}
  if (vid) vid.classList.toggle('cam-mirrored', next);
  const btn = document.getElementById('fe-mirror-btn');
  if (btn) btn.setAttribute('aria-pressed', next ? 'true' : 'false');
}
function switchFeFacing() {
  _feFacing = _feFacing === 'user' ? 'environment' : 'user';
  try { localStorage.setItem('vai_fe_mirror', 'auto'); } catch (_) {}
  const sel = document.getElementById('fe-cam-sel');
  if (sel) sel.value = '';
  _startFaceEnrollCam();
}
function stopFaceEnrollCam() {
  _feGen += 1;
  _feCapturing = false;
  if (_fePreviewRaf) { cancelAnimationFrame(_fePreviewRaf); _fePreviewRaf = null; }
  if (_feStream) { _feStream.getTracks().forEach(t => t.stop()); _feStream = null; }
  const ov = document.getElementById('fe-overlay');
  if (ov) { const c = ov.getContext('2d'); c?.clearRect(0, 0, ov.width, ov.height); }
}
function _setFeArrow(dir) {
  const L = document.getElementById('fe-arrow-l');
  const R = document.getElementById('fe-arrow-r');
  if (L) L.style.opacity = dir === 'left' ? '1' : '0';
  if (R) R.style.opacity = dir === 'right' ? '1' : '0';
}
function _startFeLivePreview() {
  if (_fePreviewRaf) { cancelAnimationFrame(_fePreviewRaf); _fePreviewRaf = null; }
  const vid = document.getElementById('fe-video');
  const ov = document.getElementById('fe-overlay');
  if (!vid || !ov) return;
  const ctx = ov.getContext('2d');
  const ar = state.lang === 'ar';
  let last = 0, busy = false, scaleIdx = 0;
  const fCanvas = document.createElement('canvas');
  const fCtx = fCanvas.getContext('2d', { willReadFrequently: false });
  const prevOpts = [
    new window.faceapi.TinyFaceDetectorOptions({ inputSize: 320, scoreThreshold: 0.36 }),
    new window.faceapi.TinyFaceDetectorOptions({ inputSize: 224, scoreThreshold: 0.36 }),
    new window.faceapi.TinyFaceDetectorOptions({ inputSize: 416, scoreThreshold: 0.32 }),
  ];
  const loop = (ts) => {
    if (!_feStream || !document.getElementById('fe-video')) return;
    if (!_feCapturing && window._faceModelsReady && !busy && vid.readyState >= 2 && vid.videoWidth > 0 && ts - last >= 110) {
      last = ts;
      busy = true;
      if (fCanvas.width !== vid.videoWidth || fCanvas.height !== vid.videoHeight) {
        fCanvas.width = vid.videoWidth; fCanvas.height = vid.videoHeight;
      }
      fCtx.drawImage(vid, 0, 0, fCanvas.width, fCanvas.height);
      window.faceapi.detectSingleFace(fCanvas, prevOpts[scaleIdx])
        .then(det => {
          if (!_feStream || _feCapturing || !ctx) return;
          if (ov.width !== vid.videoWidth || ov.height !== vid.videoHeight) {
            ov.width = vid.videoWidth; ov.height = vid.videoHeight;
          }
          ctx.clearRect(0, 0, ov.width, ov.height);
          const oval = document.getElementById('fe-oval');
          if (!det) {
            scaleIdx = (scaleIdx + 1) % prevOpts.length;
            if (oval) oval.style.borderColor = 'rgba(255,255,255,0.42)';
            return;
          }
          const b = det.box;
          const minW = Math.min(64, vid.videoWidth * 0.14);
          const good = b.width >= minW;
          const mirrored = vid.classList.contains('cam-mirrored');
          const dx = mirrored ? (ov.width - b.x - b.width) : b.x;
          ctx.lineWidth = 3;
          ctx.strokeStyle = good ? '#34d399' : '#fbbf24';
          ctx.strokeRect(dx, b.y, b.width, b.height);
          if (oval) oval.style.borderColor = good ? 'rgba(52,211,153,0.92)' : 'rgba(251,191,36,0.85)';
          const st = document.getElementById('fe-status');
          if (st && !st.dataset.locked) {
            st.textContent = good
              ? (ar ? '✓ الوجه واضح وجاهز — اضغط التقاط فوري أو 3 زوايا' : '✓ Face aligned — tap Capture')
              : (ar ? 'اقترب قليلاً من الكاميرا...' : 'Move slightly closer...');
          }
        })
        .catch(() => {})
        .finally(() => { busy = false; });
    }
    _fePreviewRaf = requestAnimationFrame(loop);
  };
  _fePreviewRaf = requestAnimationFrame(loop);
}
async function _startFaceEnrollCam() {
  const ar = state.lang === 'ar';
  stopFaceEnrollCam();
  const myGen = _feGen;
  const vid = document.getElementById('fe-video');
  const wrap = document.getElementById('fe-cam-wrap');
  const st = document.getElementById('fe-status');
  const sel = document.getElementById('fe-cam-sel');
  if (!vid || !navigator.mediaDevices?.getUserMedia) {
    if (st) st.textContent = ar ? 'الكاميرا غير متاحة — يمكنك تسجيل البصمة من صورة شخصية.' : 'Camera unavailable — use photo upload.';
    return;
  }
  try {
    const devId = sel?.value;
    const constraints = devId
      ? { video: { deviceId: { exact: devId }, width: { ideal: 640 }, height: { ideal: 480 } }, audio: false }
      : { video: { facingMode: { ideal: _feFacing }, width: { ideal: 640 }, height: { ideal: 480 } }, audio: false };
    let stream;
    try { stream = await navigator.mediaDevices.getUserMedia(constraints); }
    catch (_) { stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false }); }
    if (myGen !== _feGen || !document.getElementById('fe-video')) { stream.getTracks().forEach(t => t.stop()); return; }
    _feStream = stream;
    _applyFeMirror(vid, stream);
    vid.srcObject = _feStream;
    await vid.play();
    if (myGen !== _feGen || !_feStream) return;
    if (wrap && vid.videoWidth > 0 && vid.videoHeight > 0) {
      wrap.style.aspectRatio = `${vid.videoWidth} / ${vid.videoHeight}`;
    }
    _fillCameraSelect('fe-cam-sel');
    if (st) st.textContent = window._faceModelsReady
      ? (ar ? 'ضع الوجه داخل الإطار ثم اضغط التقاط.' : 'Center the face in the oval, then capture.')
      : (ar ? 'جارٍ تهيئة محرك بصمة الوجه...' : 'Loading Face ID engine...');
    _startFeLivePreview();
  } catch (err) {
    if (st) st.textContent = (ar ? 'تعذّر فتح الكاميرا: ' : 'Camera error: ') + err.message;
  }
}
async function openFaceEnrollModal(studentId, studentName, hasFace) {
  const ar = state.lang === 'ar';
  _feFacing = 'user';
  openModal(ar ? `بصمة الوجه — ${studentName}` : `Face ID — ${studentName}`, `
    <div style="display:flex;flex-direction:column;gap:11px">
      <div id="fe-cam-wrap" style="position:relative;border-radius:14px;overflow:hidden;background:#0b1120;border:1px solid var(--border-strong);aspect-ratio:4/3;max-height:min(46vh,340px);width:100%;margin:0 auto;display:flex;align-items:center;justify-content:center">
        <video id="fe-video" autoplay playsinline muted style="width:100%;height:100%;object-fit:contain;background:#0b1120"></video>
        <canvas id="fe-overlay" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none;z-index:2"></canvas>
        <div id="fe-oval" style="position:absolute;width:48%;max-width:195px;aspect-ratio:3/4;border:2.5px dashed rgba(255,255,255,0.48);border-radius:50%;pointer-events:none;z-index:3;transition:border-color 0.2s ease"></div>
        <div id="fe-arrow-l" style="position:absolute;left:12px;top:50%;transform:translateY(-50%);z-index:4;width:40px;height:40px;border-radius:99px;background:rgba(56,189,248,0.92);color:#0b1120;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:900;opacity:0;transition:opacity 0.18s;pointer-events:none">←</div>
        <div id="fe-arrow-r" style="position:absolute;right:12px;top:50%;transform:translateY(-50%);z-index:4;width:40px;height:40px;border-radius:99px;background:rgba(56,189,248,0.92);color:#0b1120;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:900;opacity:0;transition:opacity 0.18s;pointer-events:none">→</div>
        <div id="fe-guide" style="position:absolute;left:10px;right:10px;bottom:10px;z-index:4;padding:8px 12px;border-radius:10px;background:rgba(11,17,32,0.82);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);border:1px solid rgba(56,189,248,0.42);color:#fff;font-size:13.5px;font-weight:800;text-align:center;line-height:1.4;pointer-events:none">
          ${ar ? 'ضع الوجه داخل البيضاوي واضغط التقاط' : 'Center face in the oval and capture'}
        </div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px">
        <div id="fe-step-0" class="glass" style="padding:6px 4px;text-align:center;font-size:12px;font-weight:700;border-radius:9px">${ar ? '1. للأمام' : '1. Front'}</div>
        <div id="fe-step-1" class="glass" style="padding:6px 4px;text-align:center;font-size:12px;font-weight:700;border-radius:9px">${ar ? '2. لليمين →' : '2. Right →'}</div>
        <div id="fe-step-2" class="glass" style="padding:6px 4px;text-align:center;font-size:12px;font-weight:700;border-radius:9px">${ar ? '← 3. لليسار' : '← 3. Left'}</div>
      </div>
      <div id="fe-status" class="muted" style="font-size:12.5px;text-align:center">${ar ? 'جارٍ تشغيل الكاميرا وتحميل المحرك...' : 'Starting camera & engine...'}</div>
      <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
        <select id="fe-cam-sel" style="flex:1;min-width:150px" onchange="_startFaceEnrollCam()"><option value="">${ar ? 'الكاميرا الافتراضية' : 'Default Camera'}</option></select>
        <button type="button" class="btn btn-ghost btn-sm" id="fe-mirror-btn" onclick="toggleFeMirror()" title="${ar ? 'عكس اتجاه الكاميرا (مرآة)' : 'Flip mirror'}">⇄ ${ar ? 'مرآة' : 'Mirror'}</button>
        <button type="button" class="btn btn-ghost btn-sm" onclick="switchFeFacing()" title="${ar ? 'تبديل أمامية / خلفية' : 'Switch front / rear'}">↻ ${ar ? 'تبديل' : 'Flip'}</button>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button type="button" class="btn btn-primary" id="fe-quick-btn" style="flex:1;min-width:160px" onclick="captureAndSaveFace(${studentId}, true)">${icon('bolt', 16)} <span>${ar ? 'التقاط فوري (سريع)' : 'Quick Capture'}</span></button>
        <button type="button" class="btn btn-emerald" id="fe-cap-btn" style="flex:1;min-width:160px" onclick="captureAndSaveFace(${studentId}, false)">${icon('face', 16)} <span>${ar ? 'تسجيل دقيق (3 زوايا)' : '3-Angle Enroll'}</span></button>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
        <label class="btn btn-ghost btn-sm" style="cursor:pointer">${icon('camera', 15)} <span>${ar ? 'تسجيل من صورة' : 'From Photo'}</span><input type="file" accept="image/*" style="display:none" onchange="enrollFaceFromPhoto(this,${studentId})"/></label>
        ${hasFace ? `<button type="button" class="btn btn-danger btn-sm" onclick="clearStudentFace(${studentId})">${ar ? 'حذف البصمة' : 'Remove Face'}</button>` : ''}
      </div>
    </div>
  `);
  const enrollApiP = ensureFaceApi(msg => { const el = document.getElementById('fe-status'); if (el && !el.dataset.locked) el.textContent = msg; });
  await _startFaceEnrollCam();
  enrollApiP.then(() => {
    const el = document.getElementById('fe-status');
    if (el && !el.dataset.locked && _feStream) el.textContent = ar ? 'محرك بصمة الوجه جاهز — اضغط التقاط.' : 'Face ID engine ready — tap Capture.';
  }).catch(err => modalError(err.message));
}
async function captureAndSaveFace(studentId, quickSingle = false) {
  const ar = state.lang === 'ar';
  const btn = document.getElementById('fe-cap-btn');
  const qbtn = document.getElementById('fe-quick-btn');
  const st = document.getElementById('fe-status');
  const guide = document.getElementById('fe-guide');
  const vid = document.getElementById('fe-video');
  if (!vid || !_feStream) { modalError(ar ? 'الكاميرا غير مفعّلة.' : 'Camera is not active.'); return; }
  if (btn) btn.disabled = true;
  if (qbtn) qbtn.disabled = true;
  _feCapturing = true;
  if (st) st.dataset.locked = '1';
  _setFeArrow(null);
  const ov = document.getElementById('fe-overlay');
  if (ov) { const c = ov.getContext('2d'); c?.clearRect(0, 0, ov.width, ov.height); }
  const stepsMeta = ar
    ? [
        { short: '1. للأمام', dir: 'انظر مباشرةً للأمام', arrow: null },
        { short: '2. لليمين →', dir: 'أدر وجهك قليلاً نحو السهم', arrow: 'right' },
        { short: '← 3. لليسار', dir: 'أدر وجهك قليلاً نحو السهم', arrow: 'left' },
      ]
    : [
        { short: '1. Front', dir: 'Look straight ahead', arrow: null },
        { short: '2. Right →', dir: 'Turn slightly toward arrow', arrow: 'right' },
        { short: '← 3. Left', dir: 'Turn slightly toward arrow', arrow: 'left' },
      ];
  const resetStepStyles = () => {
    for (let j = 0; j < 3; j++) {
      const p = document.getElementById(`fe-step-${j}`);
      if (!p) continue;
      p.textContent = stepsMeta[j].short;
      p.style.borderColor = '';
      p.style.background = '';
      p.style.color = '';
    }
  };
  resetStepStyles();
  const findFace = async (minFaceW, maxAttempts = 24) => {
    const capOpts = [
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 320, scoreThreshold: 0.36 }),
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 416, scoreThreshold: 0.32 }),
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 224, scoreThreshold: 0.38 }),
    ];
    const cCanvas = document.createElement('canvas');
    const cCtx = cCanvas.getContext('2d', { willReadFrequently: false });
    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      if (!_feStream) return null;
      if (vid.readyState >= 2 && vid.videoWidth > 0) {
        if (cCanvas.width !== vid.videoWidth || cCanvas.height !== vid.videoHeight) {
          cCanvas.width = vid.videoWidth; cCanvas.height = vid.videoHeight;
        }
        cCtx.drawImage(vid, 0, 0, cCanvas.width, cCanvas.height);
        const det = await window.faceapi.detectSingleFace(cCanvas, capOpts[attempt % capOpts.length]).withFaceLandmarks(true).withFaceDescriptor();
        if (det && det.descriptor && det.detection.box.width >= minFaceW) return det;
      }
      await new Promise(r => setTimeout(r, 65));
    }
    return null;
  };
  try {
    await ensureFaceApi(msg => {
      if (st) st.textContent = msg;
      if (guide) guide.textContent = msg;
    });
    if (!_feStream) return;
    const minFaceW = Math.min(96, (vid.videoWidth || 640) * 0.20);
    if (quickSingle) {
      const pill = document.getElementById('fe-step-0');
      if (pill) { pill.style.borderColor = 'var(--cyan)'; pill.style.background = 'rgba(56,189,248,0.18)'; pill.style.color = '#38bdf8'; }
      if (guide) guide.textContent = ar ? 'جارٍ التقاط البصمة الآن...' : 'Capturing Face ID...';
      if (st) st.textContent = ar ? 'ثبّت الوجه لحظة واحدة...' : 'Hold still for a moment...';
      const hit = await findFace(minFaceW, 20);
      if (!_feStream) return;
      if (!hit) throw new Error(ar ? 'لم يتم اكتشاف وجه واضح. اقترب من الكاميرا مع إضاءة جيدة.' : 'No clear face detected. Move closer with good lighting.');
      const vec = Array.from(hit.descriptor, v => Math.round(v * 100000) / 100000);
      playScanTone('success');
      if (pill) { pill.textContent = `✓ ${stepsMeta[0].short}`; pill.style.borderColor = 'var(--emerald)'; pill.style.background = 'rgba(52,211,153,0.20)'; pill.style.color = '#34d399'; }
      await api(`/students/${studentId}/face`, { method: 'PUT', body: { descriptor: vec } });
      toast(ar ? 'تم حفظ بصمة الوجه بسرعة!' : 'Face ID saved!', 'success');
      closeModal();
      if (state.page === 'students') loadStudents(); else loadDepartments();
      return;
    }
    const samples = [];
    for (let i = 0; i < 3; i++) {
      const pill = document.getElementById(`fe-step-${i}`);
      if (pill) {
        pill.style.borderColor = 'var(--cyan)';
        pill.style.background = 'rgba(56,189,248,0.18)';
        pill.style.color = '#38bdf8';
      }
      _setFeArrow(stepsMeta[i].arrow);
      const waitMsg = ar ? `الخطوة ${i + 1}/3: ${stepsMeta[i].dir}` : `Step ${i + 1}/3: ${stepsMeta[i].dir}`;
      if (guide) guide.textContent = waitMsg;
      if (st) st.textContent = waitMsg;
      // Snappy short pause only when switching to a side angle
      if (i > 0) {
        await new Promise(r => setTimeout(r, 900));
        if (!_feStream) return;
      }
      const hit = await findFace(minFaceW, 24);
      if (!_feStream) return;
      if (!hit || !hit.descriptor) {
        throw new Error(ar ? 'لم يتم اكتشاف وجه واضح وكافٍ. اقترب من الكاميرا مع إضاءة جيدة.' : 'No clear face detected. Move closer with good lighting.');
      }
      samples.push(Array.from(hit.descriptor, v => Math.round(v * 100000) / 100000));
      if (pill) {
        pill.textContent = `✓ ${stepsMeta[i].short}`;
        pill.style.borderColor = 'var(--emerald)';
        pill.style.background = 'rgba(52,211,153,0.20)';
        pill.style.color = '#34d399';
      }
      if (guide) guide.textContent = ar ? `✓ تم حفظ اللقطة ${i + 1}/3` : `✓ Saved shot ${i + 1}/3`;
      playScanTone('success');
    }
    _setFeArrow(null);
    const centroid = new Array(128).fill(0);
    for (const s of samples) { for (let k = 0; k < 128; k++) centroid[k] += s[k]; }
    const centroidVec = centroid.map(v => Math.round((v / samples.length) * 100000) / 100000);
    await api(`/students/${studentId}/face`, { method: 'PUT', body: { descriptors: [centroidVec, ...samples] } });
    toast(ar ? 'تم حفظ بصمة الوجه متعددة الزوايا بنجاح!' : 'Multi-angle Face ID enrolled!', 'success');
    closeModal();
    if (state.page === 'students') loadStudents(); else loadDepartments();
  } catch (err) {
    _setFeArrow(null);
    modalError(err.message);
    if (st) st.textContent = err.message;
    if (guide) guide.textContent = err.message;
  } finally {
    _feCapturing = false;
    if (st) delete st.dataset.locked;
    if (btn) btn.disabled = false;
    if (qbtn) qbtn.disabled = false;
  }
}
async function enrollFaceFromPhoto(input, studentId) {
  const file = input.files?.[0]; input.value = '';
  if (!file) return;
  const ar = state.lang === 'ar';
  const st = document.getElementById('fe-status');
  try {
    await ensureFaceApi(msg => { if (st) st.textContent = msg; });
    if (st) st.textContent = ar ? 'جارٍ تحليل الصورة...' : 'Analyzing photo...';
    const url = URL.createObjectURL(file);
    const img = new Image();
    await new Promise((res, rej) => { img.onload = res; img.onerror = rej; img.src = url; });
    URL.revokeObjectURL(url);
    const opts = new window.faceapi.TinyFaceDetectorOptions({ inputSize: 416, scoreThreshold: 0.45 });
    const hit = await window.faceapi.detectSingleFace(img, opts).withFaceLandmarks(true).withFaceDescriptor();
    if (!hit || !hit.descriptor) {
      throw new Error(ar ? 'لم يتم اكتشاف وجه واضح في الصورة. اختر صورة أمامية واضحة.' : 'No clear face found in photo.');
    }
    const desc = Array.from(hit.descriptor, v => Math.round(v * 100000) / 100000);
    await api(`/students/${studentId}/face`, { method: 'PUT', body: { descriptor: desc } });
    playScanTone('success');
    toast(ar ? 'تم تسجيل بصمة الوجه من الصورة بنجاح!' : 'Face ID enrolled from photo!', 'success');
    closeModal();
    if (state.page === 'students') loadStudents(); else loadDepartments();
  } catch (err) {
    modalError(err.message);
  }
}
async function clearStudentFace(studentId) {
  const ar = state.lang === 'ar';
  if (!(await vaiConfirm(ar ? 'هل تريد حذف بصمة الوجه لهذا الطالب؟' : 'Remove this student Face ID?'))) return;
  try {
    await api(`/students/${studentId}/face`, { method: 'DELETE' });
    toast(ar ? 'تم حذف بصمة الوجه.' : 'Face ID removed.', 'warning');
    closeModal();
    if (state.page === 'students') loadStudents(); else loadDepartments();
  } catch (err) { modalError(err.message); }
}

let _faceStream = null, _faceLoopId = null;
function stopFaceScanner() {
  if (_faceLoopId) { cancelAnimationFrame(_faceLoopId); _faceLoopId = null; }
  if (_faceStream) { _faceStream.getTracks().forEach(t => t.stop()); _faceStream = null; }
  const box = document.getElementById('face-box'), btn = document.getElementById('face-toggle-btn'), st = document.getElementById('cam-status');
  const ov = document.getElementById('face-overlay'), hud = document.getElementById('face-live-hud'), ring = document.getElementById('scanner-ring');
  if (ov) { const c = ov.getContext('2d'); c?.clearRect(0, 0, ov.width, ov.height); }
  if (hud) hud.style.display = 'none';
  if (ring && state.scanMode === 'face') ring.style.aspectRatio = '';
  if (box) box.classList.remove('live');
  if (st && state.scanMode === 'face') st.style.display = 'none';
  if (btn) btn.textContent = state.lang === 'ar' ? 'تشغيل كاميرا بصمة الوجه' : 'Start Face ID Camera';
}
async function toggleFaceScanner() {
  if (_faceStream) { stopFaceScanner(); return; }
  const ar = state.lang === 'ar';
  if (!state.activeLectureId) { toast(ar ? 'اختر محاضرة نشطة أولاً.' : 'Select an active lecture first.', 'warning'); return; }
  if (!navigator.mediaDevices?.getUserMedia) { toast(ar ? 'الكاميرا غير مدعومة في هذا المتصفح.' : 'Camera API unavailable.', 'error'); return; }
  unlockScanAudio();
  const sel = document.getElementById('face-cam-sel'), video = document.getElementById('face-video'), overlay = document.getElementById('face-overlay');
  const box = document.getElementById('face-box'), btn = document.getElementById('face-toggle-btn'), st = document.getElementById('cam-status'), badge = document.getElementById('face-enrolled-badge');
  try {
    const lid = state.activeLectureId;
    if (st) { st.style.display = 'block'; st.textContent = ar ? 'جارٍ تشغيل الكاميرا وتحميل بصمات الشعبة...' : 'Starting camera & loading faces...'; st.style.color = '#38bdf8'; }
    // Load Face ID models and section face vectors IN PARALLEL with camera open
    const apiPromise = ensureFaceApi(msg => { if (st) st.textContent = msg; });
    const facesPromise = api(`/attendance/faces/${lid}`);
    apiPromise.catch(() => {}); facesPromise.catch(() => {});
    const devId = sel?.value;
    const constraints = devId
      ? { video: { deviceId: { exact: devId }, width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 } }, audio: false }
      : { video: { facingMode: { ideal: 'user' }, width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 } }, audio: false };
    let stream;
    try { stream = await navigator.mediaDevices.getUserMedia(constraints); }
    catch (_) { stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false }); }
    if (!document.getElementById('face-video') || state.page !== 'attendance' || state.scanMode !== 'face') {
      stream.getTracks().forEach(t => t.stop());
      return;
    }
    try {
      const vt = stream.getVideoTracks()[0];
      const caps = vt?.getCapabilities?.();
      const adv = {};
      if (caps?.focusMode?.includes('continuous')) adv.focusMode = 'continuous';
      if (caps?.exposureMode?.includes('continuous')) adv.exposureMode = 'continuous';
      if (caps?.whiteBalanceMode?.includes('continuous')) adv.whiteBalanceMode = 'continuous';
      if (Object.keys(adv).length) vt.applyConstraints({ advanced: [adv] }).catch(() => {});
    } catch (_) {}
    _faceStream = stream;
    _applyFaceScannerMirror(video, _faceStream);
    video.srcObject = _faceStream;
    await video.play();
    if (!_faceStream) return;
    if (video.videoWidth > 0 && video.videoHeight > 0) {
      const ringEl = document.getElementById('scanner-ring');
      if (ringEl) ringEl.style.aspectRatio = `${video.videoWidth} / ${video.videoHeight}`;
    }
    if (box) box.classList.add('live');
    if (btn) btn.textContent = ar ? 'إيقاف الكاميرا' : 'Stop Camera';
    setTimeout(() => document.getElementById('scanner-stage-card')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 80);
    _fillCameraSelect('face-cam-sel');

    const [, faceData] = await Promise.all([apiPromise, facesPromise]);
    if (!_faceStream) return;
    const enrolled = (faceData?.faces || []).map(f => ({
      student_id: f.student_id,
      student_number: f.student_number,
      full_name: f.full_name,
      vecs: (Array.isArray(f.descriptors) && f.descriptors.length ? f.descriptors : [f.descriptor]).map(v => new Float32Array(v)),
    }));
    if (badge) badge.textContent = ar ? `بصمات الشعبة: ${enrolled.length} / ${faceData?.enrolled_total ?? 0}` : `Enrolled: ${enrolled.length} / ${faceData?.enrolled_total ?? 0}`;
    if (!enrolled.length) {
      if (st) { st.textContent = ar ? 'لا توجد بصمات وجوه مسجّلة لهذه الشعبة بعد.' : 'No faces enrolled in this section.'; st.style.color = '#fbbf24'; }
      toast(ar ? 'سجّل بصمات وجوه الطلبة أولاً من قسم «الطلاب» أو داخل الشعبة.' : 'Enroll student faces first from Students page.', 'warning');
      return;
    }
    if (window._scanSnap?.lecture_status && window._scanSnap.lecture_status !== 'active') {
      const msg = ar ? 'المحاضرة لم تبدأ بعد — اضغط «بدء المحاضرة» لتسجيل الحضور' : 'Lecture not started — tap Start Session first';
      if (st) { st.textContent = msg; st.style.color = '#fbbf24'; }
      toast(msg, 'warning');
    } else if (st) {
      st.textContent = ar ? 'بصمة الوجه السريعة مفعّلة — قف أمام الكاميرا' : 'Fast Face ID active';
      st.style.color = '#34d399';
    }

    // Multi-scale classroom detection: 416 (balanced crowd), 608 (distant/small faces), 224 (ultra-close fast)
    const scaleOpts = [
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 416, scoreThreshold: 0.28 }),
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 608, scoreThreshold: 0.24 }),
      new window.faceapi.TinyFaceDetectorOptions({ inputSize: 224, scoreThreshold: 0.30 }),
    ];
    let scaleIdx = 0, missStreak = 0, frameCount = 0, errStreak = 0;
    const scanCanvas = document.createElement('canvas');
    const scanCtx = scanCanvas.getContext('2d', { willReadFrequently: false });
    const ctx = overlay ? overlay.getContext('2d') : null;
    const checkedIds = new Set(
      (window._scanSnap?.feed || [])
        .filter(x => (x.status === 'present' || x.status === 'late') && x.student_id)
        .map(x => x.student_id)
    );
    const descBufMap = new Map();
    let lastTick = 0, detectBusy = false, detectBusySince = 0;
    const INSTANT_THRESHOLD = 0.50;
    const CONFIRM_THRESHOLD = 0.58;
    const MIN_MARGIN = 0.032;
    const FACE_DEDUP_MS = 2500;

    const runDetect = async (opts) => {
      if (scanCanvas.width !== video.videoWidth || scanCanvas.height !== video.videoHeight) {
        scanCanvas.width = video.videoWidth;
        scanCanvas.height = video.videoHeight;
      }
      scanCtx.drawImage(video, 0, 0, scanCanvas.width, scanCanvas.height);
      try {
        return await window.faceapi.detectAllFaces(scanCanvas, opts).withFaceLandmarks(true).withFaceDescriptors();
      } catch (_) {
        const one = await window.faceapi.detectSingleFace(scanCanvas, opts).withFaceLandmarks(true).withFaceDescriptor();
        return one ? [one] : [];
      }
    };

    const faceLoop = (ts) => {
      if (!_faceStream) return;
      if (detectBusy && detectBusySince && ts - detectBusySince > 6000) {
        detectBusy = false;
        detectBusySince = 0;
      }
      if (!detectBusy && video.readyState >= 2 && video.videoWidth > 0 && video.currentTime > 0 && ts - lastTick >= 180) {
        lastTick = ts;
        detectBusy = true;
        detectBusySince = ts;
        frameCount += 1;
        // Periodically sweep at high-res 608 even when close faces exist so distant faces are caught too
        const activeIdx = (missStreak === 0 && frameCount % 4 === 0) ? 1 : scaleIdx;
        const activeOpts = scaleOpts[activeIdx];
        runDetect(activeOpts)
          .then(dets => {
            errStreak = 0;
            if (!_faceStream || !overlay || !ctx) return;
            if (overlay.width !== video.videoWidth || overlay.height !== video.videoHeight) {
              overlay.width = video.videoWidth;
              overlay.height = video.videoHeight;
              const ringEl = document.getElementById('scanner-ring');
              if (ringEl) ringEl.style.aspectRatio = `${video.videoWidth} / ${video.videoHeight}`;
            }
            ctx.clearRect(0, 0, overlay.width, overlay.height);
            const hudEl = document.getElementById('face-live-hud');
            if (hudEl) {
              hudEl.style.display = 'block';
              hudEl.textContent = ar ? `وجوه في الكادر: ${dets.length}` : `Faces: ${dets.length}`;
            }
            if (!dets.length) {
              missStreak += 1;
              // Rotate scale immediately on every missed frame so no face waits stuck on the wrong scale
              scaleIdx = (scaleIdx + 1) % scaleOpts.length;
              if (missStreak >= 3) descBufMap.clear();
              if (st && (!window._scanSnap?.lecture_status || window._scanSnap.lecture_status === 'active')) {
                st.textContent = ar ? 'بصمة الوجه مفعّلة — وجّه الوجه أمام الكاميرا' : 'Face ID active — look at the camera';
                st.style.color = '#34d399';
              }
              return;
            }
            missStreak = 0;
            // Lock onto whichever scale succeeded so same-distance crowd scanning stays blazing fast
            if (dets.length >= 2 && activeIdx === 1) scaleIdx = 1;
            else if (activeIdx !== 1 || scaleIdx === 1) scaleIdx = activeIdx;
            const seenInFrame = new Set();
            let statusHint = null;
            for (const d of dets) {
              let best = null, bestDist = Infinity, secondDist = Infinity;
              for (const cand of enrolled) {
                let minD = Infinity;
                for (const vec of cand.vecs) {
                  const dist = _euclidDist(d.descriptor, vec);
                  if (dist < minD) minD = dist;
                }
                if (minD < bestDist) { secondDist = bestDist; bestDist = minD; best = cand; }
                else if (minD < secondDist) { secondDist = minD; }
              }
              const boxR = d.detection.box;
              const isMirrored = video.classList.contains('cam-mirrored');
              const drawX = isMirrored ? (overlay.width - boxR.x - boxR.width) : boxR.x;
              const isConfident = best && bestDist <= CONFIRM_THRESHOLD && (secondDist === Infinity || (secondDist - bestDist) >= MIN_MARGIN);
              const alreadyDone = isConfident && checkedIds.has(best.student_id);
              ctx.lineWidth = 3;
              ctx.strokeStyle = alreadyDone ? '#38bdf8' : (isConfident ? '#34d399' : '#fbbf24');
              ctx.strokeRect(drawX, boxR.y, boxR.width, boxR.height);
              const rawPct = Number.isFinite(bestDist) ? Math.max(0, Math.min(99, Math.round((1 - bestDist) * 100))) : 0;
              const label = alreadyDone
                ? `✓ ${best.full_name}`
                : (isConfident ? `${best.full_name} (${rawPct}%)` : (ar ? `غير متطابق (${rawPct}%)` : `Unknown (${rawPct}%)`));
              ctx.font = 'bold 17px "Segoe UI", Tahoma, sans-serif';
              const tw = ctx.measureText(label).width + 18;
              const lblX = Math.max(0, Math.min(overlay.width - tw, drawX));
              ctx.fillStyle = alreadyDone ? 'rgba(56,189,248,0.92)' : (isConfident ? 'rgba(16,185,129,0.92)' : 'rgba(245,158,11,0.92)');
              ctx.fillRect(lblX, Math.max(0, boxR.y - 30), tw, 28);
              ctx.fillStyle = '#0b1120';
              ctx.fillText(label, lblX + 9, Math.max(19, boxR.y - 10));

              if (alreadyDone) {
                statusHint = { text: ar ? `✓ تم تسجيل حضور ${best.full_name} مسبقاً` : `✓ ${best.full_name} already checked in`, color: '#38bdf8' };
              } else if (!isConfident) {
                if (!statusHint) {
                  statusHint = { text: ar ? `تم اكتشاف وجه — لم يتطابق (النسبة ${rawPct}%) · اقترب أو حسّن الإضاءة` : `Face detected — no match (${rawPct}%)`, color: '#fbbf24' };
                }
              } else {
                seenInFrame.add(best.student_id);
                let vecArr = null;
                if (bestDist <= INSTANT_THRESHOLD) {
                  vecArr = Array.from(d.descriptor, x => Math.round(x * 100000) / 100000);
                  descBufMap.delete(best.student_id);
                } else {
                  const buf = descBufMap.get(best.student_id) || [];
                  buf.push(d.descriptor);
                  if (buf.length >= 2) {
                    const avg = new Array(128).fill(0);
                    for (const sp of buf) { for (let k = 0; k < 128; k++) avg[k] += sp[k]; }
                    vecArr = avg.map(x => Math.round((x / buf.length) * 100000) / 100000);
                    descBufMap.delete(best.student_id);
                  } else {
                    descBufMap.set(best.student_id, buf);
                    statusHint = { text: ar ? `جارٍ تأكيد ${best.full_name}...` : `Confirming ${best.full_name}...`, color: '#38bdf8' };
                  }
                }
                if (vecArr) {
                  const dedupKey = `face:${best.student_id}`;
                  const now = Date.now();
                  const prev = _recentScans.get(dedupKey);
                  if (!prev || now - prev >= FACE_DEDUP_MS) {
                    _recentScans.set(dedupKey, now);
                    api('/attendance/scan-face', { method: 'POST', body: { lecture_id: lid, descriptor: vecArr } })
                      .then(res => {
                        if (res && (res.ok || res.outcome === 'duplicate')) {
                          checkedIds.add(best.student_id);
                        }
                        showScanOutcome(res, lid);
                      })
                      .catch(err => {
                        if (_isNetworkError(err)) {
                          checkedIds.add(best.student_id);
                          _enqueueOfflineScan({ method: 'face', lecture_id: lid, descriptor: vecArr });
                        } else {
                          _recentScans.delete(dedupKey);
                          const msg = err?.message || (ar ? 'تعذّر تسجيل بصمة الوجه.' : 'Face scan failed.');
                          const resBox = document.getElementById('sc-result');
                          if (resBox) resBox.innerHTML = `<b style="color:var(--danger)">${esc(msg)}</b>`;
                          if (st) { st.textContent = msg; st.style.color = '#f87171'; }
                          toast(msg, 'error');
                        }
                      });
                  }
                }
              }
            }
            for (const key of descBufMap.keys()) {
              if (!seenInFrame.has(key)) descBufMap.delete(key);
            }
            if (st && statusHint) {
              st.textContent = statusHint.text;
              st.style.color = statusHint.color;
            }
          })
          .catch(err => {
            errStreak += 1;
            if (errStreak >= 3 && st) {
              st.textContent = ar ? `خطأ في محرك الوجه: ${err?.message || 'أعد تشغيل الكاميرا'}` : `Face engine error: ${err?.message || 'Restart camera'}`;
              st.style.color = '#f87171';
            }
          })
          .finally(() => { detectBusy = false; detectBusySince = 0; });
      }
      if (!_faceStream) return;
      _faceLoopId = requestAnimationFrame(faceLoop);
    };
    _faceLoopId = requestAnimationFrame(faceLoop);
  } catch (err) {
    stopFaceScanner();
    toast(err.message || (ar ? 'تعذّر تشغيل بصمة الوجه.' : 'Face ID error'), 'error');
  }
}

let _nfcAbort = null;
const _recentScans = window._recentScans = new Map();
const _SCAN_DEDUP_MS = 1800;

function unlockScanAudio() {
  try {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    const ctx = window._vaiAudio || (window._vaiAudio = new AC());
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
  } catch (_) {}
}
function _shouldSkipScan(key) {
  if (!key) return true;
  const now = Date.now();
  const last = _recentScans.get(key);
  if (last && now - last < _SCAN_DEDUP_MS) return true;
  _recentScans.set(key, now);
  if (_recentScans.size > 160) {
    for (const [k, t] of _recentScans) {
      if (now - t > _SCAN_DEDUP_MS * 2) _recentScans.delete(k);
    }
  }
  return false;
}
function _renderScanStatsAndFeed() {
  const s = window._scanSnap;
  const ar = state.lang === 'ar';
  const chipsEl = document.getElementById('sc-recent-chips');
  if (!s) {
    if (chipsEl) chipsEl.innerHTML = '';
    return;
  }
  const statsEl = document.getElementById('sc-stats');
  if (statsEl) {
    statsEl.innerHTML = `
      <div class="scanner-kpi-tile"><div class="scanner-kpi-num" style="color:var(--emerald)">${s.present}</div><div class="scanner-kpi-lbl">${ar ? 'حاضر' : 'Present'}</div></div>
      <div class="scanner-kpi-tile"><div class="scanner-kpi-num" style="color:var(--amber)">${s.late}</div><div class="scanner-kpi-lbl">${ar ? 'متأخر' : 'Late'}</div></div>
      <div class="scanner-kpi-tile"><div class="scanner-kpi-num" style="color:var(--cyan)">${s.remaining}</div><div class="scanner-kpi-lbl">${ar ? 'المتبقي' : 'Left'}</div></div>
      <div class="scanner-kpi-tile"><div class="scanner-kpi-num">${s.enrolled}</div><div class="scanner-kpi-lbl">${ar ? 'الإجمالي' : 'Total'}</div></div>`;
  }
  const feed = Array.isArray(s.feed) ? s.feed : [];
  if (chipsEl) {
    const recent = feed.filter(r => r.status === 'present' || r.status === 'late').slice(0, 5);
    chipsEl.innerHTML = recent.map((r, i) =>
      `<span class="scan-recent-chip${i === 0 ? ' latest' : ''}">✓ ${esc(r.student)} <span class="rc-time">${esc(String(r.time || '').slice(11, 16))}</span></span>`
    ).join('');
  }
  const feedEl = document.getElementById('sc-feed');
  if (feedEl) {
    const justIn = !!window._scanFeedJustIn;
    window._scanFeedJustIn = false;
    const stLbl = st => ar ? ({ present: 'حاضر', late: 'متأخر', excused: 'مجاز', absent: 'غائب' }[st] || st) : st;
    if (!feed.length) {
      feedEl.innerHTML = `<div class="muted" style="text-align:center;padding:34px 16px;font-size:13.5px">${ar ? 'لا توجد عمليات تسجيل حضور بعد — ستظهر الأسماء هنا فور المسح ويكون الأحدث في الأعلى.' : 'No check-ins yet. Names appear here newest-first.'}</div>`;
      return;
    }
    const totalShown = feed.length;
    feedEl.innerHTML = feed.slice(0, 100).map((r, i) => {
      const isLatest = i === 0;
      const isLate = r.status === 'late';
      const t = String(r.time || '');
      const hhmm = t.length >= 16 ? t.slice(11, 16) : t;
      const cls = `sc-feed-item${isLatest ? ' is-latest' : ''}${isLate ? ' is-late' : ''}${isLatest && justIn ? ' just-in' : ''}`;
      return `<div class="${cls}" role="listitem">
        <div class="sc-feed-lead">
          <span class="sc-feed-rank">${isLatest ? '✓' : (totalShown - i)}</span>
          <div style="min-width:0;flex:1">
            <div class="sc-feed-name" title="${esc(r.student)}">${esc(r.student)}</div>
            <div class="sc-feed-sub">
              ${isLatest ? `<span style="color:${isLate ? 'var(--amber)' : 'var(--emerald)'};font-weight:700">${ar ? 'الأحدث الآن' : 'Just checked in'}</span>` : `<span>#${totalShown - i}</span>`}
            </div>
          </div>
        </div>
        <div class="sc-feed-aside">
          <span class="badge b-${esc(r.status)}">${esc(stLbl(r.status))}</span>
          <span class="sc-feed-time mono">${esc(hhmm)}</span>
        </div>
      </div>`;
    }).join('');
    if (justIn) feedEl.scrollTop = 0;
  }
}

function stopNfcReader() {
  if (_nfcAbort) { try { _nfcAbort.abort(); } catch (_) {} _nfcAbort = null; }
  const btn = document.getElementById('nfc-toggle-btn');
  if (btn) btn.textContent = state.lang === 'ar' ? 'تفعيل قارئ NFC بالهاتف' : 'Start Phone NFC';
}
async function toggleNfcReader() {
  const ar = state.lang === 'ar';
  unlockScanAudio();
  if (_nfcAbort) { stopNfcReader(); return; }
  if (!('NDEFReader' in window)) {
    toast(ar ? 'متصفح هذا الجهاز لا يدعم Web NFC المباشر (يعمل على Android Chrome، أو استخدم قارئ NFC USB أدناه).' : 'Web NFC requires Android Chrome; use USB NFC input below.', 'warning');
    document.getElementById('nfc-scan-in')?.focus();
    return;
  }
  try {
    _nfcAbort = new AbortController();
    const ndef = new NDEFReader();
    await ndef.scan({ signal: _nfcAbort.signal });
    const btn = document.getElementById('nfc-toggle-btn');
    if (btn) btn.textContent = ar ? 'إيقاف قارئ NFC' : 'Stop NFC Reader';
    toast(ar ? 'وضع القراءة السريعة NFC مفعّل — مرّر بطاقات الطلبة تباعًا.' : 'Rapid NFC active — tap student cards.', 'success');
    ndef.onreading = ev => {
      let txt = '';
      try {
        for (const rec of (ev.message?.records || [])) {
          if (rec.recordType === 'text') {
            txt = new TextDecoder(rec.encoding || 'utf-8').decode(rec.data);
            break;
          }
        }
      } catch (_) {}
      triggerNfcScan(ev.serialNumber || '', txt);
    };
    ndef.onreadingerror = () => {
      const msg = ar ? 'هذه البطاقة مشفّرة أو ليست بصيغة NDEF (مثل الهوية الوطنية أو بطاقات البنك) — متصفح الهاتف يقرأ فقط بطاقات NFC القياسية (NTAG)، أما القارئ الخارجي USB فيقرأ جميع البطاقات.' : 'Card is encrypted or non-NDEF. Phone browser reads NDEF tags (NTAG); use a USB NFC reader for raw UIDs.';
      const ring = document.getElementById('scanner-ring'), head = document.getElementById('sc-head'), sub = document.getElementById('sc-sub');
      setRingState(ring, 'state-warning');
      if (head) { head.textContent = ar ? 'بطاقة غير مدعومة عبر المتصفح' : 'Unsupported NFC Card'; head.style.color = 'var(--amber)'; }
      if (sub) sub.textContent = msg;
      toast(msg, 'warning');
    };
  } catch (err) {
    stopNfcReader();
    toast(err.message || 'NFC error', 'error');
  }
}
function triggerNfcScan(forcedUid = null, forcedPayload = '') {
  const ar = state.lang === 'ar';
  if (!state.activeLectureId) { toast(ar ? 'اختر محاضرة أولًا.' : 'Select a lecture first.', 'warning'); return; }
  unlockScanAudio();
  const inp = document.getElementById('nfc-scan-in');
  const uid = (forcedUid !== null ? forcedUid : (inp?.value || '')).trim();
  const payload = (forcedPayload || '').trim();
  if (inp && forcedUid === null) { inp.value = ''; inp.focus(); }
  if (!uid && !payload) return;
  const dedupKey = `nfc:${payload || uid}`;
  if (_shouldSkipScan(dedupKey)) return;
  const ring = document.getElementById('scanner-ring'), head = document.getElementById('sc-head');
  setRingState(ring, 'state-scanning');
  if (head) { head.textContent = ar ? 'جارٍ التحقق...' : 'Verifying...'; head.style.color = 'var(--violet)'; }
  const lid = state.activeLectureId;
  api('/attendance/scan-nfc', { method: 'POST', body: { lecture_id: lid, nfc_uid: uid, qr_payload: payload } })
    .then(res => showScanOutcome(res, lid))
    .catch(err => {
      if (_isNetworkError(err)) {
        _enqueueOfflineScan({ method: 'nfc', lecture_id: lid, nfc_uid: uid, qr_payload: payload });
      } else {
        _recentScans.delete(dedupKey);
        toast(err.message, 'error');
      }
    });
}

let _camStream = null, _camLoopId = null, _qrDetector = null;
async function populateCameraList() {
  const sel = document.getElementById('cam-sel');
  if (!sel || !navigator.mediaDevices?.enumerateDevices) return;
  try {
    const devs = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput');
    if (devs.length) {
      const cur = sel.value;
      sel.innerHTML = `<option value="">Default Camera (Laptop / USB)</option>` + devs.map((d, i) =>
        `<option value="${esc(d.deviceId)}" ${cur===d.deviceId?'selected':''}>${esc(d.label || ('Camera ' + (i + 1)))}</option>`
      ).join('');
    }
  } catch (_) {}
}
function stopQrCamera() {
  if (_camLoopId) { cancelAnimationFrame(_camLoopId); _camLoopId = null; }
  if (_camStream) { _camStream.getTracks().forEach(t => t.stop()); _camStream = null; }
  const box = document.getElementById('cam-box'), btn = document.getElementById('cam-toggle-btn'), st = document.getElementById('cam-status');
  if (box) box.classList.remove('live');
  if (st) st.style.display = 'none';
  if (btn) btn.textContent = state.lang === 'ar' ? 'فتح كاميرا QR' : 'Start Camera QR';
}
async function toggleQrCamera() {
  if (_camStream) { stopQrCamera(); return; }
  if (!navigator.mediaDevices?.getUserMedia) { toast('Camera API is not available in this browser.', 'error'); return; }
  unlockScanAudio();
  const sel = document.getElementById('cam-sel'), video = document.getElementById('qr-video'), canvas = document.getElementById('qr-canvas'), box = document.getElementById('cam-box'), btn = document.getElementById('cam-toggle-btn'), st = document.getElementById('cam-status');
  try {
    const devId = sel?.value;
    const constraints = devId
      ? { video: { deviceId: { exact: devId }, width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 } }, audio: false }
      : { video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 } }, audio: false };
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia(constraints);
    } catch (_) {
      stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    }
    if (!document.getElementById('qr-video') || state.page !== 'attendance') {
      stream.getTracks().forEach(t => t.stop());
      return;
    }
    // Try continuous autofocus when supported for instant QR lock
    try {
      const vt = stream.getVideoTracks()[0];
      const caps = vt?.getCapabilities?.();
      if (caps?.focusMode?.includes('continuous')) {
        vt.applyConstraints({ advanced: [{ focusMode: 'continuous' }] }).catch(() => {});
      }
    } catch (_) {}
    _camStream = stream;
    video.srcObject = _camStream;
    await video.play();
    if (!_camStream) return;
    if (box) box.classList.add('live');
    if (btn) btn.textContent = state.lang === 'ar' ? 'إيقاف الكاميرا' : 'Stop Camera';
    setTimeout(() => document.getElementById('scanner-stage-card')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 80);
    const ar = state.lang === 'ar';

    // Prefer GPU/native BarcodeDetector (~3-8ms/frame); fall back to tuned jsQR (~25-40ms/frame)
    let useNative = false;
    if (typeof window.BarcodeDetector === 'function') {
      try {
        if (!_qrDetector) {
          const fmts = await window.BarcodeDetector.getSupportedFormats?.();
          if (!fmts || fmts.includes('qr_code')) {
            _qrDetector = new window.BarcodeDetector({ formats: ['qr_code'] });
          }
        }
        if (_qrDetector) useNative = true;
      } catch (_) { _qrDetector = null; }
    }
    if (st) {
      st.style.display = 'block';
      st.textContent = ar ? (useNative ? 'المسح الفائق مفعّل — مرّر بطاقات QR...' : 'المسح السريع مفعّل — مرّر بطاقات QR...') : (useNative ? 'Turbo QR active — hold cards...' : 'Fast QR active — hold cards...');
    }
    if (!useNative) {
      await ensureJsQR();
      if (!_camStream) return;
    }
    populateCameraList();

    const ctx = useNative ? null : canvas.getContext('2d', { willReadFrequently: true });
    let lastTick = 0, detectBusy = false, frameCount = 0;
    const scanFrame = (ts) => {
      if (!_camStream) return;
      if (video.readyState >= 2 && video.videoWidth > 0) {
        if (useNative && _qrDetector && !detectBusy && ts - lastTick >= 28) {
          lastTick = ts;
          detectBusy = true;
          _qrDetector.detect(video).then(codes => {
            if (codes && codes.length) {
              for (const c of codes) {
                const val = (c.rawValue || '').trim();
                if (val) dispatchQrInstant(val, st);
              }
            }
          }).catch(() => { useNative = false; }).finally(() => { detectBusy = false; });
        } else if (!useNative && typeof window.jsQR === 'function' && ts - lastTick >= 40) {
          lastTick = ts;
          frameCount++;
          const scale = Math.min(1, 480 / video.videoWidth);
          const w = Math.round(video.videoWidth * scale), h = Math.round(video.videoHeight * scale);
          if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
          ctx.drawImage(video, 0, 0, w, h);
          const img = ctx.getImageData(0, 0, w, h);
          const hit = window.jsQR(img.data, w, h, { inversionAttempts: (frameCount % 10 === 0) ? 'attemptBoth' : 'dontInvert' });
          if (hit && hit.data) {
            const val = hit.data.trim();
            if (val) dispatchQrInstant(val, st);
          }
        }
      }
      if (!_camStream) return;
      _camLoopId = requestAnimationFrame(scanFrame);
    };
    _camLoopId = requestAnimationFrame(scanFrame);
  } catch (err) {
    stopQrCamera();
    toast((state.lang === 'ar' ? 'تعذّر الوصول إلى الكاميرا: ' : 'Camera access denied or unavailable: ') + err.message, 'error');
  }
}

function dispatchQrInstant(val, st) {
  const dedupKey = `qr:${val}`;
  if (_shouldSkipScan(dedupKey)) return;
  if (st) {
    st.textContent = (state.lang === 'ar' ? 'تم التقاط البطاقة!' : 'Captured!');
    st.style.color = '#34d399';
  }
  triggerQrScan(val, dedupKey);
}

function triggerQrScan(forcedCode = null, dedupKey = null) {
  const inp = document.getElementById('qr-scan-in');
  const code = (forcedCode !== null ? forcedCode : (inp?.value || '')).trim();
  if (!code) return;
  if (inp) inp.value = '';
  const lid = state.activeLectureId;
  if (!lid) return;
  const key = dedupKey || `qr:${code}`;
  api('/attendance/scan-qr', { method: 'POST', body: { lecture_id: lid, qr_payload: code } })
    .then(res => showScanOutcome(res, lid))
    .catch(err => {
      if (_isNetworkError(err)) {
        _enqueueOfflineScan({ method: 'qr', lecture_id: lid, qr_payload: code });
      } else {
        _recentScans.delete(key);
        toast(err.message, 'error');
      }
    });
}

function setRingState(el, st) {
  if (!el) return;
  const base = el.classList.contains('cam-frame-wrap') ? 'cam-frame-wrap' : 'scanner-ring';
  el.className = `${base} ${st}`;
}

function playScanTone(kind) {
  try {
    if (navigator.vibrate) {
      if (kind === 'success') navigator.vibrate(35);
      else if (kind === 'late') navigator.vibrate([25, 35, 25]);
      else if (kind === 'duplicate') navigator.vibrate([30, 50, 30]);
      else if (kind === 'warning') navigator.vibrate([50, 40, 50]);
      else navigator.vibrate([110, 40, 110]);
    }
  } catch (_) {}
  if (state.soundMuted) return;
  try {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    const ctx = window._vaiAudio || (window._vaiAudio = new AC());
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
    const profiles = {
      success:   { type: 'sine',     notes: [659, 988, 1319], step: 0.055, dur: 0.11, gain: 0.13 },
      late:      { type: 'triangle', notes: [587, 659],       step: 0.085, dur: 0.13, gain: 0.11 },
      duplicate: { type: 'sine',     notes: [523, 523],       step: 0.095, dur: 0.08, gain: 0.10 },
      warning:   { type: 'triangle', notes: [440, 349],       step: 0.090, dur: 0.12, gain: 0.12 },
      error:     { type: 'sawtooth', notes: [240, 180],       step: 0.110, dur: 0.14, gain: 0.08 },
    };
    const p = profiles[kind] || profiles.error;
    p.notes.forEach((f, idx) => {
      const osc = ctx.createOscillator(), g = ctx.createGain();
      osc.type = p.type;
      osc.frequency.value = f;
      const t0 = ctx.currentTime + idx * p.step;
      g.gain.setValueAtTime(0.001, t0);
      g.gain.exponentialRampToValueAtTime(p.gain, t0 + 0.012);
      g.gain.exponentialRampToValueAtTime(0.001, t0 + p.dur);
      osc.connect(g);
      g.connect(ctx.destination);
      osc.start(t0);
      osc.stop(t0 + p.dur + 0.01);
    });
  } catch (_) {}
}

function localizeScanResult(res) {
  if (state.lang !== 'ar') return { title: res.title, message: res.message, status: res.status || '' };
  const titles = {
    success: 'تم تسجيل الحضور بنجاح',
    duplicate: 'تم تسجيل الحضور مسبقًا',
    not_assigned: 'الطالب غير مسجل في هذه الشعبة',
    not_found: 'الطالب غير موجود',
    inactive: 'حساب الطالب غير نشط',
    no_session: 'لا توجد جلسة محاضرة نشطة',
  };
  const stMap = { present: 'حاضر', late: 'متأخر', absent: 'غائب' };
  let msg = res.message || '';
  if (res.outcome === 'duplicate') {
    const t = res.recorded_at ? String(res.recorded_at).slice(11, 16) : (msg.match(/\d{2}:\d{2}/)?.[0] || '');
    msg = t ? `تم تسجيل الحضور مسبقًا الساعة ${t}.` : 'تم تسجيل حضور هذا الطالب مسبقًا في هذه المحاضرة.';
  } else if (res.outcome === 'not_assigned') {
    msg = res.student && res.lecture
      ? `${res.student.full_name} ينتمي إلى الشعبة ${res.student.section} وليس الشعبة ${res.lecture.section}.`
      : 'هذا الطالب مسجل في شعبة أخرى.';
  } else if (res.outcome === 'not_found') {
    msg = msg.includes('QR') ? 'رمز QR غير صالح أو غير مرتبط بأي طالب.' : (msg.includes('face') ? 'لم يتم العثور على بصمة وجه مطابقة في هذه الشعبة.' : 'هذه البطاقة غير مرتبطة بأي طالب.');
  } else if (res.outcome === 'no_session') {
    msg = 'ابدأ جلسة المحاضرة أولًا قبل تسجيل الحضور.';
  } else if (res.outcome === 'inactive') {
    msg = 'حالة الطالب غير نشطة حاليًا.';
  } else if (res.outcome === 'success') {
    msg = res.status === 'late' ? 'حضور متأخر' : 'في الوقت المحدد';
  }
  return { title: titles[res.outcome] || res.title, message: msg, status: stMap[res.status] || res.status || '' };
}

function showScanOutcome(res, expectedLectureId = null) {
  if (expectedLectureId && state.activeLectureId !== expectedLectureId) return;
  const ring = document.getElementById('scanner-ring'), head = document.getElementById('sc-head'), sub = document.getElementById('sc-sub'), box = document.getElementById('sc-result');
  const st = document.getElementById('cam-status');
  const ar = state.lang === 'ar';
  const loc = localizeScanResult(res);
  if (res.ok) {
    playScanTone(res.status === 'late' ? 'late' : 'success');
    setRingState(ring, 'state-success');
    if (head) { head.textContent = ar ? 'تم التحقق بنجاح' : 'SUCCESS'; head.style.color = 'var(--emerald)'; }
    if (sub) sub.textContent = `${res.student.full_name} · ${loc.status}`;
    if (box) {
      box.className = 'scan-result-hero is-success';
      void box.offsetWidth;
      box.classList.add('pop');
      box.innerHTML = `<div><div class="scan-hero-name" style="color:${res.status === 'late' ? 'var(--amber)' : 'var(--emerald)'}">✓ ${esc(res.student.full_name)}</div><div class="scan-hero-meta">${ar ? 'تم تسجيل الحضور بنجاح' : 'Checked in'} · ${esc(res.student.student_number)} · ${esc(res.student.section)}</div></div><span class="badge b-${esc(res.status || 'present')} scan-hero-badge">${esc(loc.status)}</span>`;
    }
    if (st) { st.textContent = `✓ ${res.student.full_name}`; st.style.color = '#34d399'; }
    // Instant local counter & feed update (zero extra HTTP round-trip!)
    if (window._scanSnap && (!window._scanSnap.lecture_id || window._scanSnap.lecture_id === (res.lecture?.id || state.activeLectureId))) {
      if (res.status === 'late') window._scanSnap.late += 1;
      else window._scanSnap.present += 1;
      if (window._scanSnap.remaining > 0) window._scanSnap.remaining -= 1;
      window._scanSnap.feed.unshift({
        student: res.student.full_name,
        time: res.recorded_at || new Date().toISOString(),
        status: res.status || 'present',
      });
      window._scanFeedJustIn = true;
      _renderScanStatsAndFeed();
    }
  } else if (['duplicate','not_assigned','inactive'].includes(res.outcome)) {
    playScanTone(res.outcome === 'duplicate' ? 'duplicate' : 'warning');
    setRingState(ring, 'state-warning');
    if (head) { head.textContent = loc.title; head.style.color = 'var(--amber)'; }
    if (sub) sub.textContent = loc.message;
    if (box) {
      box.className = 'scan-result-hero is-warning';
      void box.offsetWidth;
      box.classList.add('pop');
      const stuName = res.student?.full_name ? `<div class="scan-hero-name" style="color:var(--amber)">${esc(res.student.full_name)}</div>` : '';
      box.innerHTML = `<div>${stuName}<div class="scan-hero-meta" style="color:var(--amber);font-weight:700">${esc(loc.title)} — ${esc(loc.message)}</div></div>`;
    }
    if (st) { st.textContent = loc.title; st.style.color = '#fbbf24'; }
  } else {
    playScanTone('error');
    setRingState(ring, 'state-error');
    if (head) { head.textContent = loc.title; head.style.color = 'var(--danger)'; }
    if (sub) sub.textContent = loc.message;
    if (box) {
      box.className = 'scan-result-hero is-error';
      void box.offsetWidth;
      box.classList.add('pop');
      box.innerHTML = `<div><div class="scan-hero-name" style="color:var(--danger);font-size:17px">${esc(loc.title)}</div><div class="scan-hero-meta">${esc(loc.message)}</div></div>`;
    }
    if (st) { st.textContent = loc.title; st.style.color = '#f87171'; }
  }
  if (window._scanResetTimer) clearTimeout(window._scanResetTimer);
  const wasNoSession = res.outcome === 'no_session';
  window._scanResetTimer = setTimeout(() => {
    const rEl = document.getElementById('scanner-ring'), hEl = document.getElementById('sc-head'), stEl = document.getElementById('cam-status');
    if (rEl && hEl) {
      if (wasNoSession) {
        setRingState(rEl, 'state-idle');
        hEl.textContent = ar ? 'الجلسة لم تبدأ بعد' : 'Session Not Started';
        hEl.style.color = 'var(--muted)';
      } else {
        setRingState(rEl, 'state-ready');
        hEl.textContent = state.scanMode === 'camera' ? (ar ? 'جاهز لمسح البطاقة التالية' : 'Ready for Next Card')
          : (state.scanMode === 'face' ? (ar ? 'جاهز للتعرف على الطالب التالي' : 'Ready for Next Face')
          : (ar ? 'جاهز لقراءة البطاقة التالية' : 'Ready for Next NFC Tap'));
        hEl.style.color = 'var(--cyan)';
      }
    }
    if (stEl && _camStream) {
      stEl.textContent = ar ? 'جاهز — مرّر البطاقة التالية...' : 'Ready — hold next card...';
      stEl.style.color = '#38bdf8';
    }
  }, 450);
}

async function renderAttendanceRecords() {
  const host = document.getElementById('att-body');
  const isStu = state.user?.role === 'Student';
  const ar = state.lang === 'ar';
  const [subs, secs] = await Promise.all([api('/subjects').catch(()=>[]), isStu ? Promise.resolve([]) : api('/sections').catch(()=>[])]);
  const today = _localDateISO(0);
  const d30 = _localDateISO(-30);
  host.innerHTML = `
    <div class="glass toolbar" style="margin-bottom:12px">
      <input id="ar-q" placeholder="${isStu ? (ar ? 'ابحث باسم المادة أو الرمز...' : 'Search by subject name or code...') : 'Search student, ID or subject...'}" oninput="filterAttendanceRecords()"/>
      <input id="ar-from" type="date" value="${d30}" onchange="filterAttendanceRecords()"/>
      <input id="ar-to" type="date" value="${today}" onchange="filterAttendanceRecords()"/>
      <select id="ar-sub" onchange="filterAttendanceRecords()"><option value="">${ar ? 'كل المواد' : 'All Subjects'}</option>${subs.map(s=>`<option value="${s.id}">${esc(s.label)}</option>`).join('')}</select>
      ${!isStu ? `<select id="ar-sec" onchange="filterAttendanceRecords()"><option value="">All Sections</option>${secs.map(s=>`<option value="${s.id}">${esc(s.label)}</option>`).join('')}</select>` : ''}
      <select id="ar-st" onchange="filterAttendanceRecords()"><option value="">${ar ? 'كل الحالات' : 'All Statuses'}</option><option value="present">${ar ? 'حاضر' : 'Present'}</option><option value="late">${ar ? 'متأخر' : 'Late'}</option><option value="excused">${ar ? 'مجاز' : 'Excused'}</option><option value="absent">${ar ? 'غائب' : 'Absent'}</option></select>
    </div>
    <div id="ar-table-host"></div>`;
  await filterAttendanceRecords();
}
async function updateAttendanceStatus(id, status) {
  try {
    await api(`/attendance/${id}`, { method: 'PUT', body: { status } });
    toast('Updated.', 'success');
    filterAttendanceRecords();
  } catch (e) { toast(e.message, 'error'); }
}
async function deleteAttendanceRecord(id) {
  if (!(await vaiConfirm(state.lang === 'ar' ? 'هل أنت متأكد من حذف سجل الحضور هذا؟' : 'Delete this attendance record?'))) return;
  try {
    await api(`/attendance/${id}`, { method: 'DELETE' });
    toast('Deleted.', 'warning');
    filterAttendanceRecords();
  } catch (e) { toast(e.message, 'error'); }
}
async function filterAttendanceRecords() {
  const ar = state.lang === 'ar';
  const can = hasPerm('manage_attendance');
  const qs = new URLSearchParams({
    search: document.getElementById('ar-q')?.value || '',
    date_from: document.getElementById('ar-from')?.value || '',
    date_to: document.getElementById('ar-to')?.value || '',
    subject_id: document.getElementById('ar-sub')?.value || '',
    section_id: document.getElementById('ar-sec')?.value || '',
    status: document.getElementById('ar-st')?.value || '',
  });
  const rows = await api('/attendance?' + qs.toString());
  const host = document.getElementById('ar-table-host');
  if (!rows.length) {
    host.innerHTML = `<div class="glass empty-state" style="padding:36px 20px">${icon('attendance', 34)}<div class="muted">${ar ? 'لا توجد سجلات حضور مطابقة للتصفية.' : 'No attendance records match the filters.'}</div></div>`;
    return;
  }
  host.innerHTML = `<div class="record-list" role="list">
    ${rows.map(r => {
      const nxt = r.status === 'present' ? 'late' : 'present';
      const nxtLbl = ar ? (nxt === 'late' ? 'متأخر' : 'حاضر') : `Mark ${nxt}`;
      const init = (r.student || 'S').trim().slice(0, 1).toUpperCase();
      const mIcon = r.method === 'nfc' ? 'nfc' : r.method === 'qr' ? 'camera' : 'attendance';
      return `<div class="glass record-row st-${esc(r.status)}" role="listitem">
        <div class="record-lead">
          <div class="record-avatar">${esc(init)}</div>
          <div class="record-main">
            <div class="record-title-row">
              <span class="record-title">${esc(r.student)}</span>
              <code class="mono" style="font-size:11.8px;color:var(--cyan)">${esc(r.student_number)}</code>
              <span class="badge b-${esc(r.status)}">${esc(ar ? (AR_DICT[r.status] || r.status) : r.status)}</span>
            </div>
            <div class="record-meta">
              <span class="meta-chip">${icon('subjects', 13)} <b style="color:var(--text-2)">${esc(r.subject_code)}</b></span>
              <span class="meta-chip">${icon('sections', 13)} ${esc(r.section)}</span>
              <span class="meta-chip">${icon('calendar', 13)} <span class="mono">${esc(r.date)} · ${esc(String(r.time).slice(11,16))}</span></span>
              <span class="meta-chip">${icon(mIcon, 13)} ${esc(ar ? (AR_DICT[r.method] || r.method) : r.method)}</span>
            </div>
          </div>
        </div>
        ${can ? `<div class="record-aside"><div class="record-actions">
          <button type="button" class="btn btn-ghost btn-sm" onclick="updateAttendanceStatus(${r.id},'${nxt}')">${esc(nxtLbl)}</button>
          <button type="button" class="btn btn-ghost btn-sm" onclick="updateAttendanceStatus(${r.id},'excused')">${ar ? 'مجاز' : 'Excused'}</button>
          <button type="button" class="btn btn-danger btn-sm" onclick="deleteAttendanceRecord(${r.id})">${ar ? 'حذف' : 'Delete'}</button>
        </div></div>` : ''}
      </div>`;
    }).join('')}
  </div>`;
}

/* ---------- Reports Center & Excel Export ---------- */
function localizeReportText(v) {
  if (state.lang !== 'ar') return String(v ?? '');
  const s = String(v ?? '').trim();
  const map = {
    'Student Attendance Report': 'تقرير حضور الطلبة',
    'Section Attendance Report': 'تقرير حضور الشعب',
    'Subject Attendance Report': 'تقرير حضور المواد',
    'Daily Attendance Report': 'تقرير الحضور اليومي',
    'Monthly Attendance Report': 'تقرير الحضور الشهري',
    'Absence Report': 'تقرير الغيابات',
    'Attendance Percentage Report': 'تقرير نسب الحضور',
    'All Time': 'كل الفترات',
    'Total Attended': 'إجمالي الحضور',
    'Total Absences': 'إجمالي الغيابات',
    'Overall Rate': 'النسبة العامة',
    'Days': 'الأيام',
    'Months': 'الأشهر',
    'Enrolled': 'المسجّلون',
    'Total Lectures': 'إجمالي المحاضرات',
    'Absences': 'الغيابات',
    'Attendance %': 'نسبة الحضور %',
    'Standing': 'التقييم',
    'Attended': 'الحضور',
    'Expected': 'المتوقع',
    'Total': 'الإجمالي',
    'Month': 'الشهر',
    'Normal': 'طبيعي',
    'Good Standing': 'منتظم',
    'Below Threshold': 'دون الحد الأدنى',
    'Warning': 'إنذار',
  };
  return map[s] || AR_DICT[s] || s;
}
async function loadReports() {
  const ar = state.lang === 'ar';
  const el = document.getElementById('page-reports'), canXls = hasPerm('export_excel');
  const type = window._repType || 'student';
  const rep = await api(`/reports?type=${type}`);
  el.innerHTML = `<div class="page-header"><div><div class="page-title">Reports Center</div><div class="page-sub">${esc(localizeReportText(rep.title))} · ${esc(localizeReportText(rep.subtitle))}</div></div>
    ${canXls ? `<div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn" href="/api/reports/excel-all" download>Export All Data (.xlsx)</a><a class="btn btn-primary" href="/api/reports/excel?type=${type}" download>Export Excel (.xlsx)</a></div>` : ''}</div>
    <div class="glass toolbar">
      <select style="max-width:280px" onchange="window._repType=this.value;loadReports()">${rep.types.map(([k, t]) => `<option value="${k}" ${k===type?'selected':''}>${esc(localizeReportText(t))}</option>`).join('')}</select>
    </div>
    <div class="kpi-grid${Object.keys(rep.summary).length === 4 ? ' cols-4' : ''}">${Object.entries(rep.summary).map(([k, v]) => `<div class="glass kpi-card" style="opacity:1;transform:none"><div class="kpi-label">${esc(localizeReportText(k))}</div><div class="kpi-val" style="font-size:22px;color:var(--cyan)">${esc(v)}</div></div>`).join('')}</div>
    <div class="glass table-card"><table><thead><tr>${rep.columns.map(c => `<th>${esc(localizeReportText(c))}</th>`).join('')}</tr></thead><tbody>
      ${rep.rows.map(r => `<tr>${r.map(v => `<td>${esc(localizeReportText(v))}</td>`).join('')}</tr>`).join('') || `<tr><td colspan="${rep.columns.length}" class="muted">${ar ? 'لا توجد بيانات لهذا التقرير بعد.' : 'No data for this report yet.'}</td></tr>`}
    </tbody></table></div>`;
}

/* ---------- College Accounts Platform (Developer Console) ---------- */
async function openCollegeDetailsModal(id) {
  const ar = state.lang === 'ar';
  try {
    const det = await api(`/platform/colleges/${id}/details`);
    const c = det.college || {}, cnt = det.counts || {};
    window._colDetCache = window._colDetCache || {};
    window._colDetCache[c.id] = c;
    const depts = det.departments || [], users = det.users || [], students = det.students || [], lectures = det.lectures || [];
    const tabBtn = (k, lbl) => `<button type="button" class="btn btn-sm ${k === 'depts' ? 'btn-primary' : 'btn-ghost'}" data-cdtab="${k}" onclick="switchColDetTab('${k}')">${lbl}</button>`;
    const detSub = [c.university_name, c.admin_name].filter(Boolean).map(esc).join(' · ');
    openModal(c.name || (ar ? 'تفاصيل الكلية' : 'College Details'), `
      <div style="display:flex;flex-direction:column;gap:12px">
        <div class="glass" style="padding:12px 14px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
          <div>
            <div class="muted" style="font-size:12px">${detSub ? `${detSub} · ` : ''}<span class="mono at-handle" dir="ltr">@${esc(c.admin_username || '—')}</span></div>
            <div style="font-size:12.5px;margin-top:4px">
              ${ar ? 'الأقسام:' : 'Depts:'} <b>${cnt.departments}</b> · ${ar ? 'الشعب:' : 'Secs:'} <b>${cnt.sections}</b> · ${ar ? 'الحسابات:' : 'Users:'} <b>${cnt.users}</b> · ${ar ? 'الطلبة:' : 'Students:'} <b>${cnt.students}</b> · ${ar ? 'المحاضرات:' : 'Lectures:'} <b>${cnt.lectures}</b>
            </div>
          </div>
          <span class="badge ${c.is_active ? 'b-present' : 'b-disabled'}">${c.is_active ? (ar ? 'مفعّلة' : 'Active') : (ar ? 'موقوفة' : 'Suspended')}</span>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <a class="btn btn-primary btn-sm" href="/api/platform/colleges/${c.id}/excel" download>${icon('download', 14)} ${ar ? 'تصدير بيانات الكلية (Excel)' : 'Export Excel (.xlsx)'}</a>
          <button type="button" class="btn btn-sm" onclick="openEditCollegeModal(${c.id}, true)">${icon('edit', 14)} ${ar ? 'تعديل / كلمة المرور' : 'Edit / Reset Password'}</button>
          <button type="button" class="btn btn-sm ${c.is_active ? 'btn-danger' : 'btn-emerald'}" onclick="toggleCollegeFromDetails(${c.id}, ${!c.is_active})">${icon('power', 14)} ${c.is_active ? (ar ? 'إيقاف الكلية' : 'Suspend') : (ar ? 'تفعيل الكلية' : 'Activate')}</button>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap">
          ${tabBtn('depts', ar ? `الأقسام (${depts.length})` : `Depts (${depts.length})`)}
          ${tabBtn('users', ar ? `الكوادر والحسابات (${users.length})` : `Users (${users.length})`)}
          ${tabBtn('students', ar ? `الطلبة (${students.length})` : `Students (${students.length})`)}
          ${tabBtn('lectures', ar ? `المحاضرات (${cnt.lectures})` : `Lectures (${cnt.lectures})`)}
        </div>
        <div id="col-det-body" style="max-height:360px;overflow-y:auto">
          <div data-cdpane="depts">
            ${depts.length ? depts.map(d => `<div class="feed-row" style="flex-direction:column;align-items:flex-start;gap:4px">
              <div><b>${esc(d.name)}</b> <span class="muted">(${d.student_count} ${ar ? 'طالب' : 'students'})</span></div>
              <div class="muted" style="font-size:12px">${d.sections.length ? d.sections.map(s => `${esc(s.name)}${s.stage ? ' · ' + esc(s.stage) : ''} (${s.students})`).join(' | ') : (ar ? 'لا توجد شعب' : 'No sections')}</div>
            </div>`).join('') : `<div class="muted">${ar ? 'لا توجد أقسام بعد.' : 'No departments yet.'}</div>`}
          </div>
          <div data-cdpane="users" style="display:none">
            ${users.length ? users.map(u => `<div class="feed-row">
              <div><b>${esc(u.name)}</b> <code class="mono at-handle" dir="ltr" style="color:var(--cyan)">@${esc(u.username)}</code><div class="muted" style="font-size:11.5px">${esc(ar ? (AR_DICT[u.role] || u.role) : u.role)}</div></div>
              <span class="badge ${u.is_active ? 'b-present' : 'b-disabled'}">${u.is_active ? (ar ? 'مفعّل' : 'Active') : (ar ? 'معطّل' : 'Disabled')}</span>
            </div>`).join('') : `<div class="muted">${ar ? 'لا توجد حسابات.' : 'No accounts.'}</div>`}
          </div>
          <div data-cdpane="students" style="display:none">
            ${students.length ? students.slice(0, 60).map(s => `<div class="feed-row">
              <div><b>${esc(s.full_name)}</b> <code class="mono">${esc(s.student_number)}</code><div class="muted" style="font-size:11.5px">${esc(s.department)} · ${esc(s.section)}${s.stage ? ' · ' + esc(s.stage) : ''}</div></div>
              <span class="badge b-${s.status === 'active' ? 'present' : 'disabled'}">${esc(ar ? (AR_DICT[s.status] || s.status) : s.status)}</span>
            </div>`).join('') : `<div class="muted">${ar ? 'لا يوجد طلبة بعد.' : 'No students yet.'}</div>`}
          </div>
          <div data-cdpane="lectures" style="display:none">
            ${lectures.length ? lectures.map(l => `<div class="feed-row">
              <div><b>${esc(l.subject_code)} — ${esc(l.subject)}</b><div class="muted" style="font-size:11.5px">${esc(l.section)} · ${esc(l.instructor || '—')} · ${esc(l.date)} (${esc(l.start_time)})</div></div>
              <span class="badge b-${l.status}">${esc(ar ? (AR_DICT[l.status] || l.status) : l.status)} (${l.attended})</span>
            </div>`).join('') : `<div class="muted">${ar ? 'لا توجد محاضرات بعد.' : 'No lectures yet.'}</div>`}
          </div>
        </div>
      </div>
    `, { wide: true });
  } catch (e) { toast(e.message, 'error'); }
}

function switchColDetTab(k) {
  document.querySelectorAll('[data-cdtab]').forEach(b => {
    const on = b.dataset.cdtab === k;
    b.classList.toggle('btn-primary', on);
    b.classList.toggle('btn-ghost', !on);
  });
  document.querySelectorAll('[data-cdpane]').forEach(p => {
    p.style.display = p.dataset.cdpane === k ? '' : 'none';
  });
}

async function loadColleges() {
  const el = document.getElementById('page-colleges');
  const ar = state.lang === 'ar';
  const rows = await api('/platform/colleges');
  window._colRows = rows;
  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">${ar ? 'حسابات الكليات' : 'College Accounts'}</div>
      </div>
      <button class="btn btn-primary" onclick="openCreateCollegeModal()">${ar ? '+ إنشاء حساب جديد' : '+ Create Account'}</button>
    </div>
    ${rows.length ? `<div class="card-grid">
      ${rows.map(c => `<div class="glass glass-hover entity-card">
        <div class="entity-card-head">
          <div class="entity-card-title">${esc(c.name)}</div>
          <span class="badge ${c.is_active ? 'b-present' : 'b-disabled'}">${c.is_active ? (ar ? 'مفعّل' : 'Active') : (ar ? 'موقوف' : 'Suspended')}</span>
        </div>
        ${c.university_name ? `<div class="muted" style="font-size:12px"><span class="meta-chip">${icon('building', 13)} ${esc(c.university_name)}</span></div>` : ''}
        <div class="muted" style="font-size:12.5px;display:flex;gap:12px;flex-wrap:wrap;align-items:center">
          <span class="meta-chip">${icon('sections', 14)} ${ar ? 'الأقسام:' : 'Departments:'} <b>${c.departments}</b></span>
          <span class="meta-chip">${icon('students', 14)} ${ar ? 'الطلبة:' : 'Students:'} <b>${c.students}</b></span>
          <span class="meta-chip">${icon('user', 14)} ${ar ? 'الحسابات:' : 'Users:'} <b>${c.users || 0}</b></span>
        </div>
        <div class="muted" style="font-size:12px">${c.admin_name ? `${esc(c.admin_name)} · ` : ''}<code class="mono at-handle" dir="ltr" style="color:var(--cyan)">@${esc(c.admin_username || '—')}</code></div>
        <div class="entity-card-foot">
          <span class="muted" style="font-size:11px">${esc(String(c.created_at || '').slice(0, 10))}</span>
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            <button class="btn btn-primary btn-sm" onclick="openCollegeDetailsModal(${c.id})">${ar ? 'التفاصيل' : 'Details'}</button>
            <button class="btn btn-ghost btn-sm" onclick="openEditCollegeModal(${c.id})">${ar ? 'تعديل' : 'Edit'}</button>
            <button class="btn btn-ghost btn-sm" onclick="toggleCollege(${c.id},${!c.is_active})">${c.is_active ? (ar ? 'إيقاف' : 'Suspend') : (ar ? 'تفعيل' : 'Activate')}</button>
            <button class="btn btn-danger btn-sm" onclick="delCollege(${c.id})">${ar ? 'حذف' : 'Delete'}</button>
          </div>
        </div>
      </div>`).join('')}
    </div>` : `<div class="glass empty-state">${icon('building', 38)}<div class="section-title">${ar ? 'لا توجد حسابات مضافة بعد' : 'No College Accounts Yet'}</div><div class="muted">${ar ? 'أنشئ أول حساب وأرسل بيانات الدخول للمسؤول ليسمّي كليته ويبدأ بإضافة أقسامه.' : 'Create your first college account and share the credentials.'}</div><button class="btn btn-primary" onclick="openCreateCollegeModal()">${ar ? '+ إنشاء حساب جديد' : '+ Create Account'}</button></div>`}`;
}

function openCreateCollegeModal() {
  const ar = state.lang === 'ar';
  openModal(ar ? 'إنشاء حساب كلية جديد' : 'Create New College Account', `<form id="col-form">
    <div class="field"><label class="field-lbl">${ar ? 'اسم المسؤول (صاحب الحساب) *' : 'Admin Full Name *'}</label><input name="admin_name" required placeholder="${ar ? 'الاسم الكامل' : 'Full Name'}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'اسم المستخدم (Username) *' : 'Username *'}</label><input name="admin_username" required placeholder="e.g. eng_admin"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'كلمة المرور *' : 'Password *'}</label><input name="admin_password" type="password" required placeholder="${ar ? '8 أحرف على الأقل (أحرف وأرقام)' : 'Min 8 chars, mixed'}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'اسم الكلية (اختياري — يمكن للمسؤول تسميتها من داخل حسابه)' : 'College Name (optional — admin can name it inside)'}</label><input name="name" placeholder="${ar ? 'اتركه فارغاً ليسمّيها المسؤول لاحقاً، أو اكتبه هنا' : 'Optional initial college name'}"/></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px">
      <button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button>
      <button class="btn btn-primary" type="submit">${ar ? 'إنشاء الحساب' : 'Create Account'}</button>
    </div>
  </form>`);
  document.getElementById('col-form').onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    try {
      await api('/platform/colleges', { method: 'POST', body: fd });
      const labelLine = fd.name ? `\n${ar ? 'الكلية:' : 'College:'} ${fd.name}` : '';
      const msg = `${ar ? 'رابط الموقع:' : 'URL:'} ${window.location.origin}${labelLine}\n${ar ? 'اسم المستخدم:' : 'Username:'} ${fd.admin_username}\n${ar ? 'كلمة المرور:' : 'Password:'} ${fd.admin_password}`;
      navigator.clipboard?.writeText(msg).catch(() => {});
      closeModal();
      toast(ar ? 'تم إنشاء الحساب ونسخ بيانات الدخول!' : 'Account created & credentials copied!', 'success');
      if (state.page === 'colleges') loadColleges();
      else loadDashboard();
    } catch (err) { modalError(err.message); }
  };
}

function openEditCollegeModal(id, reopenDetails = false) {
  const ar = state.lang === 'ar';
  const c = (window._colRows || []).find(x => x.id === id) || (window._colDetCache || {})[id];
  if (!c) return;
  openModal(ar ? 'تعديل الكلية وإعادة تعيين كلمة المرور' : 'Edit College & Reset Password', `<form id="col-edit-form">
    <div class="field"><label class="field-lbl">${ar ? 'اسم الكلية *' : 'College Name *'}</label><input name="name" required value="${esc(c.name)}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'اسم مشرف الكلية' : 'Admin Full Name'}</label><input name="admin_name" value="${esc(c.admin_name || '')}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'اسم المستخدم (Username)' : 'Username'}</label><input name="admin_username" value="${esc(c.admin_username || '')}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'كلمة مرور جديدة (اتركها فارغة للإبقاء على الحالية)' : 'New Password (leave blank to keep current)'}</label><input name="new_password" type="password" placeholder="${ar ? '8 أحرف على الأقل (أحرف وأرقام)' : 'Min 8 chars, mixed'}"/></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px">
      <button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button>
      <button class="btn btn-primary" type="submit">${ar ? 'حفظ التعديلات' : 'Save Changes'}</button>
    </div>
  </form>`);
  document.getElementById('col-edit-form').onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    try {
      await api(`/platform/colleges/${id}`, { method: 'PUT', body: fd });
      if (fd.new_password) {
        const msg = `${ar ? 'رابط الموقع:' : 'URL:'} ${window.location.origin}\n${ar ? 'الكلية:' : 'College:'} ${fd.name}\n${ar ? 'اسم المستخدم:' : 'Username:'} ${fd.admin_username}\n${ar ? 'كلمة المرور الجديدة:' : 'New Password:'} ${fd.new_password}`;
        navigator.clipboard?.writeText(msg).catch(() => {});
      }
      closeModal();
      toast(fd.new_password
        ? (ar ? 'تم تحديث الكلية وتعيين كلمة المرور الجديدة ونسخها!' : 'College updated & new credentials copied!')
        : (ar ? 'تم تحديث بيانات الكلية بنجاح.' : 'College updated.'), 'success');
      if (state.page === 'colleges') loadColleges();
      else if (state.page === 'dashboard') loadDashboard();
      if (reopenDetails) openCollegeDetailsModal(id);
    } catch (err) { modalError(err.message); }
  };
}
async function toggleCollegeFromDetails(id, active) {
  const ar = state.lang === 'ar';
  try {
    await api(`/platform/colleges/${id}/toggle`, { method: 'POST', body: { active } });
    toast(active ? (ar ? 'تم تفعيل الكلية بنجاح.' : 'College activated.') : (ar ? 'تم إيقاف الكلية.' : 'College suspended.'), active ? 'success' : 'warning');
    if (state.page === 'colleges') loadColleges();
    else if (state.page === 'dashboard') loadDashboard();
    openCollegeDetailsModal(id);
  } catch (e) { toast(e.message, 'error'); }
}
async function toggleCollege(id, active) {
  try { await api(`/platform/colleges/${id}/toggle`, { method: 'POST', body: { active } }); loadColleges(); }
  catch (e) { toast(e.message, 'error'); }
}
async function delCollege(id) {
  if (!(await vaiConfirm(state.lang === 'ar' ? 'هل أنت متأكد من حذف هذه الكلية؟' : 'Delete this college?'))) return;
  try { await api(`/platform/colleges/${id}`, { method: 'DELETE' }); toast(state.lang === 'ar' ? 'تم حذف الكلية.' : 'College deleted.', 'warning'); loadColleges(); }
  catch (e) { toast(e.message, 'error'); }
}

async function loadMaster() {
  const el = document.getElementById('page-master');
  if (!state.user?.is_primary) {
    el.innerHTML = `<div class="glass" style="padding:28px;text-align:center"><div class="section-title">Primary Administrator Only</div></div>`;
    return;
  }
  const ar = state.lang === 'ar';
  const tab = state.masterTab || 'departments';
  const deptId = window._masterDept || '';
  const dFrom = window._masterFrom || '';
  const dTo = window._masterTo || '';
  const qs = new URLSearchParams();
  if (deptId) qs.set('department_id', deptId);
  if (dFrom) qs.set('date_from', dFrom);
  if (dTo) qs.set('date_to', dTo);
  const data = await api('/master-overview' + (qs.toString() ? '?' + qs.toString() : ''));
  const k = data.kpis;

  const deptCards = data.departments.map(dept => {
    const secsHtml = dept.sections.map(sec => {
      const subBadges = sec.subjects.length
        ? sec.subjects.map(sb => `<span class="badge b-scheduled" style="font-size:11px">${esc(sb.code)} · ${esc(sb.name)} — ${esc(sb.instructor_name)}</span>`).join(' ')
        : `<span class="muted">${ar ? 'لا توجد مواد مرتبطة' : 'No linked subjects'}</span>`;

      const lecRows = sec.lectures.map(l => `<tr>
        <td>${esc(l.date)}</td>
        <td>${esc(l.start_time)}–${esc(l.end_time)}</td>
        <td><b>${esc(l.subject_code)}</b> ${esc(l.subject_name)}</td>
        <td>${esc(l.instructor)}</td>
        <td>${esc(l.room)}</td>
        <td><span class="badge b-${l.status}">${esc(l.status)}</span></td>
        <td style="color:var(--emerald)"><b>${l.present}</b></td>
        <td style="color:var(--amber)">${l.late}</td>
        <td style="color:var(--danger)"><b>${l.absent}</b></td>
        <td><b>${l.attendance_rate}%</b></td>
      </tr>`).join('') || `<tr><td colspan="10" class="muted">${ar ? 'لا توجد محاضرات في هذه الفترة.' : 'No lectures in this range.'}</td></tr>`;

      const stRows = sec.students.map(st => `<tr>
        <td><code>${esc(st.student_number)}</code></td>
        <td><b>${esc(st.full_name)}</b></td>
        <td style="color:var(--emerald)"><b>${st.present}</b></td>
        <td style="color:var(--amber)">${st.late}</td>
        <td style="color:var(--danger)"><b>${st.absent}</b></td>
        <td>${st.expected}</td>
        <td><b>${st.attendance_rate}%</b></td>
        <td><span class="badge b-${st.status}">${esc(st.status)}</span></td>
      </tr>`).join('') || `<tr><td colspan="8" class="muted">${ar ? 'لا يوجد طلاب في هذه الشعبة.' : 'No students in this section.'}</td></tr>`;

      return `<div style="padding:14px;border-radius:14px;background:rgba(148,163,184,0.06);border:1px solid var(--border);margin-top:12px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
          <div>
            <div style="font-size:15px;font-weight:700">${ar ? 'الشعبة:' : 'Section:'} ${esc(sec.name)}</div>
            <div class="muted" style="font-size:12px;margin-top:2px">
              ${ar ? `الطلاب: ${sec.student_count} · المحاضرات: ${sec.lecture_count}` : `Students: ${sec.student_count} · Lectures: ${sec.lecture_count}`}
            </div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
            <span class="badge b-present">${ar ? 'حضور' : 'Present'}: ${sec.present}</span>
            <span class="badge b-late">${ar ? 'متأخر' : 'Late'}: ${sec.late}</span>
            <span class="badge b-absent">${ar ? 'غياب' : 'Absent'}: ${sec.absent}</span>
            <span class="badge b-active">${sec.attendance_rate}%</span>
          </div>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px">${subBadges}</div>
        <details style="margin-top:12px">
          <summary style="cursor:pointer;font-size:12.5px;font-weight:600;color:var(--cyan)">${ar ? `عرض المحاضرات والأساتذة (${sec.lectures.length})` : `Show Lectures & Professors (${sec.lectures.length})`}</summary>
          <div class="table-card" style="margin-top:8px;overflow-x:auto"><table><thead><tr>
            <th>${ar ? 'التاريخ' : 'Date'}</th><th>${ar ? 'الوقت' : 'Time'}</th><th>${ar ? 'المادة' : 'Subject'}</th><th>${ar ? 'الأستاذ' : 'Professor'}</th><th>${ar ? 'القاعة' : 'Room'}</th><th>${ar ? 'الحالة' : 'Status'}</th><th>${ar ? 'حاضر' : 'Present'}</th><th>${ar ? 'متأخر' : 'Late'}</th><th>${ar ? 'غائب' : 'Absent'}</th><th>${ar ? 'النسبة' : 'Rate'}</th>
          </tr></thead><tbody>${lecRows}</tbody></table></div>
        </details>
        <details style="margin-top:8px">
          <summary style="cursor:pointer;font-size:12.5px;font-weight:600;color:var(--violet)">${ar ? `عرض حضور وغياب الطلبة (${sec.students.length})` : `Show Students Attendance & Absences (${sec.students.length})`}</summary>
          <div class="table-card" style="margin-top:8px;overflow-x:auto"><table><thead><tr>
            <th>${ar ? 'الرقم الجامعي' : 'Student ID'}</th><th>${ar ? 'اسم الطالب' : 'Student'}</th><th>${ar ? 'حاضر' : 'Present'}</th><th>${ar ? 'متأخر' : 'Late'}</th><th>${ar ? 'غائب' : 'Absent'}</th><th>${ar ? 'المحاضرات' : 'Expected'}</th><th>${ar ? 'النسبة' : 'Rate'}</th><th>${ar ? 'الحالة' : 'Status'}</th>
          </tr></thead><tbody>${stRows}</tbody></table></div>
        </details>
      </div>`;
    }).join('') || `<div class="muted" style="margin-top:10px">${ar ? 'لا توجد شعب في هذا القسم.' : 'No sections in this department.'}</div>`;

    return `<div class="glass" style="padding:18px;margin-bottom:14px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
        <div>
          <div style="font-size:17px;font-weight:700">${esc(dept.name)}</div>
          <div class="muted" style="font-size:12.5px">${ar ? `الشعب: ${dept.section_count} · الطلاب: ${dept.student_count} · المحاضرات: ${dept.lecture_count}` : `Sections: ${dept.section_count} · Students: ${dept.student_count} · Lectures: ${dept.lecture_count}`}</div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <span class="badge b-present">${ar ? 'حضور' : 'Present'}: ${dept.present}</span>
          <span class="badge b-late">${ar ? 'متأخر' : 'Late'}: ${dept.late}</span>
          <span class="badge b-absent">${ar ? 'غياب' : 'Absent'}: ${dept.absent}</span>
          <span class="badge b-active">${dept.attendance_rate}%</span>
        </div>
      </div>
      ${secsHtml}
    </div>`;
  }).join('') || `<div class="glass" style="padding:28px;text-align:center"><div class="muted">${ar ? 'لا توجد أقسام مسجلة بعد.' : 'No departments recorded yet.'}</div></div>`;

  const accRows = data.accounts.map(a => `<tr>
    <td><b>${esc(a.name)}</b></td>
    <td><code class="at-handle" dir="ltr">@${esc(a.username)}</code></td>
    <td>${esc(a.role)}</td>
    <td><span class="badge b-${a.is_active ? 'active' : 'disabled'}">${a.is_active ? (ar ? 'نشط' : 'Active') : (ar ? 'معطّل' : 'Disabled')}</span></td>
    <td class="muted">${a.last_login_at ? esc(String(a.last_login_at).replace('T',' ').slice(0,16)) : '—'}</td>
    <td>${a.subjects_list.length ? esc(a.subjects_list.join(' ، ')) : '<span class="muted">—</span>'}</td>
    <td><b>${a.lectures_count}</b></td>
    <td style="color:var(--cyan)"><b>${a.attendance_recorded}</b></td>
  </tr>`).join('');

  const actRows = data.recent_activity.map(l => `<tr>
    <td class="muted">${esc(String(l.created_at).replace('T',' ').slice(0,19))}</td>
    <td><b class="at-handle" dir="ltr">@${esc(l.actor)}</b></td>
    <td><code>${esc(l.action)}</code></td>
    <td>${esc(l.entity_type)} #${esc(l.entity_id)}</td>
    <td><span class="badge b-${l.result}">${esc(l.result)}</span></td>
    <td class="muted">${esc(l.details)}</td>
  </tr>`).join('') || `<tr><td colspan="6" class="muted">${ar ? 'لا توجد نشاطات بعد.' : 'No activity yet.'}</td></tr>`;

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">${ar ? 'الرقابة الشاملة — المشرف الرئيسي' : 'Master Oversight — Primary Administrator'}</div>
      </div>
      <div class="tabs">
        <button class="tab-btn ${tab==='departments'?'active':''}" onclick="state.masterTab='departments';loadMaster()">${ar ? 'الأقسام والشعب' : 'Departments & Sections'}</button>
        <button class="tab-btn ${tab==='accounts'?'active':''}" onclick="state.masterTab='accounts';loadMaster()">${ar ? 'الأساتذة والحسابات' : 'Professors & Accounts'}</button>
        <button class="tab-btn ${tab==='activity'?'active':''}" onclick="state.masterTab='activity';loadMaster()">${ar ? 'النشاط والمزامنة' : 'Activity & Sync'}</button>
      </div>
    </div>
    <div class="glass toolbar">
      <select onchange="window._masterDept=this.value;loadMaster()">
        <option value="">${ar ? 'كل الأقسام' : 'All Departments'}</option>
        ${data.all_departments.map(d => `<option value="${d.id}" ${String(d.id)===String(deptId)?'selected':''}>${esc(d.name)}</option>`).join('')}
      </select>
      <input type="date" value="${esc(dFrom || data.date_from)}" onchange="window._masterFrom=this.value;loadMaster()"/>
      <input type="date" value="${esc(dTo || data.date_to)}" onchange="window._masterTo=this.value;loadMaster()"/>
      <button class="btn btn-primary" onclick="loadMaster()">${ar ? 'تحديث البيانات' : 'Refresh'}</button>
    </div>
    <div class="kpi-grid">
      <div class="glass kpi-card" style="opacity:1;transform:none"><div class="kpi-label">${ar ? 'الأقسام / الشعب' : 'Departments / Sections'}</div><div class="kpi-val" style="color:var(--cyan)">${k.departments} / ${k.sections}</div></div>
      <div class="glass kpi-card" style="opacity:1;transform:none"><div class="kpi-label">${ar ? 'إجمالي الطلبة' : 'Total Students'}</div><div class="kpi-val" style="color:var(--violet)">${k.students}</div></div>
      <div class="glass kpi-card" style="opacity:1;transform:none"><div class="kpi-label">${ar ? 'المحاضرات' : 'Total Lectures'}</div><div class="kpi-val" style="color:var(--cyan)">${k.lectures}</div></div>
      <div class="glass kpi-card" style="opacity:1;transform:none"><div class="kpi-label">${ar ? 'إجمالي الحضور' : 'Total Present'}</div><div class="kpi-val" style="color:var(--emerald)">${k.present + k.late}</div></div>
      <div class="glass kpi-card" style="opacity:1;transform:none"><div class="kpi-label">${ar ? 'إجمالي الغياب' : 'Total Absent'}</div><div class="kpi-val" style="color:var(--danger)">${k.absent}</div></div>
      <div class="glass kpi-card" style="opacity:1;transform:none"><div class="kpi-label">${ar ? 'نسبة الحضور العامة' : 'Overall Rate'}</div><div class="kpi-val" style="color:var(--emerald)">${k.attendance_rate}%</div></div>
    </div>
    ${tab === 'departments' ? deptCards : tab === 'accounts'
      ? `<div class="glass table-card"><table><thead><tr>
          <th>${ar ? 'الاسم' : 'Name'}</th><th>${ar ? 'اسم المستخدم' : 'Username'}</th><th>${ar ? 'الدور' : 'Role'}</th><th>${ar ? 'الحالة' : 'Status'}</th><th>${ar ? 'آخر دخول' : 'Last Login'}</th><th>${ar ? 'المواد المسندة' : 'Assigned Subjects'}</th><th>${ar ? 'المحاضرات' : 'Lectures'}</th><th>${ar ? 'سجلات الحضور المسجّلة' : 'Check-Ins Recorded'}</th>
        </tr></thead><tbody>${accRows}</tbody></table></div>`
      : `<div class="glass table-card"><table><thead><tr>
          <th>${ar ? 'الوقت والتاريخ' : 'Timestamp'}</th><th>${ar ? 'المستخدم' : 'Actor'}</th><th>${ar ? 'العملية' : 'Action'}</th><th>${ar ? 'الكيان' : 'Entity'}</th><th>${ar ? 'النتيجة' : 'Result'}</th><th>${ar ? 'التفاصيل' : 'Details'}</th>
        </tr></thead><tbody>${actRows}</tbody></table></div>`}`;
}

/* ---------- Access Control (Accounts, Roles, Audit Logs) ---------- */
async function loadAccounts() {
  const el = document.getElementById('page-accounts');
  const ar = state.lang === 'ar';
  const isDev = !!state.user?.is_platform_developer;
  const canU = hasPerm('manage_users'), canR = hasPerm('manage_roles'), canA = hasPerm('view_audit_logs');
  const allowedTabs = [...(canU ? ['users'] : []), ...(canR ? ['roles'] : []), ...(canA ? ['audit'] : [])];
  if (!allowedTabs.includes(state.accountsTab)) state.accountsTab = allowedTabs[0] || 'users';
  const t = state.accountsTab;
  el.innerHTML = `<div class="page-header"><div><div class="page-title">Access Control</div></div>
    <div class="tabs">
      ${canU ? `<button class="tab-btn ${t==='users'?'active':''}" onclick="state.accountsTab='users';loadAccounts()">Account Management</button>` : ''}
      ${canR ? `<button class="tab-btn ${t==='roles'?'active':''}" onclick="state.accountsTab='roles';loadAccounts()">Roles & Permissions</button>` : ''}
      ${canA ? `<button class="tab-btn ${t==='audit'?'active':''}" onclick="state.accountsTab='audit';loadAccounts()">Audit Logs</button>` : ''}
    </div></div><div id="acc-body"></div>`;
  const host = document.getElementById('acc-body');
  if (t === 'users' && canU) {
    const rdata = await api('/roles');
    window._rolesCache = rdata.roles;
    host.innerHTML = `
      <div class="glass toolbar" style="margin-bottom:12px">
        <input id="u-q" placeholder="Search by name or username..." oninput="clearTimeout(window._uSearchT);window._uSearchT=setTimeout(filterUsers,220)"/>
        <select id="u-role" onchange="filterUsers()"><option value="">All Roles</option>${rdata.roles.filter(r=>r.name!=='Student').map(r=>`<option value="${r.id}">${esc(r.name)}</option>`).join('')}</select>
        <select id="u-st" onchange="filterUsers()"><option value="">All Statuses</option><option value="active">Active</option><option value="disabled">Disabled</option></select>
        <button class="btn btn-primary" onclick="editAccountModal()">Add Account</button>
      </div>
      <div id="u-table-host"></div>`;
    await filterUsers();
  } else if (t === 'roles' && canR) {
    const rdata = await api('/roles');
    window._rolesCache = rdata.roles; window._permsCache = rdata.permissions;
    host.innerHTML = `${isDev ? `<div style="display:flex;justify-content:flex-end;margin-bottom:12px"><button class="btn btn-primary" onclick="editRoleModal()">${ar ? '+ إضافة دور جديد' : '+ New Role'}</button></div>` : ''}
      <div class="glass table-card"><table><thead><tr><th>${ar ? 'الدور' : 'Role'}</th><th>${ar ? 'الوصف' : 'Description'}</th><th>${ar ? 'الحسابات' : 'Users'}</th><th>${ar ? 'الصلاحيات' : 'Permissions'}</th>${isDev ? `<th>${ar ? 'إجراءات' : 'Actions'}</th>` : ''}</tr></thead><tbody>
      ${rdata.roles.map(r => `<tr><td><b>${esc(ar ? (AR_DICT[r.name] || r.name) : r.name)}</b> ${r.locked ? `<span class="badge b-scheduled">${ar ? 'أساسي' : 'Core'}</span>` : ''}</td><td>${esc(r.description || '—')}</td><td>${r.users}</td><td>${r.permissions.length} ${ar ? 'صلاحية' : 'permission(s)'}</td>
        ${isDev ? `<td><div style="display:flex;gap:6px"><button class="btn btn-ghost btn-sm" onclick="editRoleModal(${r.id})">${ar ? 'تعديل' : 'Edit'}</button>${r.locked ? '' : `<button class="btn btn-danger btn-sm" onclick="delRole(${r.id})">${ar ? 'حذف' : 'Delete'}</button>`}</div></td>` : ''}</tr>`).join('')}
    </tbody></table></div>`;
  } else if (canA) {
    const logs = await api('/audit');
    host.innerHTML = `<div class="glass table-card"><table><thead><tr><th>Timestamp</th><th>Actor</th><th>Action</th><th>Entity</th><th>Result</th><th>Details</th></tr></thead><tbody>
      ${logs.map(l => `<tr><td>${esc(String(l.created_at).replace('T',' ').slice(0,19))}</td><td><b>${esc(l.actor)}</b></td><td><code>${esc(l.action)}</code></td><td>${esc(l.entity_type)} #${esc(l.entity_id)}</td><td><span class="badge b-${l.result}">${esc(ar ? (AR_DICT[l.result] || l.result) : l.result)}</span></td><td class="muted">${esc(l.details)}</td></tr>`).join('') || `<tr><td colspan="6" class="muted">${ar ? 'لا توجد سجلات تدقيق بعد.' : 'No audit logs yet.'}</td></tr>`}
    </tbody></table></div>`;
  }
}
async function filterUsers() {
  const ar = state.lang === 'ar';
  const qs = new URLSearchParams({
    search: document.getElementById('u-q')?.value || '',
    role_id: document.getElementById('u-role')?.value || '',
    status: document.getElementById('u-st')?.value || '',
  });
  const users = await api('/users?' + qs.toString());
  window._usersCache = users;
  const host = document.getElementById('u-table-host');
  if (!users.length) {
    host.innerHTML = `<div class="glass empty-state" style="padding:36px 20px">${icon('accounts', 34)}<div class="muted">${ar ? 'لا توجد حسابات مطابقة.' : 'No accounts found.'}</div></div>`;
    return;
  }
  host.innerHTML = `<div class="record-list" role="list">
    ${users.map(u => {
      const canTouch = !u.is_primary || state.user?.user_id === u.id;
      const primTag = u.is_primary ? `<span class="badge b-scheduled">${ar ? 'الحساب الرئيسي' : 'Primary'}</span>` : '';
      const init = (u.name || u.username || 'U').trim().slice(0, 1).toUpperCase();
      const stCls = u.is_active ? 'active' : 'disabled';
      return `<div class="glass record-row st-${stCls}" role="listitem">
        <div class="record-lead">
          <div class="record-avatar">${esc(init)}</div>
          <div class="record-main">
            <div class="record-title-row">
              <span class="record-title">${esc(u.name)}</span>
              <code class="mono at-handle" dir="ltr" style="font-size:11.8px;color:var(--cyan)">@${esc(u.username)}</code>
              ${primTag}
              <span class="badge b-${stCls}">${esc(ar ? (AR_DICT[u.status] || u.status) : u.status)}</span>
            </div>
            <div class="record-meta">
              <span class="meta-chip">${icon('shield', 13)} ${esc(ar ? (AR_DICT[u.role] || u.role) : u.role)}</span>
              ${(u.subjects || []).map(sj => `<span class="meta-chip" style="color:var(--cyan)">${icon('subjects', 13)} ${esc(sj.name)}</span>`).join('')}
            </div>
          </div>
        </div>
        <div class="record-aside">
          <div class="record-actions">
            ${canTouch ? `<button type="button" class="btn btn-ghost btn-sm" onclick="editAccountModal(${u.id})">${ar ? 'تعديل' : 'Edit'}</button>
            <button type="button" class="btn btn-ghost btn-sm" onclick="changePwModal(${u.id},${jsAttr(u.username)})">${ar ? 'تغيير الرمز' : 'Change Password'}</button>` : ''}
            ${!u.is_primary ? `<button type="button" class="btn btn-ghost btn-sm" onclick="toggleUser(${u.id},${!u.is_active})">${u.is_active ? (ar ? 'تعطيل' : 'Disable') : (ar ? 'تفعيل' : 'Enable')}</button>
            <button type="button" class="btn btn-danger btn-sm" onclick="delUser(${u.id})">${ar ? 'حذف' : 'Delete'}</button>` : ''}
          </div>
        </div>
      </div>`;
    }).join('')}
  </div>`;
}
async function editAccountModal(id = null) {
  const ar = state.lang === 'ar';
  const isDev = !!state.user?.is_platform_developer;
  const u = id ? (window._usersCache || []).find(x => x.id === id) : null;
  const roles = (window._rolesCache || []).filter(r => r.name !== 'Student');
  const [allSubs, allSecs] = isDev ? [[], []] : await Promise.all([
    api('/subjects').catch(() => []),
    api('/sections').catch(() => []),
  ]);
  const linkedSet = new Set((u?.subject_ids || []).map(Number));
  const pendingNew = [];

  openModal(u ? (ar ? 'تعديل الحساب' : 'Edit Account') : (ar ? 'إضافة حساب' : 'Add Account'), `<form id="acc-form">
    <div class="field"><label class="field-lbl">${ar ? 'الاسم *' : 'Name *'}</label><input name="name" required value="${esc(u?.name||'')}" placeholder="${ar ? 'مثال: د. أحمد علي' : 'e.g. Ahmed Ali'}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'اسم المستخدم *' : 'Username *'}</label><input name="username" required value="${esc(u?.username||'')}" placeholder="e.g. ahmed"/></div>
    <div class="field"><label class="field-lbl">${u ? (ar ? 'كلمة مرور جديدة (اختياري)' : 'New Password (Optional)') : (ar ? 'كلمة المرور *' : 'Password *')}</label>
      <div style="display:flex;gap:6px"><input id="acc-pw-in" name="password" type="password" ${u?'':'required'} autocomplete="new-password" placeholder="${ar ? '8 أحرف وأرقام على الأقل' : 'Min 8 chars, mixed'}"/>
      <button type="button" class="btn btn-ghost btn-sm" onclick="const p=document.getElementById('acc-pw-in');const sh=p.type==='password';p.type=sh?'text':'password';this.textContent=sh?(state.lang==='ar'?'إخفاء':'Hide'):(state.lang==='ar'?'إظهار':'Show')">${ar?'إظهار':'Show'}</button></div>
    </div>
    <div class="field"><label class="field-lbl">${ar ? 'الدور *' : 'Role *'}</label><select name="role_id" ${u && state.user?.user_id===u.id ? 'disabled' : ''}>${roles.map(r => `<option value="${r.id}" ${u?.role_id===r.id?'selected':''}>${esc(r.name)}</option>`).join('')}</select></div>
    ${!isDev ? `
    <div style="border-top:1px solid var(--border);padding-top:12px;margin-top:4px;display:flex;flex-direction:column;gap:10px">
      <div style="font-size:13px;font-weight:700">${ar ? 'المواد الدراسية المرتبطة بالحساب' : 'Assigned Subjects'}</div>
      ${allSubs.length ? `<div class="check-list" id="acc-subj-list" style="max-height:150px">
        ${allSubs.map(sj => {
          const otherLbl = sj.instructor_user_id && sj.instructor_user_id !== u?.id && sj.instructor && sj.instructor !== '—'
            ? ` <span class="muted">(${esc(sj.instructor)})</span>` : '';
          return `<label class="check-row"><input type="checkbox" name="acc_subj" value="${sj.id}" ${linkedSet.has(Number(sj.id))?'checked':''}/><span><b>${esc(sj.name)}</b> <code class="mono" style="font-size:11px">${esc(sj.code)}</code>${otherLbl}</span></label>`;
        }).join('')}
      </div>` : `<div class="muted" style="font-size:12px">${ar ? 'لا توجد مواد مضافة بعد — أضف المادة مباشرةً بالأسفل.' : 'No subjects yet — add one directly below.'}</div>`}
      <div id="acc-new-subj-chips" style="display:flex;flex-wrap:wrap;gap:6px"></div>
      <div style="background:rgba(148,163,184,0.06);border:1px solid var(--border);border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:8px">
        <div style="font-size:12px;font-weight:700;color:var(--cyan)">${ar ? '+ إضافة مادة جديدة مرتبطة بهذا الحساب' : '+ Add New Subject for this Account'}</div>
        <div class="split-2">
          <input id="acc-new-subj-name" type="text" placeholder="${ar ? 'اسم المادة (مثال: هياكل البيانات)' : 'Subject name'}"/>
          <input id="acc-new-subj-code" type="text" placeholder="${ar ? 'رمز المادة (اختياري)' : 'Code (optional)'}"/>
        </div>
        ${allSecs.length ? `<div style="display:flex;flex-wrap:wrap;gap:6px;max-height:76px;overflow-y:auto" id="acc-new-subj-secs">
          ${allSecs.map(sc => `<label style="display:inline-flex;align-items:center;gap:4px;font-size:11.5px;padding:3px 8px;border:1px solid var(--border);border-radius:99px;cursor:pointer"><input type="checkbox" name="acc_ns_sec" value="${sc.id}"/><span>${esc(sc.label)}</span></label>`).join('')}
        </div>` : ''}
        <div style="display:flex;justify-content:flex-end">
          <button type="button" class="btn btn-sm" id="acc-add-ns-btn">${ar ? '+ إضافة إلى القائمة' : '+ Queue Subject'}</button>
        </div>
      </div>
    </div>` : ''}
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button><button class="btn btn-primary" type="submit">${u ? (ar ? 'حفظ التعديلات' : 'Save Changes') : (ar ? 'إنشاء الحساب' : 'Create Account')}</button></div>
  </form>`);

  const renderChips = () => {
    const host = document.getElementById('acc-new-subj-chips');
    if (!host) return;
    host.innerHTML = pendingNew.map((ns, i) =>
      `<span class="meta-chip" style="color:var(--emerald);border-color:rgba(16,185,129,0.4)">${esc(ns.name)}${ns.code ? ` (${esc(ns.code)})` : ''} <button type="button" style="background:none;border:none;color:inherit;cursor:pointer;font-weight:800;padding:0 2px" onclick="this.dispatchEvent(new CustomEvent('rmns',{bubbles:true,detail:${i}}))">×</button></span>`
    ).join('');
  };
  const chipsHost = document.getElementById('acc-new-subj-chips');
  if (chipsHost) chipsHost.addEventListener('rmns', ev => { pendingNew.splice(ev.detail, 1); renderChips(); });

  const readDraftSubj = () => {
    const nEl = document.getElementById('acc-new-subj-name');
    const cEl = document.getElementById('acc-new-subj-code');
    const sName = nEl?.value?.trim() || '';
    if (!sName) return null;
    const sCode = cEl?.value?.trim() || '';
    const secIds = [...document.querySelectorAll('#acc-new-subj-secs input[name=acc_ns_sec]:checked')].map(c => Number(c.value));
    if (nEl) nEl.value = '';
    if (cEl) cEl.value = '';
    document.querySelectorAll('#acc-new-subj-secs input[name=acc_ns_sec]').forEach(c => { c.checked = false; });
    return { name: sName, code: sCode, section_ids: secIds };
  };
  const addBtn = document.getElementById('acc-add-ns-btn');
  if (addBtn) addBtn.onclick = () => {
    const draft = readDraftSubj();
    if (!draft) { toast(ar ? 'اكتب اسم المادة أولاً.' : 'Enter subject name first.', 'warning'); return; }
    pendingNew.push(draft);
    renderChips();
  };

  document.getElementById('acc-form').onsubmit = async e => {
    e.preventDefault();
    const sel = e.target.querySelector('select[name=role_id]'); const wasDis = sel?.disabled; if (sel) sel.disabled = false;
    const fd = {
      name: e.target.name.value,
      username: e.target.username.value,
      password: e.target.password.value,
      role_id: e.target.role_id.value,
    };
    if (sel) sel.disabled = wasDis;
    if (!isDev) {
      fd.subject_ids = [...e.target.querySelectorAll('input[name=acc_subj]:checked')].map(c => Number(c.value));
      const draft = readDraftSubj();
      if (draft) pendingNew.push(draft);
      if (pendingNew.length) fd.new_subjects = pendingNew;
    }
    try {
      await api(u ? `/users/${u.id}` : '/users', { method: u ? 'PUT' : 'POST', body: fd });
      closeModal();
      toast(u ? (ar ? 'تم تحديث الحساب والمواد.' : 'Account updated.') : (ar ? 'تم إنشاء الحساب وربط المواد.' : 'Account created.'), 'success');
      filterUsers();
    } catch (err) { modalError(err.message); }
  };
}
function changePwModal(id, username) {
  openModal(`${state.lang==='ar'?'تغيير كلمة المرور':'Change Password'} — @${username}`, `<form id="pw-form">
    <div class="field"><label class="field-lbl">New Password *</label>
      <div style="display:flex;gap:6px"><input id="chg-pw-1" name="password" type="password" required placeholder="Min 8 chars, mixed"/>
      <button type="button" class="btn btn-ghost btn-sm" onclick="const p=document.getElementById('chg-pw-1'),q=document.getElementById('chg-pw-2');const t=p.type==='password'?'text':'password';p.type=q.type=t">Show</button></div>
    </div>
    <div class="field"><label class="field-lbl">Confirm Password *</label><input id="chg-pw-2" name="confirm" type="password" required/></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">Cancel</button><button class="btn btn-primary" type="submit">Update Password</button></div>
  </form>`);
  document.getElementById('pw-form').onsubmit = async e => {
    e.preventDefault(); const fd = Object.fromEntries(new FormData(e.target));
    try { await api(`/users/${id}/password`, { method: 'POST', body: fd }); closeModal(); toast('Password updated.', 'success'); }
    catch (err) { modalError(err.message); }
  };
}
const AR_PERMS = {
  manage_users: ['إدارة الحسابات', 'إنشاء وتعديل وتعطيل وحذف حسابات المستخدمين'],
  manage_roles: ['إدارة الأدوار والصلاحيات', 'تعديل الأدوار وتحديد صلاحيات كل دور'],
  manage_students: ['إدارة الطلاب', 'إضافة وتعديل وحذف الطلاب واستيراد Excel'],
  view_students: ['عرض الطلاب', 'مشاهدة دليل الطلاب وملفاتهم فقط بدون تعديل'],
  manage_subjects: ['إدارة المواد الدراسية', 'إضافة وتعديل وحذف المواد الدراسية'],
  manage_sections: ['إدارة الشعب والأقسام', 'إنشاء وتعديل وحذف الشعب وتوزيع الطلاب'],
  manage_lectures: ['إدارة جميع المحاضرات', 'إنشاء وإدارة وفتح وإغلاق كل المحاضرات في النظام'],
  manage_assigned_lectures: ['إدارة محاضرات الأستاذ', 'إنشاء وفتح وإغلاق محاضرات مواده فقط'],
  view_assigned_subjects: ['عرض المواد المسندة', 'مشاهدة مواده فقط وعزل بياناته عن بقية الأساتذة'],
  record_attendance: ['تسجيل الحضور (الماسح)', 'استخدام ماسح VAI لتسجيل حضور الطلبة بالكاميرا QR أو NFC'],
  manage_attendance: ['تعديل وحذف سجلات الحضور', 'تعديل حالة الحضور أو حذف أي سجل حضور'],
  view_attendance: ['عرض سجلات الحضور', 'الاطلاع على سجلات الحضور والغياب'],
  view_reports: ['مركز التقارير', 'فتح مركز التقارير ومشاهدة الإحصائيات'],
  export_excel: ['تصدير تقارير Excel', 'تنزيل التقارير بصيغة Excel (.xlsx)'],
  manage_settings: ['إعدادات النظام', 'تعديل بيانات الجامعة وتوقيت الحضور وحد التأخير'],
  manage_backup: ['النسخ الاحتياطي والمزامنة', 'أخذ نسخة احتياطية واستعادة القاعدة وJSON والمزامنة'],
  view_audit_logs: ['سجل التدقيق', 'مراقبة سجل العمليات والنشاطات في النظام'],
  view_department_data: ['عرض بيانات القسم بالكامل', 'رؤية جميع الطلاب والشعب والمحاضرات عبر الأقسام'],
  view_own_profile: ['ملف الطالب الشخصي', 'مشاهدة الطالب لملفه وبطاقته الشخصية فقط'],
  view_own_attendance: ['حضور الطالب الشخصي', 'مشاهدة الطالب لنسبة حضوره وغيابه فقط'],
  view_own_records: ['سجلات الطالب الشخصية', 'مشاهدة الطالب لسجل محاضراته السابقة فقط'],
};

function editRoleModal(id = null) {
  const r = id ? (window._rolesCache || []).find(x => x.id === id) : null;
  const perms = window._permsCache || [];
  const ar = state.lang === 'ar';
  const title = r ? (ar ? `تعديل الدور — ${AR_DICT[r.name] || r.name}` : `Edit Role — ${r.name}`) : (ar ? 'إضافة دور جديد' : 'Create Role');
  const lockPerms = !!r && r.name === 'Administrator';
  openModal(title, `<form id="role-form">
    <div class="field"><label class="field-lbl">${ar ? 'اسم الدور *' : 'Role Name *'}</label><input name="name" required value="${esc(r?.name||'')}" ${r?.locked?'disabled':''} placeholder="${ar ? 'مثال: مشرف، أستاذ، دكتور، عميد...' : 'e.g. Instructor, Supervisor'}"/></div>
    <div class="field"><label class="field-lbl">${ar ? 'الوصف' : 'Description'}</label><input name="description" value="${esc(r?.description||'')}" placeholder="${ar ? 'وصف مختصر لمهام الدور' : 'Short description'}"/></div>
    <div class="field">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px">
        <label class="field-lbl" style="margin:0">${ar ? 'الصلاحيات' : 'Permissions'}</label>
        ${lockPerms ? '' : `<div style="display:flex;gap:6px">
          <button type="button" class="btn btn-ghost btn-sm" onclick="document.querySelectorAll('#role-form input[name=perm]').forEach(c=>c.checked=true)">${ar ? 'تحديد الكل' : 'Select All'}</button>
          <button type="button" class="btn btn-ghost btn-sm" onclick="document.querySelectorAll('#role-form input[name=perm]').forEach(c=>c.checked=false)">${ar ? 'إلغاء الكل' : 'Clear All'}</button>
        </div>`}
      </div>
      <div class="check-list" style="max-height:280px">${perms.map(p=>{
        const ap = AR_PERMS[p.code];
        const lbl = ar && ap ? `<b>${esc(ap[0])}</b> — <span class="muted">${esc(ap[1])}</span>` : `<b>${esc(p.code)}</b> — ${esc(p.description)}`;
        return `<label class="check-row"><input type="checkbox" name="perm" value="${esc(p.code)}" ${(r?.permissions||[]).includes(p.code)?'checked':''} ${lockPerms?'disabled':''}/><span>${lbl}</span></label>`;
      }).join('')}</div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px"><button type="button" class="btn btn-ghost" onclick="closeModal()">${ar ? 'إلغاء' : 'Cancel'}</button><button class="btn btn-primary" type="submit">${ar ? 'حفظ الدور' : 'Save Role'}</button></div>
  </form>`);
  document.getElementById('role-form').onsubmit = async e => {
    e.preventDefault(); const f = e.target;
    const permissions = [...f.querySelectorAll('input[name=perm]:checked')].map(c => c.value);
    try { await api(r ? `/roles/${r.id}` : '/roles', { method: r ? 'PUT' : 'POST', body: { name: r?.locked ? r.name : f.name.value, description: f.description.value, permissions } }); closeModal(); toast('Role saved.', 'success'); loadAccounts(); }
    catch (err) { modalError(err.message); }
  };
}
async function delRole(id) { if (!(await vaiConfirm(state.lang==='ar'?'هل أنت متأكد من حذف هذا الدور؟':'Delete this role?'))) return; try { await api(`/roles/${id}`, { method: 'DELETE' }); toast('Role deleted.', 'warning'); loadAccounts(); } catch (e) { toast(e.message, 'error'); } }
async function toggleUser(id, active) { try { await api(`/users/${id}/active`, { method: 'POST', body: { active } }); toast('Account status updated.', 'info'); filterUsers(); } catch (e) { toast(e.message, 'error'); } }
async function delUser(id) { if (!(await vaiConfirm(state.lang==='ar'?'هل أنت متأكد من حذف هذا الحساب؟':'Delete this account?'))) return; try { await api(`/users/${id}`, { method: 'DELETE' }); toast('Account deleted.', 'warning'); filterUsers(); } catch (e) { toast(e.message, 'error'); } }

/* ---------- Settings & Backup ---------- */
let _autoSyncTimer = null;
async function initAutoSyncLoop() {
  if (_autoSyncTimer) { clearInterval(_autoSyncTimer); _autoSyncTimer = null; }
  try {
    const st = await api('/sync/status');
    if (!st || !st.is_local_sqlite || !st.configured || !st.auto_sync) return;
    _autoSyncTimer = setInterval(async () => {
      if (!state.user || document.hidden) return;
      try { await api('/sync/now', { method: 'POST', body: {} }); } catch {}
    }, 60000);
  } catch {}
}

async function loadSettings() {
  const el = document.getElementById('page-settings');
  const curTheme = document.documentElement.getAttribute('data-theme');
  const ar = state.lang === 'ar';
  const isStu = state.user?.role === 'Student';
  if (isStu) {
    const u = state.user || {};
    const init = (u.name || 'S').trim().charAt(0).toUpperCase();
    el.innerHTML = `
      <div class="page-header stu-sec-anim">
        <div>
          <div class="page-title">${ar ? 'إعدادات الطالب' : 'Student Settings'}</div>
        </div>
        <div class="stu-hero-badge">${icon('settings', 14)}<span>${ar ? 'تفضيلاتك' : 'Preferences'}</span></div>
      </div>
      <div class="stu-settings-grid">
        <div class="glass stu-sec-anim" style="padding:20px;animation-delay:60ms">
          <div class="stu-profile-row">
            <div class="stu-profile-meta">
              <div class="stu-profile-avatar">${esc(init)}</div>
              <div style="min-width:0">
                <div style="font-size:16px;font-weight:700;word-break:break-word">${esc(u.name || '—')}</div>
                <div class="muted" style="font-size:12.5px;margin-top:2px"><span class="at-handle" dir="ltr">@${esc(u.username || '—')}</span> · ${ar ? 'حساب طالب' : 'Student Account'}</div>
              </div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button type="button" class="btn btn-primary btn-sm" onclick="openStudentTelegramBot(this)">${icon('send', 14)} <span>${ar ? 'ربط تيليجرام' : 'Connect Telegram'}</span></button>
              <button type="button" class="btn btn-danger btn-sm" onclick="document.getElementById('logout-btn').click()">${icon('power', 14)} <span>${ar ? 'تسجيل الخروج' : 'Sign Out'}</span></button>
            </div>
          </div>
        </div>
        <div class="glass stu-sec-anim" style="padding:20px;animation-delay:120ms">
          <div class="section-title" style="margin-bottom:4px;display:flex;align-items:center;gap:8px">${icon(curTheme==='dark'?'moon':'sun', 16)}<span>${ar ? 'مظهر الواجهة' : 'Appearance'}</span></div>
          <div class="muted" style="font-size:12.2px;margin-bottom:14px">${ar ? 'اختر النمط المريح لعينيك أثناء التصفح' : 'Choose your preferred visual theme'}</div>
          <div class="stu-picker-grid">
            <button type="button" class="stu-pick-card ${curTheme==='dark'?'active':''}" onclick="setTheme('dark');loadSettings()">
              <div class="stu-theme-swatch dark"><span class="stu-swatch-bar"></span><span class="stu-swatch-line"></span></div>
              <div class="stu-pick-head">
                <div>
                  <div class="stu-pick-title">${ar ? 'المظهر الداكن' : 'Dark Mode'}</div>
                  <div class="stu-pick-sub">${ar ? 'زجاجي داكن بتباين مريح' : 'Sleek dark glass'}</div>
                </div>
                <span class="stu-pick-check">${icon('check', 13)}</span>
              </div>
            </button>
            <button type="button" class="stu-pick-card ${curTheme==='light'?'active':''}" onclick="setTheme('light');loadSettings()">
              <div class="stu-theme-swatch light"><span class="stu-swatch-bar"></span><span class="stu-swatch-line"></span></div>
              <div class="stu-pick-head">
                <div>
                  <div class="stu-pick-title">${ar ? 'المظهر الفاتح' : 'Light Mode'}</div>
                  <div class="stu-pick-sub">${ar ? 'إشراق هادئ ونظيف' : 'Crisp bright glass'}</div>
                </div>
                <span class="stu-pick-check">${icon('check', 13)}</span>
              </div>
            </button>
          </div>
        </div>
        <div class="glass stu-sec-anim" style="padding:20px;animation-delay:180ms">
          <div class="section-title" style="margin-bottom:4px">${ar ? 'اللغة واتجاه العرض' : 'Language & Direction'}</div>
          <div class="muted" style="font-size:12.2px;margin-bottom:14px">${ar ? 'يتغيّر اتجاه الواجهة والنصوص مباشرةً' : 'Updates interface text and layout direction instantly'}</div>
          <div class="stu-picker-grid">
            <button type="button" class="stu-pick-card ${state.lang==='ar'?'active':''}" onclick="setLang('ar')">
              <div class="stu-pick-head">
                <div style="display:flex;align-items:center;gap:11px">
                  <span class="stu-lang-emblem">ع</span>
                  <div>
                    <div class="stu-pick-title">العربية</div>
                    <div class="stu-pick-sub">${ar ? 'من اليمين لليسار (RTL)' : 'Right-to-Left (RTL)'}</div>
                  </div>
                </div>
                <span class="stu-pick-check">${icon('check', 13)}</span>
              </div>
            </button>
            <button type="button" class="stu-pick-card ${state.lang==='en'?'active':''}" onclick="setLang('en')">
              <div class="stu-pick-head">
                <div style="display:flex;align-items:center;gap:11px">
                  <span class="stu-lang-emblem">EN</span>
                  <div>
                    <div class="stu-pick-title">English</div>
                    <div class="stu-pick-sub">${ar ? 'من اليسار لليمين (LTR)' : 'Left-to-Right (LTR)'}</div>
                  </div>
                </div>
                <span class="stu-pick-check">${icon('check', 13)}</span>
              </div>
            </button>
          </div>
        </div>
      </div>`;
    return;
  }
  const [cfg, syncSt] = await Promise.all([api('/settings'), api('/sync/status').catch(() => null)]);
  const isDev = !!state.user?.is_platform_developer;
  const isCol = !isDev && state.user?.college_id != null;
  const showSync = isDev && syncSt && syncSt.is_local_sqlite;
  const showPolicy = hasPerm('manage_settings');
  const showTg = state.user?.role !== 'Student';
  const showBackup = hasPerm('manage_backup');
  const expectedWhUrl = `${window.location.origin}/api/telegram/webhook/${state.studyMode || 'morning'}`;
  const syncBadge = !syncSt ? '' : syncSt.last_status === 'synced'
    ? `<span class="badge b-present">${ar ? 'متزامن' : 'Synced'}</span>`
    : syncSt.last_status === 'offline'
      ? `<span class="badge b-late">${ar ? 'وضع عدم الاتصال' : 'Offline Mode'}</span>`
      : syncSt.configured
        ? `<span class="badge b-scheduled">${ar ? 'جاهز للمزامنة' : 'Ready to Sync'}</span>`
        : `<span class="badge b-disabled">${ar ? 'محلي فقط' : 'Local Only'}</span>`;
  el.innerHTML = `<div class="page-header"><div><div class="page-title">Settings</div></div></div>
    <div class="glass" style="padding:20px;max-width:680px">
      <div class="section-title" style="margin-bottom:12px">${ar ? 'المظهر' : 'Appearance'}</div>
      <div style="display:flex;gap:10px;margin-bottom:16px">
        <button class="btn ${curTheme==='dark'?'btn-primary':''}" onclick="setTheme('dark');loadSettings()">${ar ? 'المظهر الداكن' : 'Dark Mode'}</button>
        <button class="btn ${curTheme==='light'?'btn-primary':''}" onclick="setTheme('light');loadSettings()">${ar ? 'المظهر الفاتح' : 'Light Mode'}</button>
      </div>
      <div class="section-title" style="margin-bottom:10px">${ar ? 'اللغة' : 'Language'}</div>
      <div style="display:flex;gap:10px">
        <button class="btn ${state.lang==='ar'?'btn-primary':''}" onclick="setLang('ar')">العربية</button>
        <button class="btn ${state.lang==='en'?'btn-primary':''}" onclick="setLang('en')">English</button>
      </div>
    </div>
    ${state.user?.role !== 'Student' ? `<div class="glass" style="padding:20px;max-width:680px">
      <div class="section-title" style="margin-bottom:12px">${ar ? 'أمان الحساب وتغيير كلمة المرور' : 'Account Security'}</div>
      <form id="self-pw-form">
        <div class="field"><label class="field-lbl">${ar ? 'كلمة المرور الحالية *' : 'Current Password *'}</label><input name="current" type="password" required autocomplete="current-password"/></div>
        <div class="split-2">
          <div class="field"><label class="field-lbl">${ar ? 'كلمة المرور الجديدة *' : 'New Password *'}</label><input name="password" type="password" required autocomplete="new-password" placeholder="${ar ? '8 أحرف وأرقام على الأقل' : 'Min 8 chars, mixed'}"/></div>
          <div class="field"><label class="field-lbl">${ar ? 'تأكيد كلمة المرور *' : 'Confirm Password *'}</label><input name="confirm" type="password" required autocomplete="new-password"/></div>
        </div>
        <button class="btn btn-primary" type="submit">${ar ? 'تحديث كلمة المرور' : 'Update Password'}</button>
      </form>
    </div>` : ''}
    ${isDev ? `<div class="glass" style="padding:20px;max-width:680px">
      <div class="section-title" style="margin-bottom:12px">${ar ? 'سياسة أمان المنصة' : 'Platform Security Policy'}</div>
      <form id="set-form">
        <div class="split-2">
          <div class="field"><label class="field-lbl">${ar ? 'مدة الجلسة (بالدقائق)' : 'Session Timeout (min)'}</label><input name="session_timeout_minutes" type="number" value="${cfg.session_timeout_minutes}"/></div>
          <div class="field"><label class="field-lbl">${ar ? 'الحد الأقصى لمحاولات الدخول' : 'Max Login Attempts'}</label><input name="max_login_attempts" type="number" value="${cfg.max_login_attempts}"/></div>
        </div>
        <div class="field" style="max-width:320px"><label class="field-lbl">${ar ? 'مدة القفل المؤقت (بالدقائق)' : 'Lockout Duration (min)'}</label><input name="lockout_minutes" type="number" value="${cfg.lockout_minutes}"/></div>
        <button class="btn btn-primary" type="submit">${ar ? 'حفظ إعدادات الأمان' : 'Save Security Settings'}</button>
      </form>
    </div>` : showPolicy ? `<div class="glass" style="padding:20px;max-width:680px">
      <div class="section-title" style="margin-bottom:12px">${ar ? 'بيانات الكلية وسياسة الحضور' : 'College & Attendance Policy'}</div>
      <form id="set-form">
        ${isCol ? `<div class="field"><label class="field-lbl">${ar ? 'اسم الكلية' : 'College Name'}</label><input name="college_name" value="${esc(cfg.college_name || '')}" placeholder="${ar ? 'مثال: كلية الهندسة — الدراسة الصباحية' : 'e.g. College of Engineering'}"/></div>
        <div class="field"><label class="field-lbl">${ar ? 'اسم الجامعة (اختياري)' : 'University Name (optional)'}</label><input name="university_name" value="${esc(cfg.university_name || '')}" placeholder="${ar ? 'مثال: جامعة الفرات الأوسط التقنية' : 'e.g. University Name'}"/></div>` : ''}
        <div class="field"><label class="field-lbl">${ar ? 'القسم الافتراضي' : 'Default Department'}</label><input name="department_name" value="${esc(cfg.department_name)}"/></div>
        <div class="field"><label class="field-lbl">${ar ? 'توقيت تسجيل الحضور' : 'Attendance Recording Timing'}</label>
          <select id="att-timing-sel" name="attendance_timing" onchange="syncLateTiming()">
            <option value="start" ${(cfg.attendance_timing||'start')==='start'?'selected':''}>${ar ? 'بداية المحاضرة (مع احتساب التأخير)' : 'At Start of Lecture'}</option>
            <option value="end" ${cfg.attendance_timing==='end'?'selected':''}>${ar ? 'نهاية المحاضرة (بدون تأخير)' : 'At End of Lecture'}</option>
          </select>
        </div>
        <div class="split-2">
          <div class="field"><label class="field-lbl">${ar ? 'حد التأخير (بالدقائق)' : 'Late Threshold (min)'}</label><input id="late-min-in" name="late_threshold_minutes" type="number" value="${cfg.late_threshold_minutes}"/><div id="late-note" class="muted" style="font-size:11px;margin-top:4px;display:none">${ar ? 'تم تعطيل احتساب التأخير عند التسجيل في نهاية المحاضرة.' : 'Disabled when recording at lecture exit.'}</div></div>
        </div>
        <button class="btn btn-primary" type="submit">${ar ? 'حفظ الإعدادات' : 'Save Settings'}</button>
      </form>
    </div>` : ''}
    ${showSync ? `<div class="glass" style="padding:20px;max-width:680px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px;flex-wrap:wrap">
        <div class="section-title">${ar ? 'المزامنة السحابية' : 'Cloud Sync'}</div>
        <div id="sync-status-pill">${syncBadge}</div>
      </div>
      <form id="sync-form">
        ${syncSt.preconfigured
          ? `<div class="muted" style="margin-bottom:10px;color:var(--emerald);font-weight:600">${ar ? 'متصل تلقائياً بقاعدة البيانات السحابية.' : 'Cloud database connection is active.'}</div>`
          : `<div class="field"><label class="field-lbl">${ar ? 'رابط قاعدة البيانات السحابية' : 'Cloud Database URL'}</label><input id="sync-url-in" name="cloud_sync_url" type="password" autocomplete="off" value="${esc(cfg.cloud_sync_url || '')}" placeholder="postgresql://user:pass@host/db?sslmode=require"/></div>`}
        <label class="check-row" style="margin-bottom:12px"><input id="sync-auto-cb" type="checkbox" ${cfg.auto_sync ? 'checked' : ''}/><span>${ar ? 'مزامنة تلقائية كل دقيقة عند توفر الإنترنت' : 'Auto-sync every 60 seconds when online'}</span></label>
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <button class="btn btn-primary" type="submit">${ar ? 'حفظ الإعدادات' : 'Save Sync Settings'}</button>
          <button type="button" id="sync-now-btn" class="btn btn-emerald" onclick="runManualSync()">${ar ? 'مزامنة الآن' : 'Sync Now'}</button>
          <span id="sync-meta" class="muted" style="font-size:11.5px">${syncSt.last_sync_at ? (ar ? 'آخر مزامنة: ' : 'Last sync: ') + esc(String(syncSt.last_sync_at).replace('T',' ').slice(0,19)) : ''}</span>
        </div>
      </form>
    </div>` : ''}
    ${showTg && isDev ? `<div class="glass" style="padding:20px;max-width:680px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px;flex-wrap:wrap">
        <div class="section-title">${ar ? 'بوت تيليجرام (VAI System)' : 'Telegram Bot (VAI System)'}</div>
        <span id="tg-status-pill" class="badge ${cfg.telegram_bot_token ? 'b-active' : 'b-scheduled'}">${cfg.telegram_bot_token ? (ar ? 'مربوط' : 'Configured') : (ar ? 'غير مربوط' : 'Not Configured')}</span>
      </div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 12px;border-radius:10px;background:rgba(148,163,184,0.08);border:1px solid var(--border);margin-bottom:12px;flex-wrap:wrap">
        <div style="min-width:0;flex:1"><div class="muted" style="font-size:11px">Webhook URL</div><code class="mono" style="font-size:11.5px;word-break:break-all">${esc(expectedWhUrl)}</code></div>
        <button type="button" class="btn btn-ghost btn-sm" onclick="navigator.clipboard?.writeText(${jsAttr(expectedWhUrl)});toast(${jsAttr(ar ? 'تم نسخ رابط Webhook!' : 'Webhook URL copied!')},'info')">${ar ? 'نسخ' : 'Copy'}</button>
      </div>
      <form id="tg-form">
        <div class="field"><label class="field-lbl">${ar ? 'توكن البوت (BotFather)' : 'Bot Token (@BotFather)'}</label><input id="tg-token-in" type="password" autocomplete="off" value="${esc(cfg.telegram_bot_token || '')}" placeholder="123456789:ABCdef..."/></div>
        <div class="field"><label class="field-lbl">${ar ? 'معرّف المطور (Chat ID)' : 'Developer Chat ID'}</label><input id="tg-admin-cid-in" type="text" value="${esc(cfg.telegram_admin_chat_id || '')}" placeholder="${ar ? 'مثال: 123456789' : '123456789'}"/></div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
          <button class="btn btn-primary" type="submit">${ar ? 'حفظ وتفعيل البوت' : 'Save & Activate Bot'}</button>
          <button type="button" class="btn" onclick="openStudentTelegramBot(this)">${icon('send', 14)} <span>${ar ? 'ربط حسابي ببوت تيليجرام' : 'Connect My Account'}</span></button>
          <button type="button" class="btn btn-emerald" onclick="testTelegramBot()">${ar ? 'إرسال رسالة تجريبية' : 'Send Test'}</button>
          <button type="button" class="btn" onclick="checkTelegramStatus()">${ar ? 'فحص الحالة والحسابات المرتبطة' : 'Status & Linked Chats'}</button>
        </div>
        <div id="tg-status-box" class="muted" style="margin-top:12px;font-size:12px"></div>
      </form>
    </div>` : showTg ? `<div class="glass" style="padding:20px;max-width:680px">
      <div class="section-title" style="margin-bottom:12px">${ar ? 'بوت تيليجرام (VAI System)' : 'Telegram Bot (VAI System)'}</div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:${showPolicy ? '14px' : '0'}">
        <button type="button" class="btn btn-primary" onclick="openStudentTelegramBot(this)">${icon('send', 15)} <span>${ar ? 'ربط حسابي ببوت تيليجرام' : 'Connect Telegram Bot'}</span></button>
        <button type="button" class="btn btn-emerald" onclick="testTelegramBot()">${ar ? 'إرسال رسالة تجريبية' : 'Send Test'}</button>
        ${showPolicy ? `<button type="button" class="btn" onclick="checkTelegramStatus()">${ar ? 'الحسابات المرتبطة بالكلية' : 'Linked College Chats'}</button>` : ''}
      </div>
      ${showPolicy ? `<form id="tg-col-form" style="padding-top:12px;border-top:1px solid var(--border)">
        <label class="check-row" style="margin-bottom:10px"><input id="tg-col-auto-excel-cb" type="checkbox" ${cfg.telegram_auto_send_excel !== false ? 'checked' : ''}/><span>${ar ? 'إرسال ملف Excel تلقائياً عند إنهاء المحاضرة' : 'Auto-send Excel on lecture close'}</span></label>
        <button class="btn btn-sm" type="submit">${ar ? 'حفظ' : 'Save'}</button>
      </form>` : ''}
      <div id="tg-status-box" class="muted" style="margin-top:12px;font-size:12px"></div>
    </div>` : ''}
    ${showBackup ? `<div class="glass" style="padding:20px;max-width:680px">
      <div class="section-title" style="margin-bottom:12px">${ar ? 'النسخ الاحتياطي وتصدير البيانات' : 'Backup & Export'}</div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        ${isDev && syncSt?.is_local_sqlite ? `<button class="btn btn-emerald" onclick="api('/backup/db',{method:'POST'}).then(r=>toast((state.lang==='ar'?'تم حفظ النسخة الاحتياطية: ':'Backup saved: ')+r.file,'success')).catch(e=>toast(e.message,'error'))">${ar ? 'نسخ احتياطي للقاعدة' : 'Backup Database'}</button>` : ''}
        ${hasPerm('export_excel') && !isDev ? `<a class="btn btn-primary" href="/api/reports/excel-all" download>${ar ? 'تصدير البيانات (Excel)' : 'Export Excel'}</a>` : ''}
        <a class="btn" href="/api/backup/json" download>${ar ? 'تصدير JSON' : 'Export JSON'}</a>
        <label class="btn" style="cursor:pointer">${ar ? 'استيراد JSON' : 'Import JSON'}<input type="file" accept=".json" style="display:none" onchange="importJsonFile(this)"/></label>
      </div>
    </div>` : ''}
    ${!isDev && showPolicy ? `<div class="glass" style="padding:20px;max-width:680px;border:1px solid rgba(239,68,68,0.28)">
      <div class="section-title" style="margin-bottom:12px;color:var(--danger)">${ar ? 'تنظيف البيانات التجريبية' : 'Cleanup Test Data'}</div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px">
        <button type="button" class="btn" onclick="runDataCleanup('lectures')">${icon('trash', 14)} <span>${ar ? 'حذف المحاضرات وسجلات الحضور' : 'Delete Lectures & Attendance'}</span></button>
        <button type="button" class="btn" onclick="runDataCleanup('faces')">${icon('face', 14)} <span>${ar ? 'مسح جميع بصمات الوجه' : 'Clear All Face Prints'}</span></button>
        <button type="button" class="btn" onclick="runDataCleanup('notifications_audit')">${icon('bell', 14)} <span>${ar ? 'حذف الإشعارات وسجل النشاطات' : 'Delete Notifications & Audit Logs'}</span></button>
        <button type="button" class="btn btn-danger" onclick="runDataCleanup('reset_college')">${icon('trash', 14)} <span>${ar ? 'تنظيف شامل للبيانات (إبقاء الحساب فقط)' : 'Full Data Reset (Keep Account)'}</span></button>
      </div>
    </div>` : ''}
    <div class="glass credits-pulse" style="padding:20px;max-width:680px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:12px">
        <div class="section-title">${ar ? 'فريق العمل' : 'Team'}</div>
        <span class="badge b-scheduled">${ar ? 'الإصدار 1.25' : 'Version 1.25'}</span>
      </div>
      <div style="display:flex;flex-direction:column;gap:10px">
        <div style="padding:10px 14px;border-radius:10px;background:rgba(56,189,248,0.08);border:1px solid rgba(56,189,248,0.2)">
          <div class="muted" style="font-size:11px">${ar ? 'مطور ومصمم النظام' : 'System Developer & Architect'}</div>
          <div style="font-size:15px;font-weight:800;color:var(--cyan);margin-top:2px">علي سامي مهنا الحسيني</div>
        </div>
        <div style="padding:10px 14px;border-radius:10px;background:rgba(148,163,184,0.06);border:1px solid var(--border)">
          <div class="muted" style="font-size:11px">${ar ? 'المساهمون في بناء هذا النظام' : 'Contributors'}</div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:4px;font-size:13.5px;font-weight:700">
            <span>محمد وسام خميس</span>
            <span class="muted">·</span>
            <span>زيد عباس محمد</span>
          </div>
        </div>
        <div class="muted" style="font-size:12.5px;padding-top:2px;font-weight:600">
          طلبة قسم هندسة تقنيات البرمجيات والذكاء الاصطناعي — الشعبة الخامسة
        </div>
      </div>
    </div>`;
  window.runDataCleanup = async action => {
    const ar = state.lang === 'ar';
    const prompts = {
      lectures: ar
        ? 'سيتم حذف جميع المحاضرات وسجلات الحضور نهائياً، مع الإبقاء على الأقسام والشعب والمواد والطلبة وبصمات الوجه. هل تريد المتابعة؟'
        : 'Delete ALL lectures and attendance records? Departments, sections, subjects, students, and face prints will be kept.',
      faces: ar
        ? 'سيتم مسح جميع بصمات الوجه المسجّلة للطلبة نهائياً، مع الإبقاء على الطلبة وباقي بياناتهم. هل تريد المتابعة؟'
        : 'Clear ALL enrolled face prints? Students and all other data will be kept.',
      notifications_audit: ar
        ? 'سيتم حذف جميع الإشعارات المرسلة وسجل النشاطات داخل هذا الحساب نهائياً. هل تريد المتابعة؟'
        : 'Delete ALL notifications and audit logs inside this account?',
      reset_college: ar
        ? 'تحذير مهم: سيتم حذف جميع الأقسام والشعب والمواد والطلبة والمحاضرات والحضور والملازم والجداول والإشعارات وسجل النشاطات داخل هذا الحساب نهائياً، مع إبقاء حساب الكلية وإعداداته فقط! هل أنت متأكد تماماً؟'
        : 'WARNING: Delete ALL departments, sections, subjects, students, lectures, attendance, materials, schedules, notifications, and audit logs in this account (keeping only the account itself)?',
    };
    if (!(await vaiConfirm(prompts[action] || (ar ? 'هل أنت متأكد من التنظيف؟' : 'Proceed with cleanup?')))) return;
    try {
      const res = await api('/settings/cleanup', { method: 'POST', body: { action } });
      const d = res?.deleted || {};
      const parts = [];
      if (d.lectures != null) parts.push(ar ? `${d.lectures} محاضرة` : `${d.lectures} lectures`);
      if (d.attendance != null) parts.push(ar ? `${d.attendance} سجل حضور` : `${d.attendance} attendance`);
      if (d.faces != null) parts.push(ar ? `${d.faces} بصمة وجه` : `${d.faces} face prints`);
      if (d.students != null) parts.push(ar ? `${d.students} طالب` : `${d.students} students`);
      if (d.departments != null) parts.push(ar ? `${d.departments} قسم` : `${d.departments} depts`);
      if (d.notifications != null) parts.push(ar ? `${d.notifications} إشعار` : `${d.notifications} notifications`);
      if (d.audit_logs != null) parts.push(ar ? `${d.audit_logs} سجل نشاط` : `${d.audit_logs} logs`);
      state.activeLectureId = null;
      if (typeof refreshNavDeptTree === 'function') refreshNavDeptTree();
      toast((ar ? 'تم التنظيف بنجاح: ' : 'Cleanup complete: ') + (parts.join('، ') || 'OK'), 'success');
      await loadSettings();
    } catch (err) { toast(err.message, 'error'); }
  };
  window.runManualSync = async () => {
    const btn = document.getElementById('sync-now-btn');
    const urlVal = document.getElementById('sync-url-in')?.value?.trim() || '';
    if (btn) { btn.disabled = true; btn.textContent = state.lang === 'ar' ? 'جارٍ المزامنة...' : 'Syncing...'; }
    try {
      const res = await api('/sync/now', { method: 'POST', body: urlVal ? { remote_url: urlVal } : {} });
      if (res.online && res.status === 'synced') {
        const pTot = Object.values(res.pushed || {}).reduce((a, b) => a + b, 0);
        const lTot = Object.values(res.pulled || {}).reduce((a, b) => a + b, 0);
        toast(state.lang === 'ar' ? `تمت المزامنة بنجاح (رفع ${pTot}، سحب ${lTot}).` : `Sync complete (pushed ${pTot}, pulled ${lTot}).`, 'success');
      } else if (res.status === 'busy') {
        toast(state.lang === 'ar' ? 'المزامنة قيد التنفيذ بالفعل.' : 'Sync is already running.', 'info');
      } else {
        toast(state.lang === 'ar' ? 'لا يوجد اتصال بالسحابة — النظام يعمل محليًا بدون انقطاع.' : 'Cloud unreachable — continuing in offline mode.', 'warning');
      }
      await loadSettings();
    } catch (err) {
      toast(err.message, 'error');
      if (btn) { btn.disabled = false; btn.textContent = state.lang === 'ar' ? 'مزامنة الآن' : 'Sync Now'; }
    }
  };
  const syf = document.getElementById('sync-form');
  if (syf) syf.onsubmit = async e => {
    e.preventDefault();
    const urlEl = document.getElementById('sync-url-in');
    const autoVal = !!document.getElementById('sync-auto-cb')?.checked;
    const body = { auto_sync: autoVal };
    if (urlEl) body.cloud_sync_url = urlEl.value.trim();
    try {
      await api('/settings', { method: 'PUT', body });
      toast(state.lang === 'ar' ? 'تم حفظ إعدادات المزامنة.' : 'Sync settings saved.', 'success');
      initAutoSyncLoop();
      await loadSettings();
    } catch (err) { toast(err.message, 'error'); }
  };
  const tgColForm = document.getElementById('tg-col-form');
  if (tgColForm) tgColForm.onsubmit = async e => {
    e.preventDefault();
    const autoEx = !!document.getElementById('tg-col-auto-excel-cb')?.checked;
    try {
      await api('/settings', { method: 'PUT', body: { telegram_auto_send_excel: autoEx } });
      toast(state.lang === 'ar' ? 'تم حفظ تفضيل الإرسال التلقائي.' : 'Auto-send preference saved.', 'success');
    } catch (err) { toast(err.message, 'error'); }
  };
  const tgf = document.getElementById('tg-form');
  if (tgf) tgf.onsubmit = async e => {
    e.preventDefault();
    const tok = document.getElementById('tg-token-in')?.value?.trim() || '';
    const acid = document.getElementById('tg-admin-cid-in')?.value?.trim() || '';
    try {
      await api('/settings', { method: 'PUT', body: { telegram_bot_token: tok, telegram_admin_chat_id: acid } });
      if (tok && window.location.protocol === 'https:') {
        const res = await api('/telegram/setup-webhook', { method: 'POST', body: { base_url: window.location.origin } });
        const botName = res.bot?.username ? `@${res.bot.username}` : '';
        toast(state.lang === 'ar' ? `تم حفظ وتفعيل البوت ${botName} بنجاح!` : `Telegram Bot ${botName} activated!`, 'success');
      } else if (tok && window.location.protocol !== 'https:') {
        toast(state.lang === 'ar' ? 'تم حفظ التوكن. تفعيل الويب هوك يتطلب فتح الموقع عبر رابط HTTPS (مثل Vercel).' : 'Token saved. Webhook activation requires an HTTPS URL.', 'warning');
      } else {
        toast(state.lang === 'ar' ? 'تم حفظ إعدادات التليجرام.' : 'Telegram settings saved.', 'success');
      }
      await loadSettings();
    } catch (err) { toast(err.message, 'error'); }
  };
  window.unlinkTelegramChat = async cid => {
    if (!(await vaiConfirm(state.lang === 'ar' ? 'فصل ارتباط هذه المحادثة من البوت؟' : 'Unlink this Telegram chat?'))) return;
    try {
      await api('/telegram/unlink', { method: 'POST', body: { chat_id: cid } });
      toast(state.lang === 'ar' ? 'تم فصل ارتباط الحساب.' : 'Chat unlinked.', 'info');
      checkTelegramStatus();
    } catch (err) { toast(err.message, 'error'); }
  };
  window.checkTelegramStatus = async () => {
    const box = document.getElementById('tg-status-box');
    const ar = state.lang === 'ar';
    try {
      const st = await api('/telegram/status');
      const uname = st.bot?.username ? `@${st.bot.username}` : '—';
      const linked = st.linked_users || [];
      const whUrl = st.webhook?.url || (ar ? 'غير مفعّل' : 'Not set');
      const listHtml = linked.length
        ? `<div style="margin-top:8px;display:flex;flex-direction:column;gap:6px">${linked.map(u => `<div class="feed-row" style="margin-bottom:0;padding:7px 10px">
            <div><b>${esc(u.user_name || u.username)}</b> <code class="mono at-handle" dir="ltr">@${esc(u.username)}</code> <span class="muted">(${esc(u.telegram_name || u.chat_id)})</span></div>
            <button type="button" class="btn btn-danger btn-sm" onclick="unlinkTelegramChat(${jsAttr(u.chat_id)})">${ar ? 'فصل' : 'Unlink'}</button>
          </div>`).join('')}</div>`
        : `<div class="muted" style="margin-top:6px">${ar ? 'لا توجد حسابات مرتبطة بالبوت بعد.' : 'No linked Telegram chats yet.'}</div>`;
      const whPart = isDev ? ` · Webhook: <code class="mono">${esc(whUrl)}</code>` : '';
      if (box) box.innerHTML = `<div>${ar ? 'البوت' : 'Bot'}: <b>${esc(uname)}</b> · ${ar ? 'الحسابات المرتبطة' : 'Linked'}: <b>${linked.length}</b>${whPart}</div>${listHtml}`;
    } catch (err) { toast(err.message, 'error'); }
  };
  window.testTelegramBot = async () => {
    try {
      const res = await api('/telegram/test', { method: 'POST', body: {} });
      toast(state.lang === 'ar' ? `تم إرسال رسالة الاختبار إلى ${res.sent_to} محادثة.` : `Test message sent to ${res.sent_to} chat(s).`, 'success');
    } catch (err) { toast(err.message, 'error'); }
  };
  window.importJsonFile = async input => {
    const file = input.files?.[0]; if (!file) return;
    try {
      const payload = JSON.parse(await file.text());
      const res = await api('/backup/import-json', { method: 'POST', body: payload });
      toast(`Imported ${res.counts.students} students, ${res.counts.attendance} records.`, 'success');
    } catch (err) { toast(err.message, 'error'); }
    input.value = '';
  };
  window.syncLateTiming = () => {
    const sel = document.getElementById('att-timing-sel'), inp = document.getElementById('late-min-in'), note = document.getElementById('late-note');
    if (!sel || !inp) return;
    const isEnd = sel.value === 'end';
    inp.disabled = isEnd;
    inp.style.opacity = isEnd ? '0.45' : '1';
    if (note) note.style.display = isEnd ? 'block' : 'none';
  };
  syncLateTiming();
  const sf = document.getElementById('set-form');
  if (sf) sf.onsubmit = async e => {
    e.preventDefault();
    const inp = document.getElementById('late-min-in');
    const wasDis = inp?.disabled; if (inp) inp.disabled = false;
    const fd = Object.fromEntries(new FormData(e.target));
    if (inp) inp.disabled = wasDis;
    try { await api('/settings', { method: 'PUT', body: fd }); toast('Settings saved.', 'success'); } catch (err) { toast(err.message, 'error'); }
  };
  const pf = document.getElementById('self-pw-form');
  if (pf) pf.onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    try { await api('/auth/change-password', { method: 'POST', body: fd }); e.target.reset(); toast('Password updated.', 'success'); }
    catch (err) { toast(err.message, 'error'); }
  };
}

/* ---------- Bilingual i18n (Arabic RTL / English LTR) ---------- */
const AR_DICT = {
  "Verified Attendance": "نظام الحضور الذكي",
  "Create Administrator": "إنشاء المدير الأول",
  "First-time setup. Create the primary administrator account.": "الإعداد الأولي للنظام — أنشئ حساب المدير الرئيسي.",
  "VAI Login": "تسجيل الدخول — VAI",
  "Sign in with your university account": "سجّل الدخول بحسابك الجامعي",
  "Name": "الاسم", "Name *": "الاسم *", "Username": "اسم المستخدم", "Username *": "اسم المستخدم *",
  "Password": "كلمة المرور", "Password *": "كلمة المرور *", "Confirm Password": "تأكيد كلمة المرور",
  "Confirm Password *": "تأكيد كلمة المرور *", "New Password *": "كلمة المرور الجديدة *", "Current Password *": "كلمة المرور الحالية *",
  "Account Security — Change Password": "أمان الحساب — تغيير كلمة المرور",
  "Sign In": "تسجيل الدخول", "Verifying...": "جارٍ التحقق...", "Show": "إظهار", "Hide": "إخفاء", "Sign Out": "تسجيل الخروج",
  "Default Camera": "الكاميرا الافتراضية", "No data for this report yet.": "لا توجد بيانات لهذا التقرير بعد.",
  "All Departments": "كل الأقسام", "Records": "السجلات", "My Attendance Log": "سجل حضوري",
  "Primary": "رئيسي", "Core": "أساسي", "Unlink": "إلغاء الربط", "Linked": "مرتبط",
  "Backup": "النسخ الاحتياطي", "Account Security": "أمان الحساب",
  "Light Glass": "المظهر الفاتح", "Dark Glass": "المظهر الداكن",
  "Dashboard": "لوحة التحكم", "Colleges": "حسابات الكليات", "Departments": "الأقسام", "Materials": "الملفات والملازم", "Schedules": "الجدول الأسبوعي", "Exams": "الامتحانات", "Students": "الطلاب", "Subjects": "المواد الدراسية", "Sections": "الشعب",
  "Lectures": "المحاضرات", "Attendance": "الحضور", "Reports": "التقارير", "Notifications": "الإشعارات", "Master Oversight": "الرقابة الشاملة", "Accounts": "الحسابات", "Settings": "الإعدادات",
  "Welcome to VAI — Verified Attendance Intelligence": "مرحبًا بك في VAI — نظام الذكاء الموثّق للحضور الجامعي",
  "Refresh": "تحديث", "Total Students": "إجمالي الطلاب", "Present Today": "الحضور اليوم", "Absent Today": "الغياب اليوم",
  "Attendance Rate": "نسبة الحضور", "Active Lectures": "المحاضرات النشطة", "Daily Attendance": "الحضور اليومي",
  "Weekly Attendance": "الحضور الأسبوعي", "Attendance by Section": "الحضور حسب الشعبة", "Attendance by Subject": "الحضور حسب المادة",
  "Last 14 days": "آخر 14 يومًا", "8-week trend": "اتجاه آخر 8 أسابيع", "30-day breakdown": "تفصيل آخر 30 يومًا",
  "Today's Lectures": "محاضرات اليوم", "Recent Check-Ins": "آخر عمليات الحضور",
  "No lectures scheduled for today.": "لا توجد محاضرات مجدولة اليوم.", "No attendance records yet.": "لا توجد سجلات حضور بعد.",
  "No attendance data yet": "لا توجد بيانات حضور بعد", "No data available": "لا توجد بيانات متاحة",
  "Directory, QR/NFC cards and individual profiles": "دليل الطلاب، بطاقات QR و NFC والملفات الشخصية",
  "Add Student": "إضافة طالب", "Edit Student": "تعديل طالب", "Save Student": "حفظ الطالب",
  "Import Excel (.xlsx)": "استيراد من Excel", "Excel Template": "قالب Excel", "Print Cards (A4)": "بطاقات الشعبة (A4)",
  "Student ID": "الرقم الجامعي", "Student ID *": "الرقم الجامعي *", "Full Name": "الاسم الكامل", "Full Name *": "الاسم الكامل *",
  "Department": "القسم", "Department *": "القسم *", "Section": "الشعبة", "Section *": "الشعبة *",
  "Phone": "رقم الهاتف", "Email": "البريد الإلكتروني",
  "Status": "الحالة", "Actions": "إجراءات", "Profile": "الملف", "ID Card (QR)": "بطاقة الحضور (QR)",
  "Copy QR Code": "نسخ رمز QR", "Print ID Card": "طباعة البطاقة", "Scan QR": "مسح QR",
  "Scanning QR Code...": "جارٍ قراءة رمز QR...", "Verifying Student ID Card": "جارٍ التحقق من بطاقة الحضور",
  "Edit": "تعديل", "Delete": "حذف", "Cancel": "إلغاء", "Close": "إغلاق",
  "All Sections": "كل الشعب", "All Subjects": "كل المواد", "All Statuses": "كل الحالات", "All Roles": "كل الأدوار",
  "Select Department": "اختر القسم", "Unassigned": "غير معيّن",
  "No Students Yet": "لا يوجد طلاب بعد", "Add your first student to begin tracking QR & NFC attendance.": "أضف أول طالب لبدء تتبع الحضور ببطاقات QR و NFC.",
  "Manage courses, instructors and section assignments": "إدارة المواد الدراسية والأساتذة والشعب المرتبطة",
  "Add Subject": "إضافة مادة", "Edit Subject": "تعديل مادة", "Save Subject": "حفظ المادة",
  "Code": "الرمز", "Subject Code *": "رمز المادة *", "Subject Name": "اسم المادة", "Subject Name *": "اسم المادة *",
  "Instructor": "الأستاذ", "Instructor Name": "اسم الأستاذ", "Assigned Sections": "الشعب المرتبطة",
  "No Subjects Yet": "لا توجد مواد بعد", "Create your first academic subject.": "أنشئ أول مادة دراسية.",
  "Departments, student cohorts and linked subjects": "الأقسام والشعب الدراسية والمواد المرتبطة",
  "Add Section": "إضافة شعبة", "Edit Section": "تعديل شعبة", "Save Section": "حفظ الشعبة",
  "Section Name *": "اسم أو رقم الشعبة *", "Section Name or Number *": "اسم أو رقم الشعبة *", "Linked Subjects": "المواد المرتبطة",
  "No Sections Yet": "لا توجد شعب بعد", "Create a section to group students and subjects.": "أنشئ شعبة لتنظيم الطلاب والمواد.",
  "Schedule lectures and open attendance sessions": "جدولة المحاضرات وفتح جلسات الحضور",
  "Create Lecture": "إنشاء محاضرة", "Save Lecture": "حفظ المحاضرة", "Date": "التاريخ", "Date *": "التاريخ *",
  "Time": "الوقت", "Start *": "البداية *", "End *": "النهاية *", "Room": "القاعة", "Subject": "المادة", "Subject *": "المادة *",
  "Start": "بدء", "Scan": "مسح", "Scanner": "الماسح", "Start Session": "بدء الجلسة", "Close Session": "إنهاء الجلسة",
  "No Lectures Scheduled": "لا توجد محاضرات مجدولة", "Create a lecture and start its session to launch VAI Scanner.": "أنشئ محاضرة وابدأ جلستها لتفعيل ماسح VAI.",
  "Centerpiece VAI Scanner and verified attendance logs": "ماسح VAI بالكاميرا وNFC وسجل الحضور الموثّق",
  "VAI Scanner": "ماسح VAI", "Quick Roll-Call": "التحضير السريع", "Attendance Records": "سجلات الحضور", "Install App": "تثبيت التطبيق",
  "Session Not Started": "الجلسة لم تبدأ بعد",
  "SUCCESS": "تم التحقق بنجاح",
  "Session Summary": "ملخص الجلسة", "Live Check-Ins": "الحضور المباشر", "Student": "الطالب", "No scans yet": "لا توجد عمليات مسح بعد",
  "Reports Center": "مركز التقارير", "Export Excel (.xlsx)": "تصدير التقرير (.xlsx)",
  "Export All Data (.xlsx)": "تصدير كل البيانات (Excel)", "Export Lecture Excel": "تصدير حضور المحاضرة (Excel)", "Excel": "إكسل", "Print / PDF": "طباعة / PDF",
  "Student Attendance": "حضور الطلاب", "Section Attendance": "حضور الشعب", "Subject Attendance": "حضور المواد",
  "Monthly Attendance": "الحضور الشهري", "Absence Report": "تقرير الغيابات", "Attendance Percentage": "نسبة الحضور",
  "Access Control": "إدارة الحسابات والصلاحيات", "Accounts, Role-Based Access Control (RBAC) and Audit Logs": "الحسابات، صلاحيات الأدوار (RBAC) وسجل التدقيق",
  "Account Management": "إدارة الحسابات", "Roles & Permissions": "الأدوار والصلاحيات", "Audit Logs": "سجل التدقيق",
  "Add Account": "إضافة حساب", "Edit Account": "تعديل الحساب", "Create Account": "إنشاء الحساب", "Save Changes": "حفظ التغييرات",
  "Update Password": "تحديث كلمة المرور", "Change Password": "تغيير الرمز", "New Password (Optional)": "كلمة مرور جديدة (اختياري)",
  "Administrator": "المدير الرئيسي (Administrator)", "Supervisor": "مشرف (Supervisor)", "Professor": "أستاذ (Professor)",
  "Doctor": "دكتور (Doctor)", "Head of Department": "رئيس قسم (Head of Department)",
  "Full system access": "صلاحية كاملة على النظام",
  "Manages students, lectures and attendance": "إدارة الطلاب والمحاضرات والحضور",
  "Manages own subjects, sections, students, lectures and attendance": "إدارة مواده وشعبه وطلابه ومحاضراته وحضوره فقط",
  "Teaches subjects, creates lectures for ready sections and records attendance": "تدريس المواد وإنشاء المحاضرات للشعب الجاهزة وتسجيل الحضور",
  "Teaches assigned subjects and records attendance": "تدريس المواد المسندة وتسجيل الحضور",
  "Records attendance for assigned subjects": "تسجيل الحضور للمواد المسندة له",
  "Department-wide visibility and reporting": "متابعة بيانات القسم والتقارير",
  "Views own profile and attendance": "عرض الطالب لملفه وحضوره الشخصي فقط",
  "Primary Administrator Only": "حصري للمشرف الرئيسي",
  "Disable": "تعطيل", "Enable": "تفعيل",
  "Role": "الدور", "Role *": "الدور *", "New Role": "دور جديد", "Save Role": "حفظ الدور",
  "Role Name *": "اسم الدور *", "Description": "الوصف", "Users": "المستخدمون", "Permissions": "الصلاحيات",
  "Timestamp": "الوقت والتاريخ", "Actor": "المستخدم", "Action": "العملية", "Entity": "الكيان", "Result": "النتيجة", "Details": "التفاصيل",
  "Appearance, institution policy and data backup": "المظهر، اللغة، سياسة الحضور والنسخ الاحتياطي",
  "Glass Theme": "المظهر الزجاجي", "Institution & Attendance Policy": "بيانات الجامعة وسياسة الحضور",
  "University Name": "اسم الجامعة", "College Name": "اسم الكلية", "Default Department": "القسم الافتراضي",
  "Attendance Recording Timing": "توقيت تسجيل حضور الطلبة",
  "At Start of Lecture (Apply Late Threshold)": "بداية المحاضرة (مع احتساب وقت التأخير)",
  "At End of Lecture / Exit (Disable Late Threshold)": "نهاية المحاضرة / عند الخروج (إلغاء وقت التأخير)",
  "Late threshold is disabled when recording attendance at lecture exit.": "يتم إلغاء احتساب التأخير تلقائيًا عند اختيار التسجيل في نهاية المحاضرة.",
  "Late Threshold (min)": "حد التأخير (دقيقة)", "Session Timeout (min)": "مهلة انتهاء الجلسة (دقيقة)",
  "Save Settings": "حفظ الإعدادات", "Backup & Portability": "النسخ الاحتياطي والاستيراد",
  "Cloud Sync (Offline-First)": "المزامنة السحابية (العمل بدون إنترنت)",
  "Work 100% offline in lecture halls on local SQLite, then sync automatically with your Vercel / Neon PostgreSQL cloud database whenever internet returns.": "اعمل بدون إنترنت بالكامل داخل القاعات على قاعدة البيانات المحلية، ثم تتم المزامنة تلقائيًا مع سحابة Vercel / Neon فور توفر الإنترنت.",
  "Cloud Database URL (Neon / PostgreSQL)": "رابط قاعدة البيانات السحابية (Neon / PostgreSQL)",
  "Auto-sync in background every 60 seconds when online": "مزامنة تلقائية في الخلفية كل 60 ثانية عند توفر الإنترنت",
  "Save Sync Settings": "حفظ إعدادات المزامنة", "Sync Now": "مزامنة الآن",
  "Create a local SQLite snapshot or export portable JSON.": "أنشئ نسخة احتياطية لقاعدة البيانات أو صدّر/استورد ملف JSON.",
  "Backup Database": "نسخ احتياطي للقاعدة", "Export JSON": "تصدير JSON", "Import JSON": "استيراد JSON",
  "Active": "نشط", "Disabled": "معطّل", "active": "نشط", "disabled": "معطّل",
  "present": "حاضر", "late": "متأخر", "absent": "غائب", "excused": "مجاز", "scheduled": "مجدولة", "closed": "مغلقة",
  "success": "ناجح", "failure": "فشل", "suspended": "موقوف", "graduated": "متخرج", "withdrawn": "منسحب",
  "Present": "حاضر", "Late": "متأخر", "Absent": "غائب", "Excused": "مجاز بعذر", "Monthly Attendance": "الحضور الشهري", "Rate": "النسبة",
  "Method": "الطريقة", "qr": "QR", "nfc": "NFC", "manual": "يدوي", "system": "تلقائي",
  "Absence Warnings & Critical Alerts": "تنبيهات الغياب والإنذارات الحرجة",
  "First Warning (10%+)": "إنذار أول (10%+)", "Final Warning (15%+)": "إنذار نهائي (15%+)", "Dismissal Risk (20%+)": "حرمان بالغياب (20%+)",
  "Default Camera (Laptop / USB)": "الكاميرا الافتراضية (لابتوب / USB)",
  "Start Camera QR": "فتح كاميرا QR", "Stop Camera": "إيقاف الكاميرا",
  "Sound: On": "صوت: مفعل", "Sound: Off": "صوت: صامت",
  "Good Morning": "صباح الخير", "Good Afternoon": "مساء الخير", "Good Evening": "مساء الخير",
};
const AR_PLACEHOLDERS = {
  "Full Name": "الاسم الكامل", "e.g. admin": "مثال: admin", "Min 8 chars, mixed": "8 أحرف على الأقل (أحرف وأرقام)",
  "Repeat password": "أعد إدخال كلمة المرور", "Enter username": "أدخل اسم المستخدم", "Enter password": "أدخل كلمة المرور",
  "Search name, Student ID or NFC...": "ابحث بالاسم أو الرقم الجامعي أو بطاقة NFC...",
  "Search student, ID or subject...": "ابحث بالطالب أو الرقم أو المادة...",
  "Search by name or username...": "ابحث بالاسم أو اسم المستخدم...",
  "Auto-filled if section selected": "يُملأ تلقائيًا عند اختيار الشعبة",
  "e.g. CS301": "مثال: CS301", "e.g. Software Engineering": "مثال: هندسة البرمجيات",
  "e.g. Section A": "مثال: 1 أو 2 أو الشعبة أ", "e.g. 1, 2, A, or Section A": "مثال: 1 أو 2 أو أ أو الشعبة أ", "e.g. Computer Science": "مثال: علوم الحاسوب",
  "e.g. Hall B-204": "مثال: قاعة B-204", "e.g. Ahmed Ali": "مثال: أحمد علي", "e.g. ahmed": "مثال: ahmed",
  "e.g. College of Computer Science": "مثال: كلية علوم الحاسوب وتكنولوجيا المعلومات",
  "Scan Student QR Card here (USB QR Reader) or enter Student ID...": "وجّه بطاقة QR للقارئ هنا أو أدخل الرقم الجامعي واضغط Enter...",
};

state.lang = localStorage.getItem('vai_lang') || 'ar';
function translateNode(root) {
  if (state.lang !== 'ar' || !root) return;
  const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walk.nextNode())) {
    const raw = n.nodeValue;
    const trimmed = raw.trim();
    if (!trimmed) continue;
    if (AR_DICT[trimmed]) {
      n.nodeValue = raw.replace(trimmed, AR_DICT[trimmed]);
    } else if (trimmed.startsWith('Good Morning, ') || trimmed.startsWith('Good Afternoon, ') || trimmed.startsWith('Good Evening, ')) {
      const idx = trimmed.indexOf(', ');
      const g = trimmed.slice(0, idx);
      if (AR_DICT[g]) n.nodeValue = `${AR_DICT[g]}، ${trimmed.slice(idx + 2)}`;
    }
  }
  root.querySelectorAll?.('[placeholder]').forEach(el => {
    const ph = el.getAttribute('placeholder');
    if (AR_PLACEHOLDERS[ph]) el.setAttribute('placeholder', AR_PLACEHOLDERS[ph]);
  });
}

let _obsPaused = false;
const _i18nObserver = new MutationObserver(muts => {
  if (_obsPaused || state.lang !== 'ar') return;
  _obsPaused = true;
  for (const m of muts) {
    if (m.target?.classList?.contains('kpi-val')) continue;
    for (const node of m.addedNodes) {
      if (node.nodeType === 1) {
        const tag = node.tagName;
        if (tag === 'SVG' || tag === 'CANVAS' || tag === 'VIDEO' || tag === 'SCRIPT') continue;
        translateNode(node);
      } else if (node.nodeType === 3 && node.parentElement && !node.parentElement.classList.contains('kpi-val')) {
        translateNode(node.parentElement);
      }
    }
  }
  _obsPaused = false;
});
_i18nObserver.observe(document.body, { childList: true, subtree: true });

function setLang(lang) {
  state.lang = lang;
  localStorage.setItem('vai_lang', lang);
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  const ar = lang === 'ar';
  const lb = document.getElementById('lang-toggle-btn');
  if (lb) lb.textContent = ar ? 'EN' : 'عربي';
  const mlb = document.getElementById('mobile-lang-btn');
  if (mlb) mlb.textContent = ar ? 'EN' : 'عربي';
  const ab = document.getElementById('auth-lang-btn');
  if (ab) ab.textContent = ar ? 'English' : 'العربية';
  const loBtn = document.getElementById('logout-btn');
  if (loBtn) loBtn.textContent = ar ? 'تسجيل الخروج' : 'Sign Out';
  const pwaBtn = document.getElementById('pwa-install-btn');
  if (pwaBtn) pwaBtn.textContent = ar ? 'تثبيت التطبيق' : 'Install App';
  const brandSub = document.getElementById('sidebar-brand-sub');
  if (brandSub) brandSub.textContent = ar ? 'نظام الحضور الذكي' : 'Verified Attendance';
  document.querySelectorAll('.vai-dev-credit').forEach(el => {
    el.setAttribute('aria-label', 'علي سامي Developed by Ali Sami');
    const lbl = el.querySelector('.vai-dev-lbl');
    const nm = el.querySelector('.vai-dev-name');
    if (nm) nm.textContent = 'علي سامي';
    if (lbl) lbl.textContent = 'Developed by Ali Sami';
  });
  if (state.user) {
    const uRole = document.getElementById('u-role');
    if (uRole) uRole.innerHTML = `${esc(ar ? (AR_DICT[state.user.role] || state.user.role) : state.user.role)} · <span class="at-handle">@${esc(state.user.username)}</span>`;
  }
  setTheme(document.documentElement.getAttribute('data-theme') || 'dark');
  if (state.user) { buildNav(); navigate(state.page); }
  else if (document.getElementById('auth-screen').classList.contains('active')) { showAuth(); }
  translateNode(document.body);
}
function toggleLang() { setLang(state.lang === 'ar' ? 'en' : 'ar'); }

/* ---------- PWA Install, Offline Card & Web Push Engine ---------- */
let _deferredPwaPrompt = null;
function isPwaStandalone() {
  return !!(window.matchMedia?.('(display-mode: standalone)')?.matches || window.navigator?.standalone === true);
}
function isIosDevice() {
  return /iphone|ipad|ipod/i.test(navigator.userAgent || '') || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
}
function updatePwaInstallButtons() {
  const btn = document.getElementById('pwa-install-btn');
  if (!btn) return;
  const show = !isPwaStandalone() && (!!_deferredPwaPrompt || isIosDevice() || state.user?.role === 'Student');
  btn.style.display = show ? 'inline-flex' : 'none';
}
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault();
  _deferredPwaPrompt = e;
  updatePwaInstallButtons();
});
window.addEventListener('appinstalled', () => {
  _deferredPwaPrompt = null;
  updatePwaInstallButtons();
  document.getElementById('stu-login-install-btn')?.remove();
  toast(state.lang === 'ar' ? 'تم تثبيت تطبيق VAI بنجاح!' : 'VAI App installed!', 'success');
});
async function installPwaApp() { return triggerPwaInstall(); }
async function triggerPwaInstall() {
  const ar = state.lang === 'ar';
  if (_deferredPwaPrompt) {
    _deferredPwaPrompt.prompt();
    const res = await _deferredPwaPrompt.userChoice.catch(() => ({}));
    if (res?.outcome === 'accepted') {
      _deferredPwaPrompt = null;
      updatePwaInstallButtons();
    }
    return;
  }
  const ios = isIosDevice();
  openModal(
    ar ? 'تثبيت تطبيق VAI على هاتفك' : 'Install VAI App',
    ios
      ? `<div style="display:flex;flex-direction:column;gap:12px;line-height:1.7">
          <p class="muted" style="font-size:13px">${ar ? 'لتثبيت بوابة الطالب كتطبيق حقيقي على آيفون وتفعيل الإشعارات الفورية:' : 'To install on iPhone/iPad and enable push alerts:'}</p>
          <div class="feed-row" style="margin:0"><b>1.</b> <span style="flex:1">${ar ? 'افتح الرابط في متصفح <b>Safari</b> واضغط على زر <b>المشاركة (Share ⬆️)</b> أسفل الشاشة.' : 'Open in Safari and tap the Share button.'}</span></div>
          <div class="feed-row" style="margin:0"><b>2.</b> <span style="flex:1">${ar ? 'اختر <b>«إضافة إلى الشاشة الرئيسية» (Add to Home Screen)</b> ثم اضغط <b>إضافة</b>.' : 'Tap "Add to Home Screen", then Add.'}</span></div>
          <div class="feed-row" style="margin:0"><b>3.</b> <span style="flex:1">${ar ? 'افتح التطبيق من الشاشة الرئيسية واضغط <b>«تفعيل الإشعارات»</b>.' : 'Launch from Home Screen and tap Enable Push.'}</span></div>
          <div style="text-align:end;margin-top:4px"><button type="button" class="btn btn-primary btn-sm" onclick="closeModal()">${ar ? 'حسناً' : 'Got it'}</button></div>
        </div>`
      : `<div style="display:flex;flex-direction:column;gap:12px;line-height:1.7">
          <p class="muted" style="font-size:13px">${ar ? 'يمكنك تثبيت بوابة الطالب كتطبيق على جهازك بخطوتين:' : 'Install the Student Portal app in 2 steps:'}</p>
          <div class="feed-row" style="margin:0"><b>1.</b> <span style="flex:1">${ar ? 'افتح قائمة المتصفح (⋮ في Chrome/Edge).' : 'Open the browser menu (⋮ in Chrome/Edge).'}</span></div>
          <div class="feed-row" style="margin:0"><b>2.</b> <span style="flex:1">${ar ? 'اختر <b>«تثبيت التطبيق» (Install app)</b> أو <b>«الإضافة إلى الشاشة الرئيسية»</b>.' : 'Choose "Install app" or "Add to Home Screen".'}</span></div>
          <div style="text-align:end;margin-top:4px"><button type="button" class="btn btn-primary btn-sm" onclick="closeModal()">${ar ? 'حسناً' : 'Got it'}</button></div>
        </div>`
  );
}

function openOfflineStudentCard() {
  const ar = state.lang === 'ar';
  try {
    const cached = JSON.parse(localStorage.getItem('vai_offline_card') || 'null');
    if (!cached?.card || !cached?.student) {
      toast(ar ? 'لا توجد بطاقة محفوظة على هذا الجهاز بعد.' : 'No offline card cached yet.', 'warning');
      return;
    }
    const { front } = buildLuxuryCardFaces(cached.card, cached.student, ar);
    openModal(
      ar ? 'بطاقة الحضور (الوضع بدون إنترنت)' : 'Attendance Card (Offline)',
      `<div style="display:flex;flex-direction:column;align-items:center;gap:12px">
        <div class="vai-card-inline" style="width:100%" oncontextmenu="return false">${front}</div>
        <div class="muted" style="font-size:12px;text-align:center">${ar ? 'يمكنك عرض هذا الرمز للأستاذ لتسجيل حضورك حتى بدون اتصال بالإنترنت.' : 'Show this QR code to your instructor even while offline.'}</div>
      </div>`,
      { wide: true }
    );
  } catch (_) {}
}

function urlBase64ToUint8Array(base64String) {
  const padding = '='.repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding).replace(/-/g, '+').replace(/_/g, '/');
  const raw = atob(base64);
  const out = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
  return out;
}

async function _getOrRegisterSw() {
  if (!('serviceWorker' in navigator)) return null;
  let reg = await navigator.serviceWorker.getRegistration('/').catch(() => null);
  if (!reg) reg = await navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(() => null);
  if (reg && !reg.active) {
    await Promise.race([
      navigator.serviceWorker.ready,
      new Promise(r => setTimeout(r, 3000)),
    ]).catch(() => {});
  }
  return reg;
}

async function getWebPushClientState() {
  const iosNeedsInstall = isIosDevice() && !isPwaStandalone();
  if (iosNeedsInstall) return { supported: true, subscribed: false, status: 'ios-install', needsIosInstall: true };
  if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) {
    return { supported: false, subscribed: false, status: 'unsupported', needsIosInstall: false };
  }
  const perm = Notification.permission;
  try {
    const reg = await navigator.serviceWorker.getRegistration('/');
    const sub = reg ? await reg.pushManager.getSubscription() : null;
    return { supported: true, subscribed: !!(sub && perm === 'granted'), status: perm, needsIosInstall: false, sub };
  } catch (_) {
    return { supported: true, subscribed: false, status: perm, needsIosInstall: false };
  }
}

async function syncWebPushSilent() {
  try {
    if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) return;
    if (Notification.permission !== 'granted') return;
    const reg = await _getOrRegisterSw();
    if (!reg || !reg.pushManager) return;
    let sub = await reg.pushManager.getSubscription();
    if (!sub) {
      const cfg = await api('/notifications/vapid-key').catch(() => null);
      if (!cfg?.supported || !cfg?.public_key) return;
      sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(cfg.public_key),
      });
    }
    if (sub) {
      await api('/notifications/subscribe', { method: 'POST', body: sub.toJSON() }).catch(() => {});
    }
  } catch (_) {}
}

async function enableWebPush(btn) {
  const ar = state.lang === 'ar';
  if (isIosDevice() && !isPwaStandalone()) {
    triggerPwaInstall();
    return;
  }
  if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) {
    toast(ar ? 'متصفحك الحالي لا يدعم إشعارات Web Push.' : 'Your browser does not support Web Push.', 'warning');
    return;
  }
  if (btn) btn.disabled = true;
  try {
    const perm = await Notification.requestPermission();
    if (perm !== 'granted') {
      toast(ar ? 'تم رفض إذن الإشعارات. يمكنك تفعيله من إعدادات المتصفح.' : 'Notification permission denied.', 'warning');
      return;
    }
    const cfg = await api('/notifications/vapid-key');
    if (!cfg?.supported || !cfg?.public_key) {
      throw new Error(ar ? 'خادم الإشعارات غير جاهز حالياً.' : 'Push server not configured.');
    }
    const reg = await _getOrRegisterSw();
    if (!reg || !reg.pushManager) {
      throw new Error(ar ? 'تعذر تشغيل Service Worker في هذا المتصفح.' : 'Service Worker unavailable.');
    }
    let sub = await reg.pushManager.getSubscription();
    if (!sub) {
      sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(cfg.public_key),
      });
    }
    await api('/notifications/subscribe', { method: 'POST', body: sub.toJSON() });
    document.getElementById('stu-push-bar')?.remove();
    toast(ar ? 'تم تفعيل إشعارات التطبيق بنجاح! ستصلك تنبيهات الكلية فوراً.' : 'Push notifications enabled!', 'success');
    if (state.page === 'notifications') loadNotifications();
  } catch (err) {
    toast(err.message || (ar ? 'تعذر تفعيل الإشعارات.' : 'Failed to enable push.'), 'error');
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function disableWebPush(btn) {
  const ar = state.lang === 'ar';
  if (btn) btn.disabled = true;
  try {
    const reg = await navigator.serviceWorker.getRegistration('/');
    const sub = reg ? await reg.pushManager.getSubscription() : null;
    if (sub) {
      await api('/notifications/unsubscribe', { method: 'POST', body: { endpoint: sub.endpoint } }).catch(() => {});
      await sub.unsubscribe().catch(() => {});
    }
    toast(ar ? 'تم إيقاف إشعارات هذا الجهاز.' : 'Push notifications disabled for this device.', 'info');
    if (state.page === 'notifications') loadNotifications();
  } catch (err) {
    toast(err.message, 'error');
  } finally {
    if (btn) btn.disabled = false;
  }
}

function setUnreadBadge(cnt) {
  state.unreadNotifs = Number(cnt) || 0;
  const navB = document.getElementById('nav-notif-badge');
  if (navB) {
    navB.textContent = state.unreadNotifs > 99 ? '99+' : String(state.unreadNotifs);
    navB.style.display = state.unreadNotifs > 0 ? 'inline-flex' : 'none';
  }
  const mobDot = document.getElementById('mobile-bell-dot');
  if (mobDot) {
    mobDot.textContent = state.unreadNotifs > 9 ? '9+' : String(state.unreadNotifs);
    mobDot.classList.toggle('show', state.unreadNotifs > 0);
  }
}

let _stuNotifPollTimer = null;
let _lastSeenNotifId = null;

async function refreshUnreadBadge(announceNew = true) {
  if (!state.user || state.user.role !== 'Student') return;
  try {
    const data = await api('/notifications/inbox');
    const items = data?.items || [];
    setUnreadBadge(data?.unread_count || 0);
    const topId = items.length ? Number(items[0].id || 0) : 0;
    if (_lastSeenNotifId === null) {
      _lastSeenNotifId = topId;
      return;
    }
    if (topId > _lastSeenNotifId) {
      const fresh = items.filter(n => Number(n.id || 0) > _lastSeenNotifId && !n.is_read);
      _lastSeenNotifId = topId;
      if (announceNew && fresh.length) {
        const latest = fresh[0];
        toast(latest.title ? `${latest.title}: ${latest.body || ''}` : (latest.body || ''), latest.priority === 'urgent' ? 'warning' : 'info');
        if (state.page === 'notifications') loadNotifications();
        else if (state.page === 'dashboard' && latest.priority === 'urgent') loadDashboard();
      }
    }
  } catch (_) {}
}

function startStudentNotifPoll() {
  if (_stuNotifPollTimer) clearInterval(_stuNotifPollTimer);
  _lastSeenNotifId = null;
  _stuNotifPollTimer = setInterval(() => {
    if (document.visibilityState === 'visible' && state.user?.role === 'Student') {
      refreshUnreadBadge(true);
    }
  }, 15000);
}

document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible' && state.user?.role === 'Student') {
    refreshUnreadBadge(true);
  }
});

async function markNotifRead(id, removeBanner = false) {
  try {
    await api(`/notifications/${id}/read`, { method: 'POST', body: {} });
    if (removeBanner) document.getElementById(`urgent-banner-${id}`)?.remove();
    setUnreadBadge(Math.max(0, (state.unreadNotifs || 0) - 1));
    if (state.page === 'notifications') loadNotifications();
  } catch (_) {}
}

async function markAllNotifsRead() {
  try {
    await api('/notifications/read-all', { method: 'POST', body: {} });
    setUnreadBadge(0);
    toast(state.lang === 'ar' ? 'تم تحديد جميع الإشعارات كمقروءة.' : 'All notifications marked as read.', 'success');
    if (state.page === 'notifications') loadNotifications();
  } catch (err) { toast(err.message, 'error'); }
}

/* ---------- Notifications Center Page (Student Inbox + Dev/College Broadcast) ---------- */
async function loadNotifications() {
  const el = document.getElementById('page-notifications');
  const ar = state.lang === 'ar';
  const u = state.user;
  if (!u) return;

  // Student View: Push Toggle + Inbox
  if (u.role === 'Student') {
    const [inbox, pushSt] = await Promise.all([
      api('/notifications/inbox').catch(() => ({ items: [], unread_count: 0, my_devices: 0 })),
      getWebPushClientState(),
    ]);
    setUnreadBadge(inbox.unread_count || 0);
    const items = inbox.items || [];
    const statusText = pushSt.subscribed
      ? (ar ? 'مفعّلة على هذا الجهاز — ستصلك الإشعارات حتى لو التطبيق مغلق' : 'Active on this device')
      : pushSt.needsIosInstall
        ? (ar ? 'يتطلب التثبيت على الشاشة الرئيسية أولاً (آيفون/آيباد)' : 'Install to Home Screen first (iOS)')
        : pushSt.status === 'denied'
          ? (ar ? 'مرفوضة من إعدادات المتصفح — فعّل الإذن من إعدادات الموقع' : 'Blocked in browser settings')
          : (ar ? 'غير مفعّلة بعد — اضغط لتفعيل إشعارات الكلية الفورية' : 'Not enabled yet');
    const actionBtn = pushSt.subscribed
      ? `<button type="button" class="btn btn-sm" onclick="disableWebPush(this)">${ar ? 'إيقاف على هذا الجهاز' : 'Disable'}</button>`
      : pushSt.needsIosInstall
        ? `<button type="button" class="btn btn-primary btn-sm" onclick="triggerPwaInstall()">${icon('phone', 14)} <span>${ar ? 'تثبيت التطبيق' : 'Install App'}</span></button>`
        : `<button type="button" class="btn btn-primary btn-sm" onclick="enableWebPush(this)">${icon('bell', 14)} <span>${ar ? 'تفعيل الإشعارات' : 'Enable Push'}</span></button>`;

    el.innerHTML = `
      <div class="page-header stu-sec-anim">
        <div>
          <div class="page-title">${ar ? 'الإشعارات والتبليغات' : 'Notifications'}</div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${(inbox.unread_count || 0) > 0 ? `<button type="button" class="btn btn-sm" onclick="markAllNotifsRead()">${icon('check', 14)} <span>${ar ? 'تحديد الكل كمقروء' : 'Mark All Read'}</span></button>` : ''}
          ${!isPwaStandalone() ? `<button type="button" class="btn btn-sm" onclick="triggerPwaInstall()">${icon('phone', 14)} <span>${ar ? 'تثبيت التطبيق' : 'Install App'}</span></button>` : ''}
        </div>
      </div>
      <div class="glass notif-banner stu-sec-anim">
        <div style="display:flex;align-items:center;gap:10px;min-width:0;flex:1">
          <span class="kpi-ico" style="color:${pushSt.subscribed ? 'var(--emerald)' : 'var(--cyan)'}">${icon('bell', 16)}</span>
          <div style="min-width:0">
            <div style="font-weight:700;font-size:13.5px">${ar ? 'حالة الإشعارات الفورية (Web Push)' : 'Push Notifications Status'}</div>
            <div class="muted" style="font-size:12px">${statusText}</div>
          </div>
        </div>
        ${actionBtn}
      </div>
      ${items.length ? `<div style="display:flex;flex-direction:column;gap:12px">${items.map(n => `
        <div class="glass notif-card ${!n.is_read ? 'unread' : ''} ${n.priority === 'urgent' ? 'urgent' : ''}" ${!n.is_read ? `style="cursor:pointer" onclick="markNotifRead(${n.id})"` : ''}>
          <div class="notif-head">
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
              ${n.priority === 'urgent' ? `<span class="badge b-absent">${ar ? 'عاجل' : 'Urgent'}</span>` : ''}
              ${!n.is_read ? `<span class="badge b-scheduled">${ar ? 'جديد' : 'New'}</span>` : ''}
              <b style="font-size:14.5px">${esc(n.title)}</b>
            </div>
            <span class="muted mono" style="font-size:11.5px">${esc(_fmtDateTime12h(n.created_at))}</span>
          </div>
          <div class="notif-body">${esc(n.body)}</div>
          <div class="notif-meta">
            <span>${esc(n.sender_name || 'VAI')}</span>
            ${n.sender_role ? `<span>· ${esc(n.sender_role)}</span>` : ''}
            ${n.target_label ? `<span>· ${esc(n.target_label)}</span>` : ''}
          </div>
        </div>`).join('')}</div>`
      : `<div class="glass empty-state">${icon('bell', 38)}<div class="section-title">${ar ? 'لا توجد إشعارات بعد' : 'No Notifications Yet'}</div><div class="muted">${ar ? 'عندما ترسل كليتك إشعاراً سيظهر هنا فوراً.' : 'Announcements from your college will appear here.'}</div></div>`}`;
    return;
  }

  // Developer & College Admin / Staff Broadcast Console
  const isDev = !!u.is_platform_developer;
  const [ov, colleges, depts, secs, stus] = await Promise.all([
    api('/notifications/sent').catch(() => ({ stats: {}, items: [] })),
    isDev ? api('/platform/colleges').catch(() => []) : Promise.resolve([]),
    !isDev ? api('/departments').catch(() => []) : Promise.resolve([]),
    !isDev ? api('/sections').catch(() => []) : Promise.resolve([]),
    !isDev ? api('/students').catch(() => []) : Promise.resolve([]),
  ]);
  const st = ov.stats || {};
  const items = ov.items || [];
  const targetOpts = isDev
    ? `<option value="all">${ar ? 'جميع طلاب المنصة (كل الكليات)' : 'All Platform Students'}</option>
       <option value="college">${ar ? 'كلية محددة' : 'Specific College'}</option>`
    : `<option value="college">${ar ? 'جميع طلاب الكلية' : 'All College Students'}</option>
       <option value="department">${ar ? 'قسم محدد' : 'Specific Department'}</option>
       <option value="section">${ar ? 'شعبة محددة' : 'Specific Section'}</option>
       <option value="student">${ar ? 'طالب محدد' : 'Specific Student'}</option>`;

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">${ar ? 'مركز الإشعارات للطلاب' : 'Student Notifications Center'}</div>
      </div>
      <button type="button" class="btn btn-sm" onclick="loadNotifications()">${ar ? 'تحديث' : 'Refresh'}</button>
    </div>
    <div class="kpi-grid cols-3">
      <div class="glass kpi-card"><div class="kpi-label"><span>${ar ? 'الأجهزة المشتركة (Push)' : 'Subscribed Devices'}</span><span class="kpi-ico">${icon('phone', 16)}</span></div><div class="kpi-val">${st.subscribed_devices || 0}</div></div>
      <div class="glass kpi-card"><div class="kpi-label"><span>${ar ? 'الطلاب المفعّلون للإشعارات' : 'Subscribed Students'}</span><span class="kpi-ico">${icon('students', 16)}</span></div><div class="kpi-val">${st.subscribed_students || 0}</div></div>
      <div class="glass kpi-card"><div class="kpi-label"><span>${ar ? 'الإشعارات المرسلة' : 'Sent Announcements'}</span><span class="kpi-ico">${icon('bell', 16)}</span></div><div class="kpi-val">${st.total_sent || 0}</div></div>
    </div>
    <div class="glass" style="padding:20px">
      <div class="section-title" style="margin-bottom:14px">${ar ? 'إرسال إشعار جديد للطلاب' : 'Send New Notification'}</div>
      <form id="notif-send-form" style="display:flex;flex-direction:column;gap:12px">
        <div class="split-2">
          <div class="field" style="margin:0"><label class="field-lbl">${ar ? 'الفئة المستهدفة' : 'Target Audience'}</label>
            <select name="target_type" id="notif-target-type">${targetOpts}</select>
          </div>
          <div class="field" style="margin:0"><label class="field-lbl">${ar ? 'الأولوية' : 'Priority'}</label>
            <select name="priority">
              <option value="normal">${ar ? 'إشعار عادي' : 'Normal Notification'}</option>
              <option value="urgent">${ar ? 'عاجل ومثبّت أعلى شاشة الطالب' : 'Urgent (Pinned Banner)'}</option>
            </select>
          </div>
        </div>
        ${isDev ? `<div class="field" id="notif-pick-college" style="display:none;margin:0"><label class="field-lbl">${ar ? 'اختر الكلية' : 'Select College'}</label>
          <select name="college_id"><option value="">—</option>${(colleges || []).map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select>
        </div>` : `
        <div class="field" id="notif-pick-dept" style="display:none;margin:0"><label class="field-lbl">${ar ? 'اختر القسم' : 'Select Department'}</label>
          <select name="department_id"><option value="">—</option>${(depts || []).map(d => `<option value="${d.id}">${esc(d.name)}</option>`).join('')}</select>
        </div>
        <div class="field" id="notif-pick-sec" style="display:none;margin:0"><label class="field-lbl">${ar ? 'اختر الشعبة' : 'Select Section'}</label>
          <select name="section_id"><option value="">—</option>${(secs || []).map(s => `<option value="${s.id}">${esc(s.department ? `${s.department} — ${s.name}` : s.name)}</option>`).join('')}</select>
        </div>
        <div class="field" id="notif-pick-stu" style="display:none;margin:0"><label class="field-lbl">${ar ? 'اختر الطالب' : 'Select Student'}</label>
          <select name="student_id"><option value="">—</option>${(stus || []).slice(0, 300).map(s => `<option value="${s.id}">${esc(s.full_name)} (${esc(s.student_number)})</option>`).join('')}</select>
        </div>`}
        <div class="field" style="margin:0"><label class="field-lbl">${ar ? 'عنوان الإشعار *' : 'Title *'}</label>
          <input name="title" required maxlength="200" placeholder="${ar ? 'مثال: تنبيه بخصوص موعد المحاضرة أو الامتحان' : 'e.g. Important Schedule Update'}"/>
        </div>
        <div class="field" style="margin:0"><label class="field-lbl">${ar ? 'نص الإشعار *' : 'Message *'}</label>
          <textarea name="body" required rows="3" maxlength="2000" placeholder="${ar ? 'اكتب تفاصيل التبليغ للطلاب...' : 'Write your message for students...'}"></textarea>
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:4px">
          <label style="display:inline-flex;align-items:center;gap:8px;cursor:pointer;font-size:13px">
            <input type="checkbox" name="also_telegram" value="1" style="width:16px;height:16px;flex-shrink:0;margin:0;accent-color:var(--cyan)"/>
            <span>${ar ? 'إرسال نسخة أيضاً عبر بوت التليجرام للطلاب المرتبطين' : 'Also mirror to linked Telegram bot chats'}</span>
          </label>
          <button type="submit" class="btn btn-primary" id="notif-submit-btn">${icon('send', 15)} <span>${ar ? 'إرسال الإشعار الآن' : 'Send Notification'}</span></button>
        </div>
      </form>
    </div>
    <div class="glass" style="padding:20px">
      <div class="section-title" style="margin-bottom:14px">${ar ? `سجل الإشعارات المرسلة (${items.length})` : `Sent History (${items.length})`}</div>
      ${items.length ? `<div style="display:flex;flex-direction:column;gap:10px">${items.map(n => `
        <div class="feed-row" style="flex-direction:column;align-items:stretch;gap:8px;margin:0">
          <div class="notif-head">
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
              ${n.priority === 'urgent' ? `<span class="badge b-absent">${ar ? 'عاجل' : 'Urgent'}</span>` : ''}
              <b>${esc(n.title)}</b>
              <span class="code-pill">${esc(n.target_label)}</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px">
              <span class="muted mono" style="font-size:11.5px">${esc(_fmtDateTime12h(n.created_at))}</span>
              <button type="button" class="btn btn-danger btn-sm" onclick="deleteSentNotif(${n.id})">${ar ? 'حذف' : 'Delete'}</button>
            </div>
          </div>
          <div class="notif-body" style="font-size:13px">${esc(n.body)}</div>
          <div class="notif-meta">
            <span>${ar ? `إشعار جهاز: ${n.push_sent}` : `Push: ${n.push_sent}`}</span>
            ${n.telegram_sent ? `<span>· ${ar ? `تيليجرام: ${n.telegram_sent}` : `Telegram: ${n.telegram_sent}`}</span>` : ''}
            <span>· ${ar ? `قرأه: ${n.read_count} طالب` : `Read: ${n.read_count}`}</span>
          </div>
        </div>`).join('')}</div>`
      : `<div class="muted">${ar ? 'لم ترسل أي إشعارات بعد.' : 'No announcements sent yet.'}</div>`}
    </div>`;

  const sel = document.getElementById('notif-target-type');
  const syncPickers = () => {
    const v = sel?.value || '';
    const toggle = (id, show) => { const x = document.getElementById(id); if (x) x.style.display = show ? '' : 'none'; };
    toggle('notif-pick-college', v === 'college' && isDev);
    toggle('notif-pick-dept', v === 'department');
    toggle('notif-pick-sec', v === 'section');
    toggle('notif-pick-stu', v === 'student');
  };
  if (sel) { sel.onchange = syncPickers; syncPickers(); }

  document.getElementById('notif-send-form').onsubmit = async e => {
    e.preventDefault();
    const btn = document.getElementById('notif-submit-btn');
    btn.disabled = true;
    try {
      const fd = Object.fromEntries(new FormData(e.target));
      fd.also_telegram = !!e.target.querySelector('[name="also_telegram"]')?.checked;
      const res = await api('/notifications/send', { method: 'POST', body: fd });
      toast(
        ar
          ? `تم نشر الإشعار بنجاح! (وصول فوري: ${res.push_sent} جهاز${res.telegram_sent ? ` · تيليجرام: ${res.telegram_sent}` : ''})`
          : `Notification sent! (Push: ${res.push_sent}${res.telegram_sent ? ` · Telegram: ${res.telegram_sent}` : ''})`,
        'success'
      );
      loadNotifications();
    } catch (err) {
      toast(err.message, 'error');
      btn.disabled = false;
    }
  };
}

async function deleteSentNotif(id) {
  const ar = state.lang === 'ar';
  if (!(await vaiConfirm(ar ? 'هل أنت متأكد من حذف هذا الإشعار؟' : 'Delete this notification?'))) return;
  try {
    await api(`/notifications/${id}`, { method: 'DELETE' });
    toast(state.lang === 'ar' ? 'تم حذف الإشعار.' : 'Notification deleted.', 'warning');
    loadNotifications();
  } catch (err) { toast(err.message, 'error'); }
}

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(() => {});
  });
  navigator.serviceWorker.addEventListener('message', ev => {
    const msg = ev.data || {};
    if (msg.type === 'vai:push') {
      const pl = msg.payload || {};
      toast(pl.title ? `${pl.title}: ${pl.body || ''}` : (pl.body || 'إشعار جديد'), pl.priority === 'urgent' ? 'warning' : 'info');
      refreshUnreadBadge();
      if (state.page === 'notifications') loadNotifications();
      if (state.page === 'exams' && String(pl.url || '').includes('#exams')) refreshExamsList(true);
    } else if (msg.type === 'vai:open-notifications' && state.user) {
      const u = String(msg.url || '');
      const hashIdx = u.indexOf('#');
      const target = hashIdx >= 0 ? u.slice(hashIdx + 1) : 'notifications';
      if (target && document.getElementById('page-' + target) && NAV_SPECS.some(x => x[0] === target && x[3]())) {
        navigate(target);
      } else {
        navigate('notifications');
      }
    }
  });
}

/* ---------- Boot ---------- */
document.getElementById('splash-logo-slot').innerHTML = vaiLogoSVG(68);
document.getElementById('sidebar-logo-slot').innerHTML = vaiLogoSVG(32);
const _ml = document.getElementById('mobile-logo-slot'); if (_ml) _ml.innerHTML = vaiLogoSVG(24);
document.documentElement.lang = state.lang;
document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
setTheme(localStorage.getItem('vai_theme') || 'dark');
const _lo0 = document.getElementById('logout-btn'); if (_lo0) _lo0.textContent = state.lang === 'ar' ? 'تسجيل الخروج' : 'Sign Out';
const _pw0 = document.getElementById('pwa-install-btn'); if (_pw0) _pw0.textContent = state.lang === 'ar' ? 'تثبيت التطبيق' : 'Install App';
const _lb0 = document.getElementById('lang-toggle-btn'); if (_lb0) _lb0.textContent = state.lang === 'ar' ? 'EN' : 'عربي';
const _mlb0 = document.getElementById('mobile-lang-btn'); if (_mlb0) _mlb0.textContent = state.lang === 'ar' ? 'EN' : 'عربي';
const _ab0 = document.getElementById('auth-lang-btn'); if (_ab0) _ab0.textContent = state.lang === 'ar' ? 'English' : 'العربية';
setTimeout(async () => {
  document.getElementById('splash').classList.add('hide');
  await showAuth();
  translateNode(document.body);
}, 550);
