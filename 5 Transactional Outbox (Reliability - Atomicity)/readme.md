# Sample 5: Transactional Outbox Pattern

Skenario: **Reliability di atas segalanya**. Mencegah data di DB update tapi event gagal terkirim (Dual Write Problem).

### Cara Menjalankan:
1. Pastikan Redis & Postgres jalan.
2. Buka 2 terminal:
   - Terminal 1: `python consumer.py` (Nunggu pesan dari Redis)
   - Terminal 2: `python message_relay.py` (Relay yang mindahin data dari DB ke Redis)
3. Jalankan logic bisnis di terminal ke-3:
   - `python service_with_outbox.py "Budi"`

### Apa yang terjadi?
1. **Service** simpan data user dan data event ke satu database dalam **satu transaksi**. Jika salah satu gagal, semua batal.
2. **Message Relay** secara berkala nge-cek tabel `outbox`. Kalau ada data baru, dia kirim ke Redis.
3. Setelah terkirim ke Redis, Relay nandain data di tabel `outbox` sebagai `processed = TRUE`.

### Mengapa ini penting?
Ini menjamin **At-Least-Once Delivery**. Bahkan kalau Redis mati total saat kita simpan data ke DB, pesan kita tetap aman di tabel Outbox dan akan dikirim otomatis saat Redis hidup lagi.

### Cek Database:
```sql
SELECT * FROM users_v2;
SELECT * FROM outbox;
```
