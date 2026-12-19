"""Terminal front end.  python -m wordguess [--daily] [--no-color]"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import random
import sys

from .core import Game, Mark
from .words import WORDS

STYLE = {Mark.HIT: "\033[30;42m", Mark.NEAR: "\033[30;43m", Mark.MISS: "\033[37;100m"}
RESET = "\033[0m"
PLAIN = {Mark.HIT: "[{}]", Mark.NEAR: "({})", Mark.MISS: " {} "}


def render(word: str, marks: list[Mark], color: bool) -> str:
    if color:
        return "".join(f"{STYLE[m]} {c.upper()} {RESET}" for c, m in zip(word, marks))
    return "".join(PLAIN[m].format(c.upper()) for c, m in zip(word, marks))


def render_keyboard(game: Game, color: bool) -> str:
    known = game.keyboard()
    rows = []
    for i, row in enumerate(("qwertyuiop", "asdfghjkl", "zxcvbnm")):
        keys = []
        for letter in row:
            mark = known.get(letter)
            if mark is None:
                keys.append(f" {letter.upper()} ")
            elif color:
                keys.append(f"{STYLE[mark]} {letter.upper()} {RESET}")
            else:
                keys.append(PLAIN[mark].format(letter.upper()))
        rows.append(" " * (i * 2) + "".join(keys))
    return "\n".join(rows)


def main() -> int:
    parser = argparse.ArgumentParser(prog="wordguess", description="Guess the five letter word in six tries.")
    parser.add_argument("--daily", action="store_true", help="play today's word (same for everyone)")
    parser.add_argument("--no-color", action="store_true", help="use brackets instead of colours")
    args = parser.parse_args()

    # NO_COLOR is a convention many terminal tools follow. Also drop colour when piped.
    color = not args.no_color and "NO_COLOR" not in os.environ and sys.stdout.isatty()

    answer = daily_answer() if args.daily else random.choice(WORDS)
    game = Game(answer, WORDS)

    print("Guess the word. Type ? for a count of words still possible, or q to quit.")
    if not color:
        print("[X] right place   (X) wrong place    X  not in the word")

    while not game.over:
        try:
            raw = input(f"\n{len(game.history) + 1}/{game.max_guesses} > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 130

        if raw == "q":
            break
        if raw == "?":
            left = game.candidates()
            sample = ", ".join(w.upper() for w in left[:5]) if len(left) <= 5 else ""
            print(f"{len(left)} word{'s' if len(left) != 1 else ''} fit what you know so far. {sample}".rstrip())
            continue

        try:
            game.guess(raw)
        except ValueError as error:
            print(error)
            continue

        print()
        for word, marks in game.history:
            print(render(word, marks, color))
        print()
        print(render_keyboard(game, color))

    if game.won:
        print(f"\nGot it in {len(game.history)}.")
    else:
        print(f"\nThe word was {game.answer.upper()}.")
    return 0


def daily_answer() -> str:
    from .core import daily_word

    return daily_word(WORDS, dt.date.today())


if __name__ == "__main__":
    sys.exit(main())
