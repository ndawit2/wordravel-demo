"""Run with python3 demo.py for the terminal edition."""
import sys
from contextlib import closing

from game import act, connect


def tiles(word, pattern):
    colors = {"g": 42, "y": 43, "b": 100}
    marks = {"g": "=", "y": "~", "b": "-"}
    if sys.stdout.isatty():
        return " ".join(f"\033[{colors[p]}m {c.upper()} \033[0m" for c, p in zip(word, pattern))
    return " ".join(c.upper() + marks[p] for c, p in zip(word, pattern))


def play(db):
    print("WORD RAVEL  /  Local SQL demo  /  word-ravel.com")
    print("Green (=) exact  •  Yellow (~) misplaced  •  Gray (-) no copy left")
    print("Find every word producing the clue pattern. 'hint' helps, 'quit' reveals, 'exit' saves.")
    state = act(db)
    while True:
        rid = state["id"]
        print(f"\nRound {rid}   {tiles(state['clue'], state['pattern'])}")
        print("Found:", " ".join(g["word"] for g in state["history"] if g["hit"]) or "—")
        while state["outcome"] == "playing":
            entry = input(f"{state['target'] - state['found']} remaining > ").strip().lower()
            if entry == "exit":
                return
            if entry == "hint":
                state = act(db, "hint", rid=rid)
                print("Starts with:", state.get("hint", "—"))
                continue
            if entry == "quit":
                state = act(db, "reveal", rid=rid)
                break
            state = act(db, "guess", entry, rid)
            if state["id"] != rid:
                break
            print(state["message"].split(" Compare")[0])
            if state["history"] and state["history"][0]["word"] == entry:
                print(tiles(state["clue"], state["history"][0]["pattern"]))
        if state["id"] != rid:
            continue
        if state["outcome"] == "won":
            print("All matches found!")
        else:
            print("Remaining words:", ", ".join(state.get("missing", [])))
        print("Wins: {wins}/{played}  •  Matches in completed rounds: {solved}".format(**state["stats"]))
        if input("Play again? [Y/n] ").lower().strip() not in ("", "yes", "y"):
            return
        state = act(db, "next", rid=rid)


if __name__ == "__main__":
    try:
        with closing(connect()) as connection:
            play(connection)
    except (KeyboardInterrupt, EOFError):
        print("\nSaved.")
