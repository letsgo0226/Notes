"""Enumerate finite symbolic scores; no external music or audio dependencies."""
import itertools
def scores(alphabet, length):
    if not 1 <= len(alphabet) <= 128 or not 0 <= length <= 4:
        raise ValueError("bounded alphabet/length")
    return itertools.product(alphabet, repeat=length)
def render(score, tuning):
    return [tuning[n] for n in score]
# Any finite score over a finite alphabet is covered in the unbounded
# mathematical family; this implementation intentionally bounds each run.
