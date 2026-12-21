ALTER TABLE deliveries ADD COLUMN damaged_qty INTEGER NOT NULL DEFAULT 0;
ALTER TABLE requests ADD COLUMN received_qty INTEGER NOT NULL DEFAULT 0;

CREATE TABLE IF NOT EXISTS free_stock (
    sku TEXT PRIMARY KEY REFERENCES products(sku),
    qty INTEGER NOT NULL DEFAULT 0 CHECK (qty >= 0)
);

CREATE TABLE IF NOT EXISTS reservations (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    request_number TEXT NOT NULL REFERENCES requests(request_number),
    sku            TEXT NOT NULL REFERENCES products(sku),
    qty            INTEGER NOT NULL CHECK (qty > 0),
    status         TEXT NOT NULL DEFAULT 'active'
);