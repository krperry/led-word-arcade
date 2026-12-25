"""The sounds of Brain Baffler, all made from arithmetic.

No sound here tells what a word or a letter is. That is always in the text
and the speech. The notes of the echo only help to remember.
"""
import numpy as np

from waves import (bell, fall_off, join, mix, noise, pulse, silence,
                   slide, soft)

ITEMS = "BFHIKOQRX"
SCALE = (0, 2, 4, 5, 7, 9, 11, 12, 14)       # half steps


def key() -> np.ndarray:
    """A letter is typed."""
    return mix(fall_off(noise(0.02, 0.3, 0.001, 3)), soft(900, 0.02, 0.3))


def rub() -> np.ndarray:
    """A letter is taken away."""
    return slide(700, 400, 0.05, 0.4)


def nothing() -> np.ndarray:
    return soft(80, 0.1, 0.8)


def item(char: str) -> np.ndarray:
    """One item of the echo. Each has its own note."""
    place = ITEMS.find(char) if char in ITEMS else int(char) - 1
    tone = 330 * 2 ** (SCALE[place] / 12)
    return pulse(tone, 0.25, 0.4, 0.25 if place % 2 else 0.5, 0.02)


def beep() -> np.ndarray:
    """A letter changes in an original game."""
    return pulse(1180, 0.05, 0.4, 0.5)


def tick() -> np.ndarray:
    """The clock of Anagrams. Each tick is a point."""
    return mix(fall_off(noise(0.015, 0.5, 0.001, 2)), soft(1900, 0.015, 0.4))


def your_turn() -> np.ndarray:
    return join(soft(660, 0.06, 0.5), silence(0.03), soft(990, 0.1, 0.5))


def start() -> np.ndarray:
    """A puzzle appears: letters fall into place."""
    return join(*(part for tone in (400, 500, 630, 800)
                  for part in (key(), soft(tone, 0.04, 0.4))))


def step() -> np.ndarray:
    """One rung up the ladder."""
    return join(soft(520, 0.05, 0.5), soft(780, 0.09, 0.5))


def back() -> np.ndarray:
    return join(soft(780, 0.05, 0.5), soft(520, 0.09, 0.5))


def found() -> np.ndarray:
    return join(bell(880, 0.1, 0.7), bell(1320, 0.2, 0.7))


def wrong() -> np.ndarray:
    return join(pulse(196, 0.12, 0.45, 0.3), silence(0.03),
                pulse(156, 0.2, 0.45, 0.3))


def before() -> np.ndarray:
    """You already had that one."""
    return join(soft(440, 0.07, 0.5), silence(0.04), soft(440, 0.07, 0.5))


def hint() -> np.ndarray:
    return join(bell(1200, 0.08, 0.5), bell(1500, 0.08, 0.5),
                bell(1200, 0.16, 0.5))


def solved() -> np.ndarray:
    return join(*(part for tone in (523, 659, 784)
                  for part in (pulse(tone, 0.08, 0.45, 0.3), silence(0.02))),
                pulse(1047, 0.3, 0.45, 0.3, 0.05))


def combo(count: int) -> np.ndarray:
    """Several in a row without a slip: a quick run, longer each time."""
    return join(*(bell(700 * 2 ** (i / 6), 0.07, 0.7)
                  for i in range(count + 1)))


def missed() -> np.ndarray:
    """The puzzle ends without an answer."""
    return join(pulse(294, 0.14, 0.45, 0.3), pulse(247, 0.14, 0.45, 0.3),
                pulse(196, 0.28, 0.45, 0.3, 0.05))


def time_left() -> np.ndarray:
    return join(bell(1100, 0.06, 0.7), silence(0.04), bell(1100, 0.06, 0.7))


def time_up() -> np.ndarray:
    return join(*(pulse(330, 0.09, 0.5, 0.3) if i % 2 == 0
                  else silence(0.05) for i in range(7)))


def over() -> np.ndarray:
    return join(pulse(392, 0.15, 0.5, 0.3), silence(0.04),
                pulse(523, 0.15, 0.5, 0.3), silence(0.04),
                pulse(659, 0.15, 0.5, 0.3), silence(0.04),
                pulse(784, 0.6, 0.5, 0.3, 0.1))


# ---- the opening announcement --------------------------------------------
def typing(count: int, seed: int) -> np.ndarray:
    """Somebody types, not quite evenly."""
    dice = np.random.default_rng(seed)
    return join(*(part for _ in range(count) for part in (
        key(), silence(0.05 + 0.08 * dice.random()))))


def intro_start() -> np.ndarray:
    """A row of the echo, then quick typing."""
    row = join(*(join(item(char), silence(0.07)) for char in "BKRX"))
    return join(row, silence(0.15), typing(9, 1979), found(), silence(0.3))


def intro_end() -> np.ndarray:
    return join(silence(0.2), typing(7, 80), solved(), silence(0.05),
                combo(5), silence(0.3))
