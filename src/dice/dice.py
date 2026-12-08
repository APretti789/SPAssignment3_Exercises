"""Dice, with the random generator given from outside so that tests can control it."""

import random


class Die:
    """A die with a number of sides, six by default."""

    def __init__(self, sides: int = 6, rng: random.Random | None = None) -> None:
        if sides < 2:
            raise ValueError(f"a die needs at least 2 sides, got {sides}")
        self.sides = sides
        self._rng = rng or random.Random()
        self.value: int | None = None

    def roll(self) -> int:
        """Roll the die and return the value, 1 to sides."""
        self.value = self._rng.randint(1, self.sides)
        return self.value


class Hand:
    """A number of dice rolled together."""

    def __init__(self, count: int = 5, rng: random.Random | None = None) -> None:
        rng = rng or random.Random()
        self.dice = [Die(rng=rng) for _ in range(count)]

    def roll(self) -> list[int]:
        """Roll all the dice and return their values."""
        return [die.roll() for die in self.dice]

    def total(self) -> int:
        """The sum of the dice, 0 before the first roll."""
        return sum(die.value or 0 for die in self.dice)
