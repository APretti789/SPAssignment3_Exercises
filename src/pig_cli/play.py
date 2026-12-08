"""Pig in the terminal, you against the computer.

Written the quick way: it works, it has no tests, and it is hard to test.
"""

import random
import time

GOAL = 100
COMPUTER_HOLDS_AT = 20

scores = {"you": 0, "computer": 0}


def human_turn():
    turn_total = 0
    while True:
        answer = input(f"Your turn total is {turn_total}. Roll or hold? [r/h] ")
        if answer.strip().lower() == "h":
            scores["you"] += turn_total
            print(f"You hold. Your score is {scores['you']}.")
            return
        value = random.randint(1, 6)
        if value == 1:
            print("You rolled a 1 and lose your turn total.")
            return
        turn_total += value
        print(f"You rolled a {value}.")


def computer_turn():
    turn_total = 0
    while turn_total < COMPUTER_HOLDS_AT and scores["computer"] + turn_total < GOAL:
        time.sleep(0.5)  # so that you can follow what the computer does
        value = random.randint(1, 6)
        if value == 1:
            print("The computer rolled a 1 and loses its turn total.")
            return
        turn_total += value
        print(f"The computer rolled a {value}.")
    scores["computer"] += turn_total
    print(f"The computer holds. Its score is {scores['computer']}.")


def play():
    scores["you"] = 0
    scores["computer"] = 0
    print(f"Pig: the first to {GOAL} wins. A 1 loses your turn total.")
    while True:
        human_turn()
        if scores["you"] >= GOAL:
            print("You win!")
            return
        computer_turn()
        if scores["computer"] >= GOAL:
            print("The computer wins.")
            return
        print(f"You have {scores['you']}, the computer {scores['computer']}.")


def main():
    while True:
        play()
        if input("Play again? [y/n] ") != "y":
            print("Bye!")
            return
