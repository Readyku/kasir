/* Printer struk thermal Bluetooth (ESC/POS) lewat Web Bluetooth - Chrome Android, Chrome/Edge desktop. readyku.id */
(() => {
'use strict';
// Layanan (service) yang umum dipakai printer thermal 58/80 mm murah. Browser hanya boleh membuka layanan yang disebut di sini.
const SERVICES = [
  '000018f0-0000-1000-8000-00805f9b34fb', 'e7810a71-73ae-499d-8c15-faa9aef0c3f2', '49535343-fe7d-4ae5-8fa9-9fafd205e455',
  '0000ff00-0000-1000-8000-00805f9b34fb', '0000fee7-0000-1000-8000-00805f9b34fb', '0000ffe0-0000-1000-8000-00805f9b34fb',
  '0000ae30-0000-1000-8000-00805f9b34fb', '0000af30-0000-1000-8000-00805f9b34fb', '0000ff12-0000-1000-8000-00805f9b34fb'
];
let dev = null, ch = null, onChange = () => {};
const supported = () => !!(navigator.bluetooth && navigator.bluetooth.requestDevice);
const connected = () => !!(dev && dev.gatt && dev.gatt.connected && ch);
const name = () => (dev && dev.name) || '';

async function findChar(server) {
  const svcs = [];
  for (const u of SERVICES) { try { svcs.push(await server.getPrimaryService(u)); } catch (e) {} }
  for (const s of svcs) {
    let cs = [];
    try { cs = await s.getCharacteristics(); } catch (e) {}
    const w = cs.find(c => c.properties.writeWithoutResponse) || cs.find(c => c.properties.write);
    if (w) return w;
  }
  return null;
}
async function open(d) {
  dev = d;
  dev.addEventListener('gattserverdisconnected', () => { ch = null; onChange(); });
  const server = await dev.gatt.connect();
  ch = await findChar(server);
  if (!ch) { try { dev.gatt.disconnect(); } catch (e) {} throw new Error('bukan-printer'); }
  onChange();
  return name();
}
// Pertama kali: pilih printer dari daftar (harus dari ketukan tombol).
async function connect() {
  if (!supported()) throw new Error('tidak-didukung');
  const d = await navigator.bluetooth.requestDevice({ acceptAllDevices: true, optionalServices: SERVICES });
  return open(d);
}
// Setelah aplikasi dibuka ulang: sambung lagi ke printer yang pernah diizinkan, tanpa memilih ulang (bila browser mendukung).
async function reconnect() {
  if (connected()) return name();
  if (dev) return open(dev);
  if (!navigator.bluetooth || !navigator.bluetooth.getDevices) return '';
  const list = await navigator.bluetooth.getDevices();
  if (!list.length) return '';
  return open(list[0]);
}
// Teks struk -> perintah ESC/POS. Baris pertama (nama toko) dicetak tebal di tengah.
const ASCII = { '·': '-', '−': '-', '–': '-', '—': '-', '’': "'", '‘': "'", '“': '"', '”': '"', '…': '...', 'é': 'e', 'è': 'e', '×': 'x' };
function bytes(text) {
  const clean = s => s.split('').map(c => (c.charCodeAt(0) < 128 ? c : ASCII[c] || '?')).join('');
  const out = [0x1b, 0x40], push = s => { for (const c of clean(s)) out.push(c.charCodeAt(0)); };
  const lines = String(text).split('\n');
  out.push(0x1b, 0x61, 1, 0x1b, 0x45, 1); push(lines[0] + '\n'); out.push(0x1b, 0x45, 0);   // tengah + tebal
  out.push(0x1b, 0x61, 0); lines.slice(1).forEach(l => push(l + '\n'));
  out.push(0x1b, 0x64, 4, 0x1d, 0x56, 0x42, 0);   // dorong kertas 4 baris, potong (bila printer punya pisau)
  return new Uint8Array(out);
}
async function print(text) {
  if (!connected()) await reconnect();
  if (!connected()) throw new Error('belum');
  const data = bytes(text), N = 20, noResp = ch.properties.writeWithoutResponse;
  for (let i = 0; i < data.length; i += N) {
    const part = data.slice(i, i + N);
    if (noResp && ch.writeValueWithoutResponse) await ch.writeValueWithoutResponse(part); else await ch.writeValue(part);
    if (noResp && i % 400 === 0) await new Promise(r => setTimeout(r, 15));   // beri jeda supaya buffer printer tidak penuh
  }
  return data.length;
}
function forget() { try { if (dev && dev.gatt) dev.gatt.disconnect(); } catch (e) {} dev = null; ch = null; onChange(); }
const msg = e => ({ 'tidak-didukung': 'Browser ini belum bisa memakai printer Bluetooth. Pakai Chrome di HP/tablet Android, atau tombol Cetak biasa.',
  'bukan-printer': 'Perangkat itu bukan printer struk yang dikenali. Pilih printer thermal (biasanya bernama RPP, MTP, BlueTooth Printer, atau merek printernya).',
  belum: 'Printer belum tersambung. Buka tab Perangkat lalu ketuk Sambungkan printer.' }[e && e.message] ||
  (e && e.name === 'NotFoundError' ? 'Tidak ada printer yang dipilih.' : 'Gagal mencetak. Pastikan printer menyala, kertas terisi, dan dekat dengan perangkat.'));
window.RKPrinter = { supported, connected, name, connect, reconnect, print, forget, bytes, msg, set onChange(f) { onChange = f; } };
})();
