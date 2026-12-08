"""Tests for pizzeria.receipt: what the receipt says for an order.

Each test gives an order and checks the receipt, as a whole or the lines it is about. An
order is a list of (pizza, size, extras).
"""

import pytest

from pizzeria.receipt import receipt


def line(text: str, amount: float) -> str:
    """A line of the receipt as the tests expect it: the text, then the amount, right-aligned."""
    return f"{text:<28}{amount:8.2f}"


def test_a_receipt_for_one_pizza_to_take_away():
    order = [("margherita", "normal", [])]

    assert receipt(order, student=False, delivery=False) == (
        "Normal margherita              85.00\n"
        "------------------------------------\n"
        "Subtotal                       85.00\n"
        "====================================\n"
        "Total                          85.00\n"
        "of which VAT                    9.11"
    )


def test_a_receipt_with_extras_a_discount_and_delivery():
    order = [
        ("vesuvio", "family", ["prosciutto", "olives"]),
        ("quattro stagioni", "small", []),
    ]

    assert receipt(order, student=True, delivery=True) == (
        "Family vesuvio                260.00\n"
        "  + prosciutto, olives\n"
        "Small quattro stagioni         92.00\n"
        "------------------------------------\n"
        "Subtotal                      352.00\n"
        "Student discount              -35.20\n"
        "Delivery                        0.00\n"
        "====================================\n"
        "Total                         316.80\n"
        "of which VAT                   33.94"
    )


@pytest.mark.parametrize(
    ("pizza", "price"),
    [
        ("margherita", 85),
        ("vesuvio", 95),
        ("funghi", 95),
        ("capricciosa", 105),
        ("quattro stagioni", 115),
    ],
)
def test_each_pizza_on_the_menu_has_its_price(pizza, price):
    text = receipt([(pizza, "normal", [])], student=False, delivery=False)

    assert line(f"Normal {pizza}", price) in text


@pytest.mark.parametrize(("size", "price"), [("small", 84), ("normal", 105), ("family", 210)])
def test_a_small_is_80_percent_and_a_family_pizza_twice_the_price(size, price):
    text = receipt([("capricciosa", size, [])], student=False, delivery=False)

    assert line(f"{size.capitalize()} capricciosa", price) in text


def test_a_pizza_not_on_the_menu_is_an_error():
    with pytest.raises(ValueError, match="No such pizza: hawaii"):
        receipt([("hawaii", "normal", [])], student=False, delivery=False)


@pytest.mark.parametrize(
    ("extras", "price"),
    [
        (["olives"], 95),
        (["olives", "garlic"], 105),
        (["prosciutto"], 110),
        (["bufala", "olives"], 120),
    ],
)
def test_an_extra_costs_10_and_prosciutto_or_bufala_25(extras, price):
    text = receipt([("margherita", "normal", extras)], student=False, delivery=False)

    assert line("Normal margherita", price) in text
    assert "  + " + ", ".join(extras) + "\n" in text


def test_the_extras_cost_twice_as_much_on_a_family_pizza():
    text = receipt([("margherita", "family", ["olives", "bufala"])], student=False, delivery=False)

    assert line("Family margherita", 170 + 70) in text


def test_the_subtotal_adds_up_the_pizzas():
    order = [("margherita", "normal", []), ("margherita", "small", ["garlic"])]

    text = receipt(order, student=False, delivery=False)

    assert line("Subtotal", 85 + 78) in text


def test_a_student_gets_10_percent_off():
    text = receipt([("capricciosa", "family", [])], student=True, delivery=False)

    assert line("Student discount", -21) in text
    assert line("Total", 189) in text


def test_an_empty_order_gives_no_discount():
    text = receipt([], student=True, delivery=False)

    assert "discount" not in text
    assert line("Total", 0) in text


def test_delivery_costs_49_below_300():
    text = receipt([("quattro stagioni", "normal", [])], student=False, delivery=True)

    assert line("Delivery", 49) in text
    assert line("Total", 115 + 49) in text


def test_delivery_is_free_from_300():
    order = [
        ("capricciosa", "normal", []),
        ("margherita", "normal", ["bufala"]),
        ("margherita", "normal", []),
    ]

    text = receipt(order, student=False, delivery=True)

    assert line("Subtotal", 300) in text
    assert line("Delivery", 0) in text
    assert line("Total", 300) in text


def test_free_delivery_counts_the_total_after_the_discount():
    order = [("quattro stagioni", "family", []), ("margherita", "normal", ["garlic"])]

    text = receipt(order, student=True, delivery=True)

    assert line("Subtotal", 325) in text
    assert line("Delivery", 49) in text
    assert line("Total", 325 - 32.5 + 49) in text


def test_no_delivery_line_when_taken_away():
    text = receipt([("margherita", "normal", [])], student=False, delivery=False)

    assert "Delivery" not in text


def test_the_total_includes_12_percent_vat():
    text = receipt([("margherita", "family", ["garlic"])], student=False, delivery=False)

    assert line("Total", 190) in text
    assert line("of which VAT", 190 - 190 / 1.12) in text
