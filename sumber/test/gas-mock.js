// Tiruan lingkungan Google Apps Script untuk menguji Code.gs di Node.
const fs = require('fs'), vm = require('vm'), crypto = require('crypto'), zlib = require('zlib');
// Blob tiruan: menyimpan byte asli supaya gzip/ungzip/base64 bisa diuji seperti di Apps Script.
const sb = buf => Array.from(buf).map(b => (b > 127 ? b - 256 : b));
const blobOf = buf => ({ _buf: buf, getBytes: () => sb(buf), getDataAsString: () => buf.toString('utf8'), setContentType() { return this; } });

function makeSheet(name) {
  const d = []; // baris 2D, indeks 0 = baris 1
  const chain = new Proxy({}, { get: () => () => chain });
  let max = 1000; const fmt = {}; // fmt['baris,kolom'] = format angka
  const sh = {
    name, d, getName: () => name,
    getLastRow: () => { let n = d.length; while (n && d[n - 1].every(x => x === '' || x == null)) n--; return n; },
    getRange(r, c, nr = 1, nc = 1) {
      if (typeof r === 'string') return chain;
      if (r < 1) throw new Error('Exception: The coordinates of the range are outside the dimensions of the sheet.');
      if (r + nr - 1 > max) max = r + nr - 1;   // Google menambah baris sendiri, tapi tanpa format kolom
      let prx; const rng = {
        getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => (d[r - 1 + i] || [])[c - 1 + j] ?? '')),
        setValues(v) {
          if (v.length !== nr || v.some(x => x.length !== nc)) throw new Error('setValues ukuran tidak cocok');
          v.forEach((row, i) => { d[r - 1 + i] = d[r - 1 + i] || []; row.forEach((x, j) => d[r - 1 + i][c - 1 + j] = x); });
          return prx;
        },
        setValue(x) { return prx.setValues([[x]]); },
        setFontWeight: () => prx, setBackground: () => prx, setFontColor: () => prx, activate: () => prx,
        setNumberFormat(f) { for (let i = 0; i < nr; i++) for (let j = 0; j < nc; j++) fmt[(r + i) + ',' + (c + j)] = f; return prx; },
        getNumberFormat: () => fmt[r + ',' + c] || 'General'
      };
      prx = new Proxy(rng, { get: (o, k) => (k in o ? o[k] : typeof k === 'string' && /^set/.test(k) ? () => prx : undefined) });
      return prx;
    },
    getDataRange() { const n = sh.getLastRow(), m = Math.max(0, ...d.slice(0, n).map(x => x.length)); return sh.getRange(1, 1, Math.max(n, 1), Math.max(m, 1)); },
    setFrozenRows: () => chain, setColumnWidth: () => chain, getMaxRows: () => max, setMaxRowsUji(n) { max = n; },
    insertRowsAfter(after, n) { d.splice(after, 0, ...Array.from({ length: n }, () => [])); max += n; return sh; },
    fmtUji: (r, c) => fmt[r + ',' + c] || 'General', clear() { d.length = 0; return sh; }, activate: () => sh,
    createTextFinder(text) {
      const f = { matchEntireCell: () => f, findAll: () => { const out = []; d.forEach((row, i) => (row || []).forEach((x, j) => { if (String(x) === String(text)) out.push({ getRow: () => i + 1, getColumn: () => j + 1 }); })); return out; } };
      return f;
    },
    appendRow(row) { const n = sh.getLastRow(); d[n] = row.slice(); if (n + 1 > max) max = n + 1; return sh; },
    deleteRow(r) { d.splice(r - 1, 1); max--; return sh; },
    deleteRows(r, n) { d.splice(r - 1, n); max -= n; return sh; }
  };
  return new Proxy(sh, { get: (o, k) => (k in o ? o[k] : typeof k === 'string' && /^(set|get|insert|hide|show|move|protect|getImages)/.test(k) ? (k === 'getImages' ? () => [] : () => chain) : undefined) });
}

function load(opts = {}) {
  const sheets = opts.sheets || {};
  const ss = {
    getSheetByName: n => sheets[n] || null, getId: () => opts.ssId || 'SSID',
    getSheets: () => Object.values(sheets), setActiveSheet: x => x, moveActiveSheet() {}, deleteSheet(x) { delete sheets[x.getName()]; },
    insertSheet: n => (sheets[n] = makeSheet(n)), setSpreadsheetTimeZone() {}, getSpreadsheetTimeZone: () => 'Asia/Jakarta'
  };
  let locked = false;
  const props = opts.props || new Map(), cache = opts.cache || new Map();
  opts.fetched = [];
  const ctx = {
    console,
    SpreadsheetApp: { flush() {}, getActiveSpreadsheet: () => ss, getActive: () => ss, getUi: () => ({
      Button: { OK: 'OK' }, ButtonSet: { OK: 1, OK_CANCEL: 2 }, alert(...a) { (opts.alerts = opts.alerts || []).push(a.join(' | ')); }, showModalDialog(h, judul) { (opts.dialogs = opts.dialogs || []).push({ judul, html: h.html || h.getContent && h.getContent() || '' }); },
      createMenu() { return { addItem() { return this; }, addSeparator() { return this; }, addToUi() {} }; },
      prompt: (t) => { if (opts.jawab) { const j = opts.jawab.shift(); (opts.prompts = opts.prompts || []).push(t); return { getSelectedButton: () => j === null ? 'CANCEL' : 'OK', getResponseText: () => j || '' }; }
        return { getSelectedButton: () => 'OK', getResponseText: () => (/Periode/.test(t) ? (opts.periode || '') : (opts.url || 'https://script.google.com/macros/s/AKfyTES_123/exec')) }; }
    }) },
    LockService: { getScriptLock: () => ({ tryLock: () => (locked ? false : (locked = true)), releaseLock: () => { locked = false; } }) },
    Utilities: {
      getUuid: () => crypto.randomUUID(),
      base64EncodeWebSafe: s => Buffer.from(typeof s === 'string' ? s : s.map(b => b & 255)).toString('base64url') + '==',
      base64DecodeWebSafe: s => Array.from(Buffer.from(s, 'base64url')).map(b => (b > 127 ? b - 256 : b)),
      newBlob: x => blobOf(typeof x === 'string' ? Buffer.from(x, 'utf8') : Buffer.from((x || []).map(b => b & 255))),
      gzip: b => blobOf(zlib.gzipSync(b._buf)), ungzip: b => blobOf(zlib.gunzipSync(b._buf)),
      base64Encode: b => Buffer.from(typeof b === 'string' ? Buffer.from(b, 'utf8') : b.map(x => x & 255)).toString('base64'),
      base64Decode: s => sb(Buffer.from(s, 'base64')),
      computeHmacSha256Signature: (v, k) => Array.from(crypto.createHmac('sha256', k).update(v).digest()).map(b => (b > 127 ? b - 256 : b)),
      DigestAlgorithm: { SHA_256: 'sha256' }, Charset: { UTF_8: 'utf8' },
      formatDate: (d, tz, f) => { const p = n => String(n).padStart(2, '0'); return f.replace('yyyy', d.getFullYear()).replace('yy', String(d.getFullYear()).slice(2)).replace('MM', p(d.getMonth() + 1)).replace('dd', p(d.getDate())).replace('HH', p(d.getHours())).replace(/H/, d.getHours()).replace('mm', p(d.getMinutes())).replace('ss', p(d.getSeconds())); },
      computeDigest: (alg, s) => Array.from(crypto.createHash('sha256').update(s, 'utf8').digest()).map(b => (b > 127 ? b - 256 : b))
    },
    ContentService: { MimeType: { JSON: 'json' }, createTextOutput: s => ({ text: s, setMimeType() { return this; } }) },
    HtmlService: { createHtmlOutput: s => ({ html: s, setWidth() { return this; }, setHeight() { return this; }, setTitle() { return this; }, addMetaTag() { return this; } }) },
    PropertiesService: { getScriptProperties: () => ({ getProperty: k => (props.has(k) ? props.get(k) : null), setProperty: (k, v) => props.set(k, String(v)), deleteProperty: k => props.delete(k), getKeys: () => [...props.keys()], deleteAllProperties: () => props.clear(),
      getProperties: () => Object.fromEntries(props), setProperties: o => { Object.keys(o).forEach(k => props.set(k, String(o[k]))); } }) },
    CacheService: { getScriptCache: () => ({ get: k => { const e = cache.get(k); return e && e.t > Date.now() ? e.v : null; }, put: (k, v, s = 600) => cache.set(k, { v: String(v), t: Date.now() + s * 1000 }), remove: k => cache.delete(k) }) },
    Session: { getEffectiveUser: () => ({ getEmail: () => (opts.email === undefined ? 'pemilik@gmail.com' : opts.email) }) },
    UrlFetchApp: { fetch: (url, o = {}) => {   // tiruan Apps Script API (versions, deployments) untuk uji pasang otomatis
        if (/\/pembaruan\//.test(url)) {   // daftar rilis & kode pembaruan otomatis
          (opts.unduhan = opts.unduhan || []).push(url);
          const w = opts.web ? opts.web(url) : { code: 404, body: '' };
          return { getResponseCode: () => w.code, getContentText: () => w.body };
        }
        (opts.apiCalls = opts.apiCalls || []).push([(o.method || 'get').toLowerCase(), url.replace(/^.*\/projects\/[^/]+/, '')]);
        const r = (code, body) => ({ getResponseCode: () => code, getContentText: () => JSON.stringify(body) });
        const A = opts.api = opts.api || { on: true, ver: 0, deps: [{ deploymentId: 'HEADID', deploymentConfig: { scriptId: 'SCRIPTID', manifestFileName: 'appsscript' }, entryPoints: [{ entryPointType: 'WEB_APP', webApp: { url: 'https://script.google.com/macros/s/HEADID/dev' } }] }] };
        if (!A.on) return r(403, { error: { code: 403, message: 'User has not enabled the Apps Script API. Enable it by visiting https://script.google.com/home/usersettings then retry.' } });
        const path = url.replace(/^.*\/projects\/[^/]+/, ''), m = (o.method || 'get').toLowerCase(), body = o.payload ? JSON.parse(o.payload) : {};
        const web = id => [{ entryPointType: 'WEB_APP', webApp: { url: 'https://script.google.com/macros/s/' + id + '/exec' } }];
        if (path === '/deployments' && m === 'get') return r(200, { deployments: A.deps });
        if (path === '/versions' && m === 'post') return r(200, { versionNumber: ++A.ver });
        if (path === '/deployments' && m === 'post') { const id = 'AKfycbBARU' + A.deps.length, d = { deploymentId: id, deploymentConfig: body, entryPoints: web(id) }; A.deps.push(d); return r(200, d); }
        const pm = path.match(/^\/deployments\/(.+)$/);
        if (pm && m === 'put') { const d = A.deps.find(x => x.deploymentId === pm[1]); if (!d) return r(404, { error: { message: 'not found' } }); d.deploymentConfig = body.deploymentConfig; d.entryPoints = web(d.deploymentId); return r(200, d); }
        return r(400, { error: { message: 'bad request' } });
      },
      fetchAll: reqs => { if (opts.fetchThrow) throw new Error(opts.fetchThrow); return reqs.map(r => { opts.fetched.push(r); const c = opts.pushCode ? opts.pushCode(r) : 201; return { getResponseCode: () => c }; }); } },
    BigInt,
    ScriptApp: { AuthMode: { FULL: 'FULL' }, getScriptId: () => 'SCRIPTID', getOAuthToken: () => 'TOKEN', requireAllScopes: () => { opts.izinDiminta = (opts.izinDiminta || 0) + 1; }, getService: () => ({ getUrl: () => opts.url || 'https://script.google.com/macros/s/TES/exec' }),
      getProjectTriggers: () => { if (opts.triggerThrow) throw new Error('Exception: You do not have permission to call ScriptApp.getProjectTriggers. Required permissions: https://www.googleapis.com/auth/script.scriptapp'); return (opts.triggers = opts.triggers || []).map(h => ({ getHandlerFunction: () => h })); },
      newTrigger: h => { const c = { timeBased: () => c, everyHours: () => c, create: () => { (opts.triggers = opts.triggers || []).push(h); return c; } }; return c; } },
    Date
  };
  vm.createContext(ctx);
  vm.runInContext(opts.kode || fs.readFileSync(__dirname + '/../app/apps-script/Code.gs', 'utf8'), ctx);
  if (!opts.tanpaStruktur) ctx.buatStruktur();
  return { ctx, sheets, opts, props, cache };
}
module.exports = { load };
