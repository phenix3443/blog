CREATE TABLE IF NOT EXISTS site_totals (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  pv INTEGER NOT NULL DEFAULT 0,
  uv INTEGER NOT NULL DEFAULT 0
);

INSERT OR IGNORE INTO site_totals (id, pv, uv) VALUES (1, 0, 0);

CREATE TABLE IF NOT EXISTS daily_totals (
  day TEXT PRIMARY KEY,
  pv INTEGER NOT NULL DEFAULT 0,
  uv INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS page_totals (
  path TEXT PRIMARY KEY,
  pv INTEGER NOT NULL DEFAULT 0,
  uv INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS seen_visitors (
  scope TEXT NOT NULL,
  visitor_hash TEXT NOT NULL,
  created_day TEXT NOT NULL,
  PRIMARY KEY (scope, visitor_hash)
);

CREATE INDEX IF NOT EXISTS idx_seen_visitors_day ON seen_visitors (created_day);
