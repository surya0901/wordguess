import datetime as dt
import unittest

from wordguess.core import Game, Mark, daily_word, remaining, score
from wordguess.words import WORDS

H, N, M = Mark.HIT, Mark.NEAR, Mark.MISS


class Score(unittest.TestCase):
    def test_all_hits(self):
        self.assertEqual(score("crane", "crane"), [H] * 5)

    def test_no_shared_letters(self):
        self.assertEqual(score("ghost", "apple"), [M] * 5)

    def test_wrong_place(self):
        self.assertEqual(score("nacre", "crane"), [N, N, N, N, H])

    def test_repeated_guess_letter_is_marked_once(self):
        # CRANE has one E, at the end. Only the last E of EERIE counts.
        self.assertEqual(score("eerie", "crane"), [M, M, N, M, H])

    def test_exact_match_takes_priority_over_an_earlier_copy(self):
        # ALLOW has two Ls. LLAMA: first L is in the wrong place, second is exact.
        self.assertEqual(score("llama", "allow"), [N, H, N, M, M])

    def test_two_copies_in_answer_allow_two_marks(self):
        # EVERY has two Es. GEESE can claim both: one exact, one out of place. The third gets nothing.
        self.assertEqual(score("geese", "every"), [M, N, H, M, M])

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            score("cat", "crane")


class Filtering(unittest.TestCase):
    def test_answer_always_survives_its_own_history(self):
        for answer in ("crane", "allow", "every", "sweet"):
            history = [(g, score(g, answer)) for g in ("stone", "llama", "eerie")]
            self.assertIn(answer, remaining(WORDS, history))

    def test_each_guess_can_only_shrink_the_list(self):
        answer = "sugar"
        history, sizes = [], [len(WORDS)]
        for guess in ("crane", "solid", "super"):
            history.append((guess, score(guess, answer)))
            sizes.append(len(remaining(WORDS, history)))
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertLess(sizes[-1], 10)


class Play(unittest.TestCase):
    def test_win(self):
        game = Game("crane", WORDS)
        game.guess("stone")
        self.assertFalse(game.over)
        game.guess("CRANE ")
        self.assertTrue(game.won and game.over)

    def test_loss_after_six(self):
        game = Game("crane", WORDS)
        for _ in range(6):
            game.guess("stone")
        self.assertTrue(game.over)
        self.assertFalse(game.won)
        with self.assertRaises(ValueError):
            game.guess("crane")

    def test_bad_guesses_do_not_use_a_turn(self):
        game = Game("crane", WORDS)
        for bad in ("cat", "zzzzz", "cr4ne", ""):
            with self.assertRaises(ValueError):
                game.guess(bad)
        self.assertEqual(game.history, [])

    def test_keyboard_keeps_the_best_mark(self):
        game = Game("crane", WORDS)
        game.guess("ocean")  # C is in the wrong place here
        game.guess("clean")  # and exact here
        self.assertEqual(game.keyboard()["c"], H)
        self.assertEqual(game.keyboard()["o"], M)


class Words(unittest.TestCase):
    def test_list_is_clean(self):
        self.assertEqual(len(WORDS), len(set(WORDS)))
        self.assertTrue(all(len(w) == 5 and w.isalpha() and w.islower() for w in WORDS))

    def test_daily_word_is_stable_and_cycles_through_everything(self):
        day = dt.date(2026, 12, 19)
        self.assertEqual(daily_word(WORDS, day), daily_word(WORDS, day))
        seen = {daily_word(WORDS, day + dt.timedelta(days=i)) for i in range(len(WORDS))}
        self.assertEqual(len(seen), len(WORDS))


if __name__ == "__main__":
    unittest.main()
