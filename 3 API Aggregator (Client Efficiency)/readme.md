# Sample 3: API Gateway / Data Aggregator

Sambil presentasi, ini buat jawab: *"Gimana cara dapet data lengkap kalau microservices bikin data terpisah-pisah?"*

### Setup:
1. Buka 3 terminal baru:
   - Terminal 1: `python user_service.py` (Port 5001)
   - Terminal 2: `python order_service.py` (Port 5002)
   - Terminal 3: `python gateway_service.py` (Port 5000)

### Testing:
Buka Browser atau `curl`:
`http://localhost:5000/dashboard/10`

### Apa yang terjadi?
1. Gateway panggil User Service buat ambil profile.
2. Gateway panggil Order Service buat ambil sejarah belanja.
3. Gateway "menjahit" semuanya jadi satu JSON biar UI gampang nampilinnya.
