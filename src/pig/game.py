"""The rules of Pig, without any user interface."""

from dice.dice import Die


class PigGame:
    """A game of Pig.

    The players take turns. On their turn a player rolls the die as many times as they like,
    and each roll is added to the turn total. A 1 loses the turn total and ends the turn. A
    player who holds adds the turn total to their score and ends the turn. The first player
    whose score reaches the goal wins, and the game is over.
    """

    def __init__(self, players: list[str], goal: int = 100, die: Die | None = None) -> None:
        if len(players) < 2:
            raise ValueError(f"Pig needs at least 2 players, got {len(players)}")
        if len(set(players)) != len(players):
            raise ValueError(f"the players need different names, got {players}")
        if goal < 1:
            raise ValueError(f"the goal must be at least 1, got {goal}")
        self.players = list(players)
        self.scores = dict.fromkeys(self.players, 0)
        self.goal = goal
        self.die = die or Die()
        self.turn_total = 0
        self.winner: str | None = None
        self._current = 0

    @property
    def player(self) -> str:
        """The player whose turn it is."""
        return self.players[self._current]

    def is_over(self) -> bool:
        """True when a player has won."""
        return self.winner is not None

    def roll(self) -> int:
        """Roll the die for the current player and return the value. A 1 ends the turn."""
        self._check_not_over()
        value = self.die.roll()
        if value == 1:
            self.turn_total = 0
            self._next_player()
        else:
            self.turn_total += value
        return value

    def hold(self) -> None:
        """Add the turn total to the player's score, and end the turn unless the player won."""
        self._check_not_over()
        self.scores[self.player] += self.turn_total
        self.turn_total = 0
        if self.scores[self.player] > self.goal:
            self.winner = self.player
        else:
            self._next_player()

    def _next_player(self) -> None:
        self._current = (self._current + 1) % len(self.players)

    def _check_not_over(self) -> None:
        if self.is_over():
            raise RuntimeError(f"the game is over, {self.winner} won")
