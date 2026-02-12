# Sample 2: Saga Pattern (Choreography)

Skenario: **Checkout Order dengan Kompensasi Otomatis**.



Sample 2: Saga Pattern (Choreography)
This sample demonstrates how to handle a distributed transaction across three services: Order, Warehouse, and Payment. It includes "Compensating Transactions" to handle failures (e.g., refunding stock if payment fails).

Saga Flow (Choreography)
### Saga Flow (Choreography) - Text Diagram

```text
[ Order Service ]       [ Warehouse Service ]       [ Payment Service ]
       |                         |                           |
       |--- ORDER_CREATED ------>|                           |
       |                         |-- Reserve Stock --        |
       |                         |                  |        |
       |                         |<------------------        |
       |                         |--- STOCK_RESERVED ------->|
       |                         |                           |-- Process Payment --
       |                         |                           |                    |
       |          OK? (YES) <--------------------------------|<--------------------
       |              |          |                           |
       |<-- PAYMENT_CONFIRMED ---|                           |
       |              |          |                           |
       |--- STATUS: SUCCESS      |                           |
       |                         |                           |
       |          OK? (NO) <---------------------------------|
       |              |          |                           |
       |<--- PAYMENT_FAILED -----|                           |
       |              |          |--- COMPENSATE_STOCK ----->|
       |--- STATUS: FAILED       |                           |-- Release Stock --
       |                         |                           |                  |
       |                         |                           |<------------------
```





### Cara Menjalankan:
1. Pastikan Redis & Postgres jalan (`docker compose up -d`).
2. Buka 3 terminal baru, aktifkan env, panggil service:
   - `python warehouse_service.py`
   - `python payment_service.py`
   - `python order_service.py`
3. Trigger order baru di terminal ke-4:
   - `python order_service.py create`

### Apa yang terjadi?
- **Happy Path**: Order -> Stock Berkurang -> Saldo Terpotong -> Order SUCCESS.
- **Compensation Path**: Dibuat random (30% chance). Jika Payment Gagal -> **Stock Otomatis Dikembalikan** -> Order FAILED.

### Cek Database:
```sql
SELECT * FROM orders_saga;
SELECT * FROM warehouse_stock;
SELECT * FROM user_payments;
```
