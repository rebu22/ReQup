-- PostgreSQL (Neon / Vercel). Jalankan sekali: psql "$DATABASE_URL" -f database/schema.sql

CREATE TABLE IF NOT EXISTS transactions (
    id               BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    amount           NUMERIC(14, 2) NOT NULL CHECK (amount > 0),
    type             TEXT NOT NULL CHECK (type IN ('in', 'out')),
    merchant         TEXT,
    category         TEXT NOT NULL DEFAULT 'Lainnya',
    source           TEXT NOT NULL DEFAULT 'gopay',
    raw_text         TEXT,
    dedup_key        TEXT NOT NULL UNIQUE,
    transaction_date TIMESTAMPTZ NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS transactions_date_idx
    ON transactions (transaction_date DESC);
