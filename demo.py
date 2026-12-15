"""A single, reproducible WordRavel puzzle. No network or dependencies."""

from engine import find_solutions

WORDS = "brine plane crane grape drone shine prune stone train prone crown green".split()
CLUE = "crane"
PATTERN = "bgbgg"


def play():
    remaining = set(find_solutions(CLUE, list(PATTERN), WORDS))
    found = set()
    print("WordRavel  |  Find every matching word")
    print("Clue: C R A N E\n      - = - = =")
    print("= exact position   ~ wrong position   - no unused match")
    print("Choices:", " ".join(sorted(WORDS)))
    while remaining:
        try:
            guess = input(f"{len(remaining)} left (q to reveal)> ").strip().lower()
        except EOFError:
            guess = "q"
        if guess == "q":
            print("Remaining:", ", ".join(sorted(remaining)))
            return
        if guess in found:
            print("Already found.")
        elif guess not in WORDS:
            print("Choose a word from the list.")
        elif guess in remaining:
            remaining.remove(guess)
            found.add(guess)
            print("Correct!")
        else:
            print("That word produces a different pattern.")
    print("Puzzle solved!")


if __name__ == "__main__":
    play()
