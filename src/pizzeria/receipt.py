"""The receipt of Pizzeria Pomodoro.

It works, and it has tests. It was also written in a hurry, the night before the opening.
"""


def receipt(order, student, delivery):
    """Return the receipt for an order, as text."""
    r = []
    t = 0
    # order is a list of (pizza, size, extras)
    for o in order:
        p = price(o[0], o[1])
        e = 0
        for x in o[2]:
            if x == "prosciutto" or x == "bufala":
                e += 25
            else:
                e += 10
        if o[1] == "family":
            e = e * 2
        r.append((o[1].capitalize() + " " + o[0]).ljust(28) + f"{p + e:8.2f}")
        if len(o[2]) > 0:
            r.append("  + " + ", ".join(o[2]))
        t = t + p + e
    r.append("-" * 36)
    r.append("Subtotal".ljust(28) + f"{t:8.2f}")
    # 10 % off for students and seniors
    if student and t > 0:
        d = t * 0.1
        r.append("Student discount".ljust(28) + f"{-d:8.2f}")
        t = t - d
    if delivery:
        if t >= 300:
            r.append("Delivery".ljust(28) + f"{0:8.2f}")
        else:
            r.append("Delivery".ljust(28) + f"{49:8.2f}")
            t = t + 49
    r.append("=" * 36)
    r.append("Total".ljust(28) + f"{t:8.2f}")
    r.append("of which VAT".ljust(28) + f"{t - t / 1.12:8.2f}")
    return "\n".join(r)


def price(n, s):
    """Return the price of a pizza."""
    if n == "margherita":
        x = 85
    elif n == "vesuvio" or n == "funghi":
        x = 95
    elif n == "capricciosa":
        x = 105
    elif n == "quattro stagioni":
        x = 115
    else:
        raise ValueError("No such pizza: " + n)
    if s == "small":
        x = x * 0.8
    elif s == "family":
        x = x * 2
    # x = x * 1.25 for the big one, if we get bigger boxes
    return x
