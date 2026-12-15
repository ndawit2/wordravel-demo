# WordRavel | Python engine demo

In WordRavel, you see a clue and its feedback. Your task is to find **every answer** that could have produced that feedback.

| Clue | C | R | A | N | E |
| --- | --- | --- | --- | --- | --- |
| Feedback | Absent | Exact | Absent | Exact | Exact |

Try **BRINE**. R, N and E are in the right positions, and neither C nor A appears. **PLANE** fails because A matches and R is missing. Three more words in the demo satisfy the clue.

## Play and test

From the extracted folder, run these commands with Python 3.8 or later. No packages, accounts or network access are required.

```sh
python3 demo.py
python3 -m unittest -v
```

Enter one of the twelve displayed words or type `q` to reveal the remaining answers.

## How the engine handles repeated letters

[engine.py](engine.py) contains the original Python functions from WordRavel. The first pass reserves exact matches. The second pass assigns misplaced matches from the remaining letters, consuming each copy once.

For example, EERIE against CRANE produces `bbybg`. The final E gets the only available E. The first two Es receive no credit, and R is present in another position. A simple membership check would give credit for too many Es.

The solver scores each candidate and keeps it only if the entire pattern matches. For five-letter words, the work scales linearly with the number of candidates.

[Tests](test_engine.py) cover repeated letters, exact and misplaced matches, absent letters, the complete solution set and a search with no matches.

## Scope

This standalone demo pairs the original scoring and filtering logic with a small illustrative vocabulary and a fixed puzzle. The full web application and curated dictionary are separate.
