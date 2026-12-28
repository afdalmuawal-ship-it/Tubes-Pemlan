# Panduan di laptop (Windows, PowerShell, di folder proyek)

## A. Pasang sekali saja
Python 3.11+, Node.js 22, PostgreSQL (catat password `postgres`), Git, Google Chrome.

## B. Siapkan
1. `python -m venv .venv` lalu `.venv\Scripts\activate`
2. `pip install -r requirements.txt`
3. Di pgAdmin: klik kanan Databases > Create > Database, beri nama `booking`.
4. `copy .env.example .env`, isi password di DATABASE_URL dan SECRET_TOKEN (teks acak).
5. `alembic upgrade head`, lalu `python cek_token.py`

## C. Jalankan
- Terminal 1: `python main.py`
- Terminal 2: `cd websocket-server`, `npm install`, `npm start`
- Buka http://127.0.0.1:8000 di dua browser.

## D. Uji
`python -m pytest -v` (screenshot hasilnya).

## E. Git (jangan lakukan sebelum B sampai D berhasil)
```
git init -b main
git add .gitignore .env.example README.md requirements.txt
git commit -m "chore: inisialisasi proyek"
git switch -c feat/audit-log
git add audit_log.py
git commit -m "feat: tambah audit log"
git switch main
git merge --no-ff feat/audit-log -m "merge: audit log"
```
Ulangi pola yang sama (switch -c, add, commit, switch main, merge --no-ff):
- feat/database: `models.py database.py data_access migrations alembic.ini`
- feat/ai-evaluator: `ai_evaluator.py adapters.py resilience_engine.py services.py`
- feat/websocket: `websocket-server/server.js websocket-server/package.json ws_client.py`
- feat/api: `.` (semua sisanya)

Lalu `git status` (pastikan `.env` tidak ada), `git tag -a v1.0.0 -m "Release v1.0.0"`.
Commit akan bertanggal hari Anda menjalankannya; jelaskan apa adanya jika ditanya.

## F. GitHub
Buat repository kosong, lalu `git remote add origin <URL>`, `git push -u origin main --tags`, `git push --all`.
Buka tab Actions, tunggu centang hijau, screenshot.

## G. Lighthouse
Buka http://127.0.0.1:3000/csr di jendela Incognito > F12 > Lighthouse > Performance > Analyze. Ulangi untuk /ssr dengan pengaturan sama.
Soal meminta Fast 3G: di pengaturan Lighthouse pilih "DevTools throttling", dan di tab Network pilih Fast 3G (di Chrome baru bernama Slow 4G). Catat versinya.

| Metrik | CSR | SSR |
|---|---|---|
| FCP | | |
| LCP | | |
| Performance Score | | |

## H. Screenshot untuk dokumentasi
Halaman utama (2 browser), dashboard, /docs, /audit, tabel di pgAdmin, isi logs/resilience.jsonl, pytest, `git log --oneline --graph --all`, `git branch`, `git tag`, Actions, Lighthouse, .gitignore, .env.example.

## I. Buat sendiri
- Ajukan judul dan deskripsi ke dosen/asisten (tema harus unik).
- Tulis analisis Lighthouse dengan kalimat sendiri.
- Periksa PRD dan diagram, sesuaikan dengan kelompok Anda.
- Latihan Oral Code Defense: jelaskan 12 pertanyaan di bagian K soal sambil membuka kodenya.
