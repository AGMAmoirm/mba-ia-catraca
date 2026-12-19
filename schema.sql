CREATE TABLE IF NOT EXISTS config(id INTEGER PRIMARY KEY, secret TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS users(email TEXT PRIMARY KEY, name TEXT, password TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS events(
 id TEXT PRIMARY KEY, owner TEXT REFERENCES users(email), name TEXT, startsAt TEXT,
 venue TEXT, capacity INTEGER CHECK(capacity>0), priceCents INTEGER CHECK(priceCents>0),
 state TEXT DEFAULT 'draft'
);
CREATE TABLE IF NOT EXISTS tickets(
 id TEXT PRIMARY KEY, eventId TEXT REFERENCES events(id), buyer TEXT, account TEXT REFERENCES users(email),
 code TEXT UNIQUE, status TEXT DEFAULT 'pending', paid INTEGER,
 checkedIn INTEGER DEFAULT 0, due REAL, decision TEXT
);
CREATE INDEX IF NOT EXISTS sales ON tickets(eventId,status);
CREATE VIEW IF NOT EXISTS agenda AS
 SELECT e.*, CASE WHEN state='cancelled' THEN 0 ELSE capacity-occupied END availableSeats
 FROM (SELECT events.*, (SELECT count(*) FROM tickets WHERE eventId=events.id
 AND status IN ('pending','confirmed')) occupied FROM events) e;
