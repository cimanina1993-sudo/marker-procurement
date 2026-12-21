PRAGMA foreign_keys = ON;

CREATE TABLE rooms (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE products (
    sku TEXT PRIMARY KEY,
    unit_price INTEGER NOT NULL CHECK (unit_price > 0),
    box_price  INTEGER NOT NULL CHECK (box_price > 0)
);

CREATE TABLE requests (
    request_number TEXT PRIMARY KEY,
    room_code TEXT NOT NULL REFERENCES rooms(code),
    sku       TEXT NOT NULL REFERENCES products(sku),
    qty       INTEGER NOT NULL CHECK (qty > 0),
    priority  INTEGER NOT NULL DEFAULT 1,
    status    TEXT NOT NULL DEFAULT 'open'
              CHECK (status IN ('open','included','partial','fulfilled','cancelled')),
    version   INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE orders (
    order_code   TEXT PRIMARY KEY,
    created_at   TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'draft'
                 CHECK (status IN ('draft','confirmed','cancelled')),
    total_amount INTEGER NOT NULL DEFAULT 0,
    version      INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE order_lines (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    order_code TEXT NOT NULL REFERENCES orders(order_code),
    sku        TEXT NOT NULL REFERENCES products(sku),
    boxes      INTEGER NOT NULL DEFAULT 0 CHECK (boxes >= 0),
    units      INTEGER NOT NULL DEFAULT 0 CHECK (units >= 0),
    UNIQUE(order_code, sku)
);

CREATE TABLE deliveries (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    order_line_id   INTEGER NOT NULL REFERENCES order_lines(id),
    delivery_number TEXT NOT NULL,
    received_qty    INTEGER NOT NULL DEFAULT 0 CHECK (received_qty >= 0)
);

CREATE TABLE issues (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    delivery_id    INTEGER NOT NULL REFERENCES deliveries(id),
    request_number TEXT NOT NULL REFERENCES requests(request_number),
    qty            INTEGER NOT NULL CHECK (qty > 0)
);

CREATE TABLE events (
    event_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    occurred_at TEXT NOT NULL,
    profile     TEXT NOT NULL,
    object_type TEXT NOT NULL,
    object_key  TEXT NOT NULL,
    from_state  TEXT,
    to_state    TEXT NOT NULL,
    reason      TEXT
);

CREATE TABLE commands (
    command_id    TEXT PRIMARY KEY,
    created_at    TEXT NOT NULL,
    response_json TEXT NOT NULL
);