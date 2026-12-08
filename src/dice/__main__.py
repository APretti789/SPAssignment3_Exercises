"""Roll a hand of dice: uv run python -m dice"""

from dice.dice import Hand


def main() -> None:
    hand = Hand()
    values = hand.roll()
    print("You rolled:", " ".join(str(v) for v in values), "=", hand.total())


if __name__ == "__main__":
    main()
