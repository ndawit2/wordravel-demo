PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dictionary (
    word TEXT PRIMARY KEY CHECK (length(word) = 5 AND word NOT GLOB '*[^a-z]*')
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS rounds (
    id INTEGER PRIMARY KEY,
    clue TEXT NOT NULL REFERENCES dictionary(word),
    pattern TEXT NOT NULL CHECK (length(pattern) = 5 AND pattern NOT GLOB '*[^byg]*'),
    started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    hints INTEGER NOT NULL DEFAULT 0 CHECK (hints BETWEEN 0 AND 4),
    outcome TEXT NOT NULL DEFAULT 'playing' CHECK (outcome IN ('playing','won','revealed'))
);

-- Snapshot the solution set so resuming a puzzle never changes its target.
CREATE TABLE IF NOT EXISTS answers (
    round_id INTEGER REFERENCES rounds(id),
    word TEXT REFERENCES dictionary(word),
    PRIMARY KEY (round_id, word)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS guesses (
    id INTEGER PRIMARY KEY,
    round_id INTEGER NOT NULL REFERENCES rounds(id),
    word TEXT NOT NULL REFERENCES dictionary(word),
    guessed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (round_id, word)
);

CREATE VIEW IF NOT EXISTS progress AS
SELECT r.id, r.clue, r.pattern, r.outcome, r.started_at, r.hints,
       (SELECT count(*) FROM answers a WHERE a.round_id = r.id) AS target,
       (SELECT count(*) FROM guesses g WHERE g.round_id = r.id) AS attempts,
       (SELECT count(*) FROM guesses g JOIN answers a USING (round_id, word)
        WHERE g.round_id = r.id) AS found
FROM rounds r;
