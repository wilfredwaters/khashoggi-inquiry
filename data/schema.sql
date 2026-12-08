-- Evidence database: every movement and event must cite a source.
-- Times are Istanbul time (UTC+3, the same as Riyadh).
PRAGMA foreign_keys = ON;
CREATE TABLE source (id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT CHECK (url LIKE 'https://%'));
CREATE TABLE place (id TEXT PRIMARY KEY, name TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL,
  basis TEXT NOT NULL CHECK (basis IN ('exact', 'approx')),
  footprint TEXT CHECK (footprint IN ('yes', 'block')));   -- draw its building; block = its neighbors too
CREATE TABLE person (id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL);
-- basis: report = the UN report gives it; press, tracking = another source; estimate = ours, from typical travel times
CREATE TABLE movement (
  id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK (kind IN ('jet', 'airline', 'car', 'van', 'walk', 'none')),
  label TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL CHECK (end > start),
  origin TEXT NOT NULL REFERENCES place, dest TEXT NOT NULL REFERENCES place,
  start_basis TEXT NOT NULL CHECK (start_basis IN ('report', 'press', 'tracking', 'estimate')),
  end_basis TEXT NOT NULL CHECK (end_basis IN ('report', 'press', 'tracking', 'estimate')), para TEXT);
CREATE TABLE movement_person (movement_id TEXT NOT NULL REFERENCES movement, person_id TEXT NOT NULL REFERENCES person);
CREATE TABLE movement_source (movement_id TEXT NOT NULL REFERENCES movement, source_id TEXT NOT NULL REFERENCES source);
-- kind: case = the killing and its aftermath; firm = a Western company or adviser's dealings with the fund;
-- public = the same firms' contracts with US public bodies; letter = the UN writes to a firm
CREATE TABLE event (id INTEGER PRIMARY KEY, chapter TEXT NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('case', 'firm', 'public', 'letter')), when_text TEXT, time TEXT NOT NULL UNIQUE,
  about TEXT CHECK (about = 'yes'),       -- the time is approximate
  title TEXT NOT NULL, text TEXT NOT NULL,
  lat REAL NOT NULL, lon REAL NOT NULL, km REAL NOT NULL, para TEXT,   -- camera target and distance
  close TEXT REFERENCES place,            -- visited close up first
  arrow_from TEXT REFERENCES place, arrow_to TEXT REFERENCES place,
  cut TEXT CHECK (cut IS NULL OR arrow_from IS NOT NULL));   -- the arrow is struck out, with these words
-- What the camera shows: labeled on the map while the event is told.
CREATE TABLE event_focus (event_id INTEGER NOT NULL REFERENCES event, place_id TEXT NOT NULL REFERENCES place);
CREATE TABLE event_source (event_id INTEGER NOT NULL REFERENCES event, source_id TEXT NOT NULL REFERENCES source);
