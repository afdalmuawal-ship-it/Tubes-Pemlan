| Method | Endpoint | Fungsi |
|---|---|---|
| GET | /lapangan, /api/lapangan | Daftar lapangan |
| POST | /booking | Buat booking (201, 409, 422) |
| GET | /booking, /booking/{id} | Daftar dan detail booking |
| PUT | /booking/{id} | Ubah jadwal |
| DELETE | /booking/{id} | Hapus booking |
| POST | /booking/{id}/bayar, /booking/{id}/batalkan | Bayar, batalkan |
| POST | /feedback/analisis | Analisis ulasan dengan retry dan fallback |
| POST | /evaluasi | Penilaian AI (GradingSummary) |
| GET | /api/laporan, /dashboard | Laporan dan dashboard |
| GET | /audit | Ringkasan audit log |
