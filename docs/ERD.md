```mermaid
erDiagram
    pelanggan ||--o{ booking : membuat
    lapangan ||--o{ booking : dipesan
    booking ||--o{ feedback : memiliki
    pelanggan { int id PK
        string nama }
    lapangan { string id PK
        string nama
        string jenis_olahraga
        float harga_per_jam }
    booking { string id PK
        int pelanggan_id FK
        string lapangan_id FK
        string tanggal
        string jam_mulai
        string jam_selesai
        float durasi_jam
        float total_harga
        string status }
    feedback { string id PK
        string booking_id FK
        text teks_feedback
        json hasil_ai
        string status }
    audit_log { int id PK
        datetime waktu
        string ip_address
        string endpoint
        int status_code }
```
