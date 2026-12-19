"""Game rules. Nothing in here prints or reads input."""

from __future__ import annotations

import datetime as dt
from collections import Counter
from enum import Enum


class Mark(Enum):
    HIT = "hit"        # right letter, right place
    NEAR = "near"      # letter is in the word, somewhere else
    MISS = "miss"      # letter is not in the word (or no copies of it are left)


def score(guess: str, answer: str) -> list[Mark]:
    """Mark each letter of `guess` against `answer`.

    Repeated letters are the reason this takes two passes. With the answer
    CRANE and the guess EERIE, only one E may be marked: the answer has a
    single E, and it is in the last position, so the last E is a HIT and the
    first two are MISSes. A single pass that asks "is this letter anywhere in
    the answer?" would wrongly mark all three.
    """
    if len(guess) != len(answer):
        raise ValueError("guess and answer must be the same length")

    marks = [Mark.MISS] * len(guess)

    # Pass 1: exact matches. Everything else in the answer goes into a pool.
    pool: Counter[str] = Counter()
    for i, (g, a) in enumerate(zip(guess, answer)):
        if g == a:
            marks[i] = Mark.HIT
        else:
            pool[a] += 1

    # Pass 2: a non-matching letter is NEAR only while the pool still holds a
    # copy of it, and claiming it uses that copy up.
    for i, g in enumerate(guess):
        if marks[i] is Mark.MISS and pool[g] > 0:
            marks[i] = Mark.NEAR
            pool[g] -= 1

    return marks


def consistent(candidate: str, history: list[tuple[str, list[Mark]]]) -> bool:
    """Could `candidate` be the answer, given every guess and result so far?

    A word is still possible exactly when scoring each past guess against it
    reproduces the marks that were actually shown.
    """
    return all(score(guess, candidate) == marks for guess, marks in history)


def remaining(words: list[str], history: list[tuple[str, list[Mark]]]) -> list[str]:
    return [word for word in words if consistent(word, history)]


def daily_word(words: list[str], day: dt.date) -> str:
    """Same word for everyone on a given day, a different one the next."""
    # 7919 is prime and shares no factor with the list length, so stepping by
    # it visits every word once before repeating instead of walking the list
    # in alphabetical order.
    return words[(day.toordinal() * 7919) % len(words)]


class Game:
    def __init__(self, answer: str, words: list[str], max_guesses: int = 6):
        self.answer = answer
        self.words = words
        self.allowed = set(words)
        self.max_guesses = max_guesses
        self.history: list[tuple[str, list[Mark]]] = []

    def guess(self, raw: str) -> list[Mark]:
        if self.over:
            raise ValueError("the game is over")
        word = raw.strip().lower()
        if len(word) != len(self.answer) or not word.isalpha():
            raise ValueError(f"guesses are {len(self.answer)} letters")
        if word not in self.allowed:
            raise ValueError(f"{word.upper()} is not in the word list")

        marks = score(word, self.answer)
        self.history.append((word, marks))
        return marks

    @property
    def won(self) -> bool:
        return bool(self.history) and self.history[-1][0] == self.answer

    @property
    def over(self) -> bool:
        return self.won or len(self.history) >= self.max_guesses

    def candidates(self) -> list[str]:
        return remaining(self.words, self.history)

    def keyboard(self) -> dict[str, Mark]:
        """Best known mark for each letter guessed so far."""
        rank = {Mark.MISS: 0, Mark.NEAR: 1, Mark.HIT: 2}
        best: dict[str, Mark] = {}
        for word, marks in self.history:
            for letter, mark in zip(word, marks):
                if letter not in best or rank[mark] > rank[best[letter]]:
                    best[letter] = mark
        return best
