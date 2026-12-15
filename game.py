"""Shared game service. A single local player can resume the latest puzzle."""
import random
import sqlite3
from pathlib import Path

from engine import get_pattern

ROOT = Path(__file__).resolve().parent
GENERATOR = (ROOT / "generate.sql").read_text()


def score(clue, word):
    return "".join(get_pattern(clue, word))


def connect(path=ROOT / "game.sqlite3"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.create_function("score", 2, score, deterministic=True)
    db.executescript((ROOT / "schema.sql").read_text())
    with db:
        words = (ROOT / "words.txt").read_text().split()
        db.executemany("INSERT OR IGNORE INTO dictionary VALUES (?)", [(w,) for w in words])
    return db


def generate(db):
    previous = db.execute("SELECT clue FROM rounds ORDER BY id DESC LIMIT 1").fetchone()
    clues = (ROOT / "clues.txt").read_text().split()
    available = {r[0] for r in db.execute("SELECT word FROM dictionary")}
    clues = [w for w in clues if w in available]
    random.shuffle(clues)
    for clue in clues:
        if previous and clue == previous[0]:
            continue
        bucket = db.execute(GENERATOR, {"clue": clue}).fetchone()
        if bucket:
            pattern = bucket[0]
            rid = db.execute("INSERT INTO rounds(clue, pattern) VALUES (?, ?)",
                             (clue, pattern)).lastrowid
            db.execute("INSERT INTO answers SELECT ?, word FROM dictionary WHERE score(?, word) = ?",
                       (rid, clue, pattern))
            return
    raise ValueError("No eligible puzzles in dictionary")


def snapshot(db, message):
    data = dict(db.execute("SELECT * FROM progress ORDER BY id DESC LIMIT 1").fetchone())
    params = (data["id"],)
    data["history"] = [dict(row) for row in db.execute("""
        SELECT g.word, a.word IS NOT NULL AS hit, score(r.clue, g.word) AS pattern
        FROM guesses g JOIN rounds r ON r.id = g.round_id
        LEFT JOIN answers a USING (round_id, word)
        WHERE g.round_id = ? ORDER BY g.id DESC""", params)]
    if data["hints"] and data["outcome"] == "playing":
        data["hint"] = db.execute("""
            SELECT substr(word,1,?) FROM answers WHERE round_id=?
            AND word NOT IN (SELECT word FROM guesses WHERE round_id=?)
            ORDER BY word LIMIT 1""", (data["hints"], *params, *params)).fetchone()[0]
    if data["outcome"] == "revealed":
        data["missing"] = [r[0] for r in db.execute("""
            SELECT word FROM answers WHERE round_id = ?
            EXCEPT SELECT word FROM guesses WHERE round_id = ? ORDER BY word""", params * 2)]
    data["stats"] = dict(db.execute("""
        SELECT count(*) AS played, count(*) FILTER (WHERE outcome='won') AS wins,
               coalesce(sum(found), 0) AS solved FROM progress WHERE outcome != 'playing'
    """).fetchone())
    data["message"] = message
    return data


def submit(db, rid, word):
    if len(word) != 5 or not word.isascii() or not word.isalpha():
        return "Enter five letters."
    if not db.execute("SELECT 1 FROM dictionary WHERE word=?", (word,)).fetchone():
        return "Outside the demo dictionary."
    if not db.execute("INSERT OR IGNORE INTO guesses(round_id,word) VALUES (?,?)",
                      (rid, word)).rowcount:
        return "Already guessed."
    if not db.execute("SELECT 1 FROM answers WHERE round_id=? AND word=?", (rid, word)).fetchone():
        return "Different pattern. Compare the tiles below."
    db.execute("UPDATE rounds SET hints=0 WHERE id=?", (rid,))
    if db.execute("UPDATE rounds SET outcome='won' WHERE id IN "
                  "(SELECT id FROM progress WHERE id=? AND found=target)", (rid,)).rowcount:
        return "Puzzle solved!"
    return "Match found!"


def act(db, action="load", word="", rid=None):
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT id, outcome FROM rounds ORDER BY id DESC LIMIT 1").fetchone()
        message = ""
        if not row:
            generate(db)
        elif action == "load":
            pass
        elif rid != row["id"]:
            message = "Round changed. Try again."
        elif row["outcome"] != "playing":
            if action == "next":
                generate(db)
        elif action == "hint":
            db.execute("UPDATE rounds SET hints=min(4,hints+1) WHERE id=?", (rid,))
        elif action == "reveal":
            db.execute("UPDATE rounds SET outcome='revealed' WHERE id=?", (rid,))
        elif action == "guess":
            message = submit(db, rid, word.strip().lower())
        return snapshot(db, message)
