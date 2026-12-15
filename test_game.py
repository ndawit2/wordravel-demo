import io
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from demo import play
from engine import find_solutions
from game import act, connect


class GameTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.state = act(self.db)
        self.rid = self.state["id"]
        self.answers = [r[0] for r in self.db.execute("SELECT word FROM answers")]

    def guess(self, word):
        return act(self.db, "guess", word, self.rid)

    def test_generation_matches_reference(self):
        words = [r[0] for r in self.db.execute("SELECT word FROM dictionary")]
        for _ in range(10):
            s = act(self.db)
            self.assertTrue(3 <= s["target"] <= 15)
            self.assertLessEqual(s["pattern"].count("b"), 3)
            self.assertNotIn("missing", s)
            revealed = act(self.db, "reveal", rid=s["id"])
            self.assertEqual(revealed["missing"],
                             find_solutions(s["clue"], list(s["pattern"]), words))
            self.assertNotEqual(s["clue"], act(self.db, "next", rid=s["id"])["clue"])

    def test_normalization_and_duplicates(self):
        self.assertEqual(self.guess(" " + self.answers[0].upper())["found"], 1)
        self.assertEqual(self.guess(self.answers[0])["attempts"], 1)

    def test_invalid_guesses(self):
        for word in ("a", "12345", "zzzzz", "house!"):
            self.assertEqual(self.guess(word)["attempts"], 0)
        self.assertFalse(self.guess(self.state["clue"])["history"][0]["hit"])

    def test_win_and_lock(self):
        for word in self.answers:
            result = self.guess(word)
        self.assertEqual(result["outcome"], "won")
        self.assertEqual(result["stats"]["wins"], 1)
        self.assertEqual(self.guess(self.state["clue"])["attempts"], len(self.answers))

    def test_hints_and_reveal(self):
        for i in range(1, 6):
            hint = act(self.db, "hint", rid=self.rid)["hint"]
            self.assertEqual(hint, min(self.answers)[:min(i, 4)])
        self.assertNotIn("hint", self.guess(min(self.answers)))
        end = act(self.db, "reveal", rid=self.rid)
        self.assertNotIn(min(self.answers), end["missing"])
        self.assertEqual(end["stats"]["wins"], 0)

    def test_stale_guess(self):
        act(self.db, "reveal", rid=self.rid)
        act(self.db, "next", rid=self.rid)
        self.assertEqual(self.guess(self.answers[0])["attempts"], 0)

    def test_resume_from_disk(self):
        with tempfile.TemporaryDirectory() as folder:
            path = folder + "/test.sqlite3"
            db = connect(path)
            s = act(db)
            act(db, "guess", s["clue"], s["id"])
            db.close()
            db = connect(path)
            self.assertEqual(act(db)["history"][0]["word"], s["clue"])
            db.close()

    def test_terminal_round(self):
        with patch("builtins.input", side_effect=[*self.answers, "y", "quit", "n"]):
            with redirect_stdout(io.StringIO()) as out:
                play(self.db)
        self.assertIn("All matches found!", out.getvalue())
        self.assertIn("Remaining words:", out.getvalue())
