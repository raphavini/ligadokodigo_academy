CREATE TABLE IF NOT EXISTS orders (
  order_id text PRIMARY KEY,
  updated_at timestamptz NOT NULL,
  amount numeric(12,2) NOT NULL
);
INSERT INTO orders VALUES
 ('P001','2026-01-01T00:00:00Z',10),
 ('P002','2026-01-01T23:59:59Z',20),
 ('P003','2026-01-02T00:00:00Z',30)
ON CONFLICT (order_id) DO UPDATE SET
 updated_at=EXCLUDED.updated_at, amount=EXCLUDED.amount;
