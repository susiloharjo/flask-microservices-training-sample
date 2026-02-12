# Sample 4: Dead Letter Queue (DLQ) & Error Handling

Skenario: **Resilience microservices saat menghadapi error**.

### Cara Menjalankan:
1. Pastikan Redis jalan.
2. Buka 2 terminal:
   - Terminal 1: `python consumer_service.py` (Prosesor utama)
   - Terminal 2: `python dlq_monitor.py` (Pemantau pesan gagal)
3. Jalankan pengirim task di terminal ke-3:
   - `python producer_service.py`

### Apa yang terjadi?
1. **Pesan Normal**: Langsung diproses sukses oleh Consumer.
2. **Pesan Rusak**: 
   - Consumer akan gagal proses.
   - Consumer akan **otomatis retry 3x** (cek terminal consumer).
   - Setelah 3x gagal terus, pesan tidak dibuang, tapi dikirim ke `dead_letter_queue`.
   - **DLQ Monitor** akan menangkap pesan itu dan memberikan Alert (cek terminal monitor).

### Mengapa ini penting?
Di microservices, jangan sampai data hilang cuma gara-gara network kedip atau bug sesaat. Retry & DLQ menjamin data kita selamat.
