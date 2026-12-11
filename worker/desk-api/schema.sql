-- Desk live API (worker/desk-api). Public activity only: no tokens, salts or
-- reference-lot flags are ever stored here. Phase 1 of docs/swarm-plan.md adds
-- its own tables (lots, leases, budget) next to these.

CREATE TABLE IF NOT EXISTS events (
  id   TEXT PRIMARY KEY,   -- source key, so a re-read never doubles an event
  at   TEXT NOT NULL,      -- ISO time, UTC
  kind TEXT NOT NULL,      -- took returned lapsed handed_in format_ok format_return question accepted rejected
  who  TEXT,               -- GitHub account
  unit TEXT,
  ref  INTEGER,            -- issue or pull request number
  text TEXT NOT NULL       -- the public line, written by the Worker or the maintainer
);
CREATE INDEX IF NOT EXISTS events_at ON events (at);

-- version-0 leases, one row per unit while it is held
CREATE TABLE IF NOT EXISTS unit_leases (
  unit  TEXT PRIMARY KEY,
  who   TEXT NOT NULL,
  since TEXT NOT NULL,
  until TEXT NOT NULL
);

-- hand-in pull requests and where each stands
CREATE TABLE IF NOT EXISTS handins (
  pr      INTEGER PRIMARY KEY,
  unit    TEXT,
  who     TEXT NOT NULL,
  opened  TEXT NOT NULL,
  state   TEXT NOT NULL,   -- checking returned waiting question accepted rejected closed
  updated TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
