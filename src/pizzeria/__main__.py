"""Print a receipt for an example order: uv run python -m pizzeria"""

from pizzeria.receipt import receipt

if __name__ == "__main__":
    order = [
        ("margherita", "normal", []),
        ("capricciosa", "family", ["bufala", "olives"]),
        ("funghi", "small", ["garlic"]),
    ]
    print(receipt(order, student=True, delivery=True))
