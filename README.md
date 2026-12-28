# Sistem Booking Lapangan Olahraga
Project ini menerapkan langkah dan teori Modul Praktikum 1-10.

## Menjalankan (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python main.py
```
Buka `http://127.0.0.1:8000/` dan Swagger UI `http://127.0.0.1:8000/docs`.

## Modul yang diterapkan
1. ABC contract, namedtuple, list, set, dict, defaultdict, Counter.
2. SRP, OCP, LSP melalui strategi diskon.
3. ISP, DIP, manual constructor injection pada payment gateway.
4. venv, dotenv, gitignore, feature branch, no-ff merge, SemVer.
5. Database/storage, Data Access, Business Logic, Presentation.
6. FastAPI REST CRUD, Pydantic v2, Swagger UI.
7. AI Adapter, Mock/Cloud simulation, structured Pydantic output.
8. Exponential Backoff terbatas, fallback, structured JSON logging.
9. WebSocket ConnectionManager, broadcast, Ping/Pong.
10. CSR/SSR demo endpoints untuk audit DevTools/Lighthouse.

## Endpoint
`GET /lapangan`, `POST /booking`, `GET /booking`, `GET /booking/{id}`,
`PUT /booking/{id}`, `DELETE /booking/{id}`, `POST /booking/{id}/bayar`,
`POST /booking/{id}/batalkan`, `POST /feedback/analisis`.
WebSocket: `ws://127.0.0.1:8000/ws/{client_id}`.

Contoh payload POST /booking:
```json
{"nama_pemesan":"Andi","lapangan_id":"LPG-001","tanggal":"2027-01-10","jam_mulai":"08:00:00","jam_selesai":"09:00:00"}
```

## Catatan batasan
Penyimpanan mengikuti contoh in-memory Modul 5 dan hilang saat server berhenti.
Pembayaran dan Cloud AI merupakan simulasi. Tidak ada integrasi transaksi uang
atau layanan AI eksternal. LCP/FCP/CLS wajib diukur aktual melalui DevTools/
Lighthouse dan tidak boleh diisi dengan angka asumsi.

## Kontrak pesan WebSocket (Modul 9)
Semua pesan berformat JSON.

| Arah | Pesan |
|---|---|
| client ke server | `{"action":"PING","time":number}` |
| client ke server | `{"action":"BROADCAST_CHAT","text":string}` |
| client ke server | `{"action":"BOOKING_UPDATE","booking":object}` |
| server ke pengirim | `{"action":"PONG","time":number}` |
| server ke semua | `{"event":"USER_JOINED"/"USER_LEFT","client_id":string,"total":number}` |
| server ke semua | `{"event":"CHAT_MESSAGE","sender":string,"text":string}` |
| server ke semua | `{"event":"BOOKING_UPDATE","pesan":string}` (dari REST) atau `{"event":"BOOKING_UPDATE","client_id":string,"booking":object}` |
| server ke semua, tiap 5 detik | `{"event":"MONITORING","booking_aktif":number}` |

Uji client terminal: jalankan `python main.py`, lalu `python ws_client.py` di terminal kedua.
