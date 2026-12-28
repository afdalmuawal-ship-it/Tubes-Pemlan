const http = require('http');
const { WebSocketServer, WebSocket } = require('ws');
try { process.loadEnvFile(__dirname + '/../.env'); } catch {}
const API = process.env.API_URL || 'http://127.0.0.1:8000';
const PORT = process.env.WS_PORT || 3000;
const TOKEN = process.env.SECRET_TOKEN;

const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const baris = x => `${x.nama} - ${x.jenis_olahraga} (Rp${x.harga_per_jam}/jam)`;
const halaman = (judul, isi) => `<!doctype html><html lang="id"><head><meta charset="utf-8"><title>${judul}</title></head><body><h1>${judul}</h1>${isi}</body></html>`;
const ambil = async path => { const r = await fetch(API + path); if (!r.ok) throw new Error(r.status); return r.json(); };
const kirim = (res, kode, isi, tipe = 'text/html') => { res.writeHead(kode, { 'Content-Type': tipe + '; charset=utf-8' }); res.end(isi); };

const CSR = halaman('Katalog Lapangan (CSR)', `<p id="info">Sedang mengambil data dari API...</p><ul id="items"></ul><script>
fetch('/api/lapangan').then(r => { if (!r.ok) throw 0; return r.json(); }).then(data => {
  info.remove();
  data.forEach(x => { const li = document.createElement('li'); li.textContent = x.nama + ' - ' + x.jenis_olahraga + ' (Rp' + x.harga_per_jam + '/jam)'; items.appendChild(li); });
}).catch(() => { info.textContent = 'Gagal mengambil data. Coba muat ulang.'; });
</script>`);

const server = http.createServer(async (req, res) => {
  try {
    if (req.url === '/csr') return kirim(res, 200, CSR);
    if (req.url === '/api/lapangan') return kirim(res, 200, JSON.stringify(await ambil('/api/lapangan')), 'application/json');
    if (req.url === '/ssr') {
      const data = await ambil('/api/lapangan');
      return kirim(res, 200, halaman('Katalog Lapangan (SSR)', `<ul>${data.map(x => `<li>${esc(baris(x))}</li>`).join('')}</ul>`));
    }
    if (req.url === '/notify' && req.method === 'POST') {
      if (!TOKEN || req.headers['x-token'] !== TOKEN) return kirim(res, 403, 'Ditolak');
      let body = '';
      for await (const bagian of req) body += bagian;
      siarkan({ event: 'BOOKING_UPDATE', pesan: JSON.parse(body).pesan });
      return kirim(res, 200, 'OK');
    }
    kirim(res, 404, 'Tidak ditemukan');
  } catch { kirim(res, 502, halaman('Layanan tidak tersedia', '<p>Backend tidak dapat dihubungi.</p>')); }
});

const wss = new WebSocketServer({ server, maxPayload: 4096 });
function siarkan(pesan) {
  const data = JSON.stringify({ ...pesan, timestamp: new Date().toISOString() });
  wss.clients.forEach(c => { if (c.readyState === WebSocket.OPEN) c.send(data); });
}
wss.on('connection', (ws, req) => {
  const id = req.url.split('/').pop();
  siarkan({ event: 'USER_JOINED', client_id: id, total: wss.clients.size });
  ws.on('message', mentah => {
    let d;
    try { d = JSON.parse(mentah); } catch { return; }
    if (d?.action === 'PING') ws.send(JSON.stringify({ action: 'PONG', time: d.time }));
    else if (d?.action === 'BROADCAST_CHAT') siarkan({ event: 'CHAT_MESSAGE', sender: id, text: String(d.text) });
  });
  ws.on('error', () => {});
  ws.on('close', () => siarkan({ event: 'USER_LEFT', client_id: id, total: wss.clients.size }));
});

// Server push setiap 5 detik.
setInterval(async () => {
  try { siarkan({ event: 'MONITORING', booking_aktif: (await ambil('/internal/booking-aktif')).jumlah }); } catch {}
}, 5000);
server.listen(PORT, () => console.log(`Node.js berjalan di http://127.0.0.1:${PORT}`));
