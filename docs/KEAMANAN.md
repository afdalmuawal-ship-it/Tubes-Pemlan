1. **Belum ada login.** Siapa pun bisa mengubah atau menghapus booking dan melihat /audit. Mitigasi: autentikasi, peran admin, dan password hashing. Saat ini server hanya dijalankan lokal.
2. **Spam request atau chat.** Mitigasi: rate limit. Pesan WebSocket sudah dibatasi 4 KB.
3. **XSS dan SQL Injection.** Mitigasi yang sudah ada: textContent dan escape pada SSR, serta query lewat ORM.
