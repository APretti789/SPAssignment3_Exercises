"""Tests for dice.dice. A seeded random generator makes the rolls repeatable."""

import random

import pytest

from dice.dice import Die, Hand


class FixedRandom(random.Random):
    """A stand-in for random.Random that returns given values, in order."""

    def __init__(self, *values: int) -> None:
        super().__init__()
        self._values = list(values)

    def randint(self, a: int, b: int) -> int:
        return self._values.pop(0)


def test_die_has_six_sides_by_default():
    assert Die().sides == 6


def test_die_needs_at_least_two_sides():
    with pytest.raises(ValueError):
        Die(sides=1)


def test_die_has_no_value_before_it_is_rolled():
    assert Die().value is None


def test_roll_stays_within_the_sides():
    die = Die(sides=6, rng=random.Random(42))
    rolls = [die.roll() for _ in range(1000)]
    assert min(rolls) == 1
    assert max(rolls) == 6


def test_roll_returns_what_the_generator_gives():
    die = Die(rng=FixedRandom(4))
    assert die.roll() == 4
    assert die.value == 4


def test_hand_total_is_the_sum_of_the_dice():
    hand = Hand(count=3, rng=FixedRandom(1, 5, 6))
    assert hand.roll() == [1, 5, 6]
    assert hand.total() == 12


def test_hand_total_is_zero_before_the_first_roll():
    assert Hand().total() == 0
