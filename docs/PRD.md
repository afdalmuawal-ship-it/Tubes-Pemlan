# PRD: Sistem Booking Lapangan Olahraga
**Latar belakang.** Pemesanan lapangan secara manual lewat chat atau buku mudah menimbulkan jadwal ganda.
**Permasalahan.** Jadwal bentrok, status pembayaran tidak jelas, dan tidak ada riwayat aktivitas.
**Tujuan.** Menyediakan pemesanan online yang mencegah bentrok dan mencatat transaksi.
**Target pengguna.** Penyewa lapangan dan pengelola.
**Kebutuhan fungsional.** CRUD booking; pembayaran simulasi; pembatalan; evaluasi ulasan; dashboard dan laporan; audit log; monitoring real-time.
**Kebutuhan non-fungsional.** Validasi input di backend; fallback saat layanan AI gagal; konfigurasi rahasia di environment.
**Ruang lingkup.** Satu tempat olahraga dengan tiga lapangan.
**Batasan.** Pembayaran dan AI berupa simulasi. Belum ada login dan penyewaan perlengkapan.
**Alasan PostgreSQL.** Data booking saling berelasi dan membutuhkan foreign key serta transaksi.
