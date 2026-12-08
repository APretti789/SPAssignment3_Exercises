"""Quiz night in the terminal: questions against the clock, and a highscore list.

Written over a weekend for the quiz night at the student pub. It works, mostly, and it has no tests.
"""

import json
import os
import random
import time
from datetime import date

data = []
score = 0
streak = 0
right = 0
joker = True


def load():
    global data
    with open(os.path.join(os.path.dirname(__file__), "questions.json"), encoding="utf-8") as f:
        data = json.load(f)


def get_hs():
    # read the highscores, if there are any
    if not os.path.exists("highscores.json"):
        return []
    with open("highscores.json", encoding="utf-8") as f:
        hs = json.load(f)
    return hs


def save(name, s, cat, t):
    hs = get_hs()
    hs.append({"name": name, "score": s, "category": cat, "seconds": t, "date": str(date.today())})
    hs.sort(key=lambda x: x["score"], reverse=True)
    hs = hs[:5]
    with open("highscores.json", "w", encoding="utf-8") as f:
        json.dump(hs, f, indent=2)
    return hs


def ask(q, n, total):
    global score, streak, right, joker
    print("-" * 40)
    print(f"Question {n} of {total} ({q['category']}, level {q['level']})")
    print(q["question"])
    o = q["options"][:]
    random.shuffle(o)
    for i in range(len(o)):
        print(f"  {'ABCD'[i]}) {o[i]}")
    t0 = time.time()
    a = input("Your answer (A-D, or J for the 50/50 joker): ").strip().upper()
    if a == "J" and joker:
        # remove two wrong answers
        joker = False
        wrong = [x for x in o if x != q["options"][q["answer"]]]
        for x in random.sample(wrong, 2):
            o[o.index(x)] = "-"
        for i in range(len(o)):
            print(f"  {'ABCD'[i]}) {o[i]}")
        a = input("Your answer (A-D): ").strip().upper()
    while a not in "ABCD":
        a = input("Please answer A, B, C or D: ").strip().upper()
    t = time.time() - t0
    if o["ABCD".index(a)] == q["options"][q["answer"]]:
        p = q["level"] * 10
        if t < 5:
            p = p + 5
        elif t < 10:
            p = p + 2
        streak = streak + 1
        if streak % 3 == 0:
            p = p * 2  # three in a row doubles the points
        score = score + p
        right = right + 1
        print(f"Right! {p} points ({t:.1f} seconds).")
    else:
        streak = 0
        print(f"Wrong, it was {q['options'][q['answer']]}.")


def play():
    global score, streak, right, joker
    score = 0
    streak = 0
    right = 0
    joker = True
    load()
    print("=" * 40)
    print("QUIZ NIGHT")
    print("=" * 40)
    name = input("Your name: ").strip()
    if name == "":
        name = "Anonymous"
    cats = sorted(set(q["category"] for q in data))
    print("Categories: " + ", ".join(c.capitalize() for c in cats))
    cat = input("Choose a category (Enter for all): ").strip()
    qs = [q for q in data if cat == "" or q["category"] == cat]
    random.shuffle(qs)
    qs = qs[:5]
    start = time.time()
    for i in range(len(qs)):
        ask(qs[i], i + 1, len(qs))
    t = round(time.time() - start)
    print("=" * 40)
    pct = right * 100 // len(qs)
    print(f"{name}, you got {right} of {len(qs)} right ({pct} %) in {t} seconds.")
    print(f"Your score: {score}")
    if pct == 100:
        print("Perfect! You are the quiz master.")
    elif pct >= 60:
        print("Well done!")
    elif pct >= 40:
        print("Not bad.")
    else:
        print("Better luck next time.")
    hs = save(name, score, cat or "all", t)
    print("=" * 40)
    print("HIGHSCORES")
    for i in range(len(hs)):
        e = hs[i]
        print(f"{i + 1}. {e['name']:<12} {e['score']:>4}  {e['category']:<8} {e['date']}")
    print("=" * 40)


def old_bonus(t):
    # the bonus before we had levels
    if t < 3:
        return 10
    return 0


def main():
    while True:
        play()
        if input("Play again? [y/n] ").strip().lower() != "y":
            print("Thanks for playing!")
            break
