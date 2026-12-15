import unittest

CLUE, PATTERN = "crane", "bgbgg"
WORDS = "brine plane crane grape drone shine prune stone train prone crown green".split()
from engine import find_solutions, get_pattern


class EngineTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(get_pattern("crane", "crane"), list("ggggg"))

    def test_disjoint(self):
        self.assertEqual(get_pattern("brick", "flame"), list("bbbbb"))

    def test_misplaced(self):
        self.assertEqual(get_pattern("abcde", "eabcd"), list("yyyyy"))

    def test_exact_match_reserves_only_copy(self):
        self.assertEqual(get_pattern("eerie", "crane"), list("bbybg"))

    def test_misplaced_letter_consumed_once(self):
        self.assertEqual(get_pattern("llama", "pilot"), list("ybbbb"))

    def test_puzzle(self):
        self.assertCountEqual(find_solutions(CLUE, list(PATTERN), WORDS),
                              ["brine", "drone", "prone", "prune"])

    def test_no_solutions(self):
        self.assertEqual(find_solutions("crane", list("ggggg"), ["prone"]), [])
