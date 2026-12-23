# Wordguess

**[Live demo](https://surya0901.github.io/wordguess/)** Runs this repository's own Python in the browser with [Pyodide](https://pyodide.org).

A five letter word game for the terminal. Six guesses, coloured feedback after each one, and an on screen keyboard that tracks what you have learned.

```
$ python -m wordguess

1/6 > stone
 S  T  O [N] E        green = right place, yellow = wrong place
2/6 > ?
7 words fit what you know so far.
```

Standard library only, Python 3.10 or newer.

```
python -m wordguess            # random word
python -m wordguess --daily    # same word for everyone today
python -m wordguess --no-color # brackets instead of colours
python -m unittest discover -s tests -t .
```

Typing `?` instead of a guess tells you how many words are still possible, and lists them once five or fewer remain.

It began as the [Codédex word guessing game](https://www.codedex.io/projects/build-a-word-guessing-game-with-python), which is closer to hangman. This version is the Wordle style game, mostly because scoring a guess correctly is a nice small problem.

## The scoring problem

Marking a guess looks like a one liner: green if the letter matches, yellow if it appears elsewhere in the answer, grey otherwise. That is wrong as soon as letters repeat.

Take the answer CRANE and the guess EERIE. The naive rule marks all three Es, which tells the player the answer has three Es. It has one. The correct result marks only the final E (green) and leaves the others grey.

`score()` in [`wordguess/core.py`](wordguess/core.py) does it in two passes:

1. Mark exact matches. Every answer letter that was not matched goes into a counter.
2. For each remaining guess letter, mark it yellow only if the counter still has a copy, and take that copy out.

Greens go first so an exact match is never lost to an earlier copy of the same letter claiming it.

## The `?` hint

A word is still a possible answer if scoring every past guess against it would have produced exactly the marks you saw. So the filter is one line that reuses `score()`. No separate rules about "letter X is not in position 3", which would have to be kept in sync with the scoring logic by hand.

## Structure

```
wordguess/core.py      rules: score, Game, candidate filter, daily word
wordguess/__main__.py  terminal input and output
wordguess/words.py     463 answers
tests/                 unittest
```

`core.py` never prints or reads input, which is what makes it testable and would let a web front end reuse it unchanged.

Colour is turned off automatically when output is piped or `NO_COLOR` is set, and the bracket style carries the same information for anyone who cannot tell the green and yellow apart.

## Limits

The 463 answers are also the only accepted guesses. A real version would ship a second, much larger list of valid guesses.
