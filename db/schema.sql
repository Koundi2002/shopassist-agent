CREATE EXTENSION IF NOT EXISTS vector;

DROP TABLE IF EXISTS refunds, returns, order_items, orders, products, customers, kb_chunks CASCADE;

CREATE TABLE customers (
  id     SERIAL PRIMARY KEY,
  name   TEXT NOT NULL,
  email  TEXT NOT NULL UNIQUE
);

CREATE TABLE products (
  id         TEXT PRIMARY KEY,
  name       TEXT NOT NULL,
  category   TEXT NOT NULL,
  price_eur  NUMERIC(10,2) NOT NULL
);

CREATE TABLE orders (
  id            TEXT PRIMARY KEY,
  customer_id   INT NOT NULL REFERENCES customers(id),
  status        TEXT NOT NULL CHECK (status IN ('processing','shipped','delivered','cancelled')),
  ordered_at    DATE NOT NULL,
  delivered_at  DATE,
  total_eur     NUMERIC(10,2) NOT NULL
);

CREATE TABLE order_items (
  order_id        TEXT REFERENCES orders(id),
  product_id      TEXT REFERENCES products(id),
  qty             INT NOT NULL,
  unit_price_eur  NUMERIC(10,2) NOT NULL,
  PRIMARY KEY (order_id, product_id)
);

CREATE TABLE returns (
  id          SERIAL PRIMARY KEY,
  order_id    TEXT NOT NULL REFERENCES orders(id),
  reason      TEXT NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE refunds (
  id          SERIAL PRIMARY KEY,
  order_id    TEXT NOT NULL UNIQUE REFERENCES orders(id),
  amount_eur  NUMERIC(10,2) NOT NULL,
  status      TEXT NOT NULL CHECK (status IN ('pending_approval','issued','rejected')),
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE kb_chunks (
  id          TEXT PRIMARY KEY,
  article_id  TEXT NOT NULL,
  title       TEXT NOT NULL,
  content     TEXT NOT NULL,
  embedding   vector(1536)
);
CREATE INDEX ON kb_chunks USING hnsw (embedding vector_cosine_ops);
