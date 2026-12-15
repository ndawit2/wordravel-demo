# Word Ravel · Playable SQL demo

Find **every** five-letter answer that would produce the given clue colors. Play in a local browser or the terminal. Both versions use the same Python engine and SQLite database.

> **Demo repository for [word-ravel.com](https://word-ravel.com).** This is a standalone recreation of the puzzle generation and gameplay logic behind the site. The production repositories, including the Supabase/PostgreSQL code, are private. This demo runs offline with its own schema and dictionary. It never connects to production or reads player data.

![A live local round. GROAN and ARSON match the BRAIN clue, while TRAIN produces a different pattern.](preview.png)

## Play locally

Use Python 3.10+ with SQLite 3.30+ and the standard library. No packages, accounts or API keys are needed.

```sh
git clone https://github.com/ndawit2/wordravel-demo.git
cd wordravel-demo
python3 web.py
```

The browser opens automatically. If it doesn't, open the local URL printed in the terminal. Stop the server with Ctrl+C. On Windows, use `py` in place of `python3`.

Prefer the original command-line format? Run **`python3 demo.py`** in the same folder. Enter a word, type `hint` for a prefix, `quit` to reveal the remaining answers, or `exit` to save and leave. Both interfaces resume the latest round in `game.sqlite3`.

## Try the puzzle above

Treat **BRAIN** as the guess and your word as the hidden answer.

- **Green** locks R into position two and N into position five.
- **Gold** requires A somewhere other than position three.
- **Gray** rules out B and I in this example.

**GROAN** works. **TRAIN** fails because its A and I are exact matches. Two other valid words remain after the two matches shown above. Each new round draws a fresh clue and pattern with 3–15 answers and at least two colored tiles.

## What the SQL does

| Stage | Implementation |
| --- | --- |
| Score | [engine.py](engine.py) reserves exact matches before consuming misplaced letters. In EERIE against CRANE, only the final E gets credit. |
| Generate | [generate.sql](generate.sql) groups words by their feedback pattern using a Python function registered in SQLite. It samples an eligible group instead of picking from a fixed puzzle catalog. |
| Persist | [schema.sql](schema.sql) stores rounds, answer snapshots and guesses. A unique constraint prevents a repeated guess from counting twice. |
| Validate | [game.py](game.py) checks the round ID and records a guess and any win in one transaction. The browser receives missing answers only after a reveal. |
| Report | The SQL view below calculates progress from stored guesses and answers. The two interfaces share one local player profile. |

Inspect your own rounds in any SQLite client after playing:

```sql
SELECT id, clue, outcome, found, target, attempts,
       round(100.0 * found / nullif(attempts, 0), 1) AS accuracy_pct
FROM progress
ORDER BY id DESC
LIMIT 10;
```

## Verification

Run **`python3 -m unittest -v`**. Seven [engine tests](test_engine.py) and eight [game tests](test_game.py) exercise duplicate letters, generated answer sets, input validation, hints, stale guesses, replay and recovery from disk. The generator test compares SQL results with an independent full scan using the same scoring function.

## Scope and data

The original Python scoring functions are paired with a demo-specific SQL implementation. The live site's accounts, multiplayer rooms, rankings and billing are outside this single-player edition.

The demo has 254 clue candidates and 4,159 dictionary entries. [words.txt](words.txt) uses a filtered subset of the SCOWL-based US English Hunspell dictionary with a few additions. See [dictionary license and credits](WORDS-LICENSE.txt). Its vocabulary differs from the site's curated list, so some answers may be uncommon.
