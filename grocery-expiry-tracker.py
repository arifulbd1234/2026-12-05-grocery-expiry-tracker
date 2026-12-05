#!/usr/bin/env python3
"""Grocery Expiry Tracker - Day 60 (2026-12-05)
Practical everyday tool: keep track of what is in the fridge and kitchen
and when it expires, so food does not go bad unnoticed. Add groceries
with their expiry dates, see what expires soon, what is already expired,
and use up items before they go to waste.

Usage:
    python3 grocery-expiry-tracker.py                  # interactive mode
    python3 grocery-expiry-tracker.py --test           # self-test
    python3 grocery-expiry-tracker.py --add "Dudh" 2026-12-05 2 "Dairy"
    python3 grocery-expiry-tracker.py --list           # all items, soonest first
    python3 grocery-expiry-tracker.py --expiring-soon  # expires within 3 days
    python3 grocery-expiry-tracker.py --expired        # already expired
    python3 grocery-expiry-tracker.py --use "Dudh" 1   # use 1 unit
    python3 grocery-expiry-tracker.py --remove "Dudh"  # remove an item
"""

import argparse
import json
import os
import sys
from datetime import date, datetime

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "grocery_expiry_data.json")

SOON_DAYS = 3


def parse_date(text):
    """Parse a YYYY-MM-DD date, or None when it is not a valid date."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None


def days_left(expiry, today=None):
    """Days until expiry from today (negative when already expired)."""
    today = today or date.today()
    return (expiry - today).days


def status_for(days):
    """Human status for an item based on days left."""
    if days < 0:
        return "EXPIRED"
    if days == 0:
        return "AJKEI SES"
    if days <= SOON_DAYS:
        return "SIGGIRI SES"
    return "OK"


def load_data(path=DATA_FILE):
    if not os.path.exists(path):
        return {"items": []}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_data(data, path=DATA_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def add_item(data, name, expiry, quantity=1, category="General"):
    """Add an item; returns an error message or None on success."""
    if quantity <= 0:
        return "Poriman 1 ba tar besi hote hobe."
    if parse_date(expiry) is None:
        return "Tarikh ta YYYY-MM-DD format e dao, jemon 2026-12-10."
    for item in data["items"]:
        if item["name"].lower() == name.lower():
            return f"'{name}' age thekei ache - age --use / --remove kore nao."
    data["items"].append({
        "name": name,
        "expiry": expiry,
        "quantity": quantity,
        "category": category,
    })
    return None


def use_item(data, name, amount=1):
    """Use up some of an item; removes it when nothing is left."""
    for item in data["items"]:
        if item["name"].lower() == name.lower():
            if amount <= 0:
                return "Poriman 1 ba tar besi hote hobe."
            if amount > item["quantity"]:
                return f"'{name}' sudhu {item['quantity']} ta ache."
            item["quantity"] -= amount
            if item["quantity"] == 0:
                data["items"].remove(item)
                return f"'{name}' ses hoye geche - list theke sorano holo."
            return f"'{name}' {amount} ta use holo, baki {item['quantity']} ta."
    return f"'{name}' list e pelam na."


def remove_item(data, name):
    """Remove an item completely; True when something was removed."""
    before = len(data["items"])
    data["items"] = [i for i in data["items"]
                     if i["name"].lower() != name.lower()]
    return len(data["items"]) < before


def sorted_items(data, today=None):
    """All items sorted by expiry date, soonest first."""
    today = today or date.today()
    return sorted(data["items"],
                  key=lambda i: parse_date(i["expiry"]) or date.max)


def show_items(items, today=None, title="Grocery list"):
    today = today or date.today()
    print(f"\n{title} (aj: {today})")
    print("-" * 52)
    if not items:
        print("Kichu nai - --add diye prothom item ta jog koro.")
        return
    for item in items:
        expiry = parse_date(item["expiry"])
        left = days_left(expiry, today)
        if left < 0:
            left_text = f"{-left} din age ses"
        elif left == 0:
            left_text = "ajkei ses"
        else:
            left_text = f"{left} din baki"
        print(f"{item['name']} ({item['category']}) x{item['quantity']} - "
              f"{item['expiry']} - {left_text} - {status_for(left)}")
    print("-" * 52)


def expiring_soon(data, days=SOON_DAYS, today=None):
    """Items expiring within `days` days, including already expired ones."""
    today = today or date.today()
    return [i for i in sorted_items(data, today)
            if 0 <= days_left(parse_date(i["expiry"]), today) <= days]


def expired_items(data, today=None):
    """Items whose expiry date has already passed."""
    today = today or date.today()
    return [i for i in sorted_items(data, today)
            if days_left(parse_date(i["expiry"]), today) < 0]


def interactive():
    data = load_data()
    print("Grocery Expiry Tracker - fridge / kitchen er jinish er meyad dekho")
    while True:
        print("\n1. List dekho  2. Notun item jog koro  3. Use koro  "
              "4. Remove koro  5. Ber hoye jao")
        choice = input("Ki korbe? (1-5): ").strip()
        if choice == "1":
            show_items(sorted_items(data))
        elif choice == "2":
            name = input("Item er nam: ").strip()
            expiry = input("Meyad ses er tarikh (YYYY-MM-DD): ").strip()
            qty = input("Poriman (default 1): ").strip() or "1"
            category = input("Category (default General): ").strip() or "General"
            try:
                qty = int(qty)
            except ValueError:
                print("Poriman ta number e dao.")
                continue
            error = add_item(data, name, expiry, qty, category)
            if error:
                print(error)
            else:
                save_data(data)
                print(f"'{name}' jog holo - meyad {expiry}.")
        elif choice == "3":
            name = input("Kon item use korbe? ").strip()
            amount = input("Koto ta? (default 1): ").strip() or "1"
            try:
                amount = int(amount)
            except ValueError:
                print("Poriman ta number e dao.")
                continue
            print(use_item(data, name, amount))
            save_data(data)
        elif choice == "4":
            name = input("Kon item sorabe? ").strip()
            if remove_item(data, name):
                save_data(data)
                print(f"'{name}' sorano holo.")
            else:
                print(f"'{name}' list e pelam na.")
        elif choice == "5":
            print("Thik ache, abar dekha hobe!")
            break
        else:
            print("1-5 er moddhe ekta dao.")


def run_tests():
    """Self-test with fixed dates so the result never depends on today."""
    today = date(2026, 12, 4)
    assert parse_date("2026-12-10") == date(2026, 12, 10)
    assert parse_date("10-12-2026") is None
    assert days_left(date(2026, 12, 10), today) == 6
    assert days_left(date(2026, 12, 1), today) == -3
    assert status_for(-1) == "EXPIRED"
    assert status_for(0) == "AJKEI SES"
    assert status_for(2) == "SIGGIRI SES"
    assert status_for(10) == "OK"

    data = {"items": []}
    assert add_item(data, "Dudh", "2026-12-05", 2, "Dairy") is None
    assert add_item(data, "Dim", "2026-12-20", 12) is None
    assert add_item(data, "Pawruti", "2026-12-02", 1, "Bakery") is None
    assert add_item(data, "Dudh", "2026-12-06", 1) is not None  # duplicate
    assert add_item(data, "Chal", "2026/12/10", 1) is not None  # bad date
    assert len(data["items"]) == 3

    soon = expiring_soon(data, today=today)
    assert [i["name"] for i in soon] == ["Dudh"], soon
    expired = expired_items(data, today=today)
    assert [i["name"] for i in expired] == ["Pawruti"], expired
    ordered = sorted_items(data, today=today)
    assert [i["name"] for i in ordered] == ["Pawruti", "Dudh", "Dim"]

    assert "baki 1 ta" in use_item(data, "Dudh", 1)
    assert "ses hoye geche" in use_item(data, "Dudh", 1)
    assert remove_item(data, "Dim") is True
    assert remove_item(data, "Dim") is False
    assert len(data["items"]) == 1  # only Pawruti left
    print("✅ Sob test pass: Dudh 2 din baki (SIGGIRI SES), "
          "Pawruti 2 din age expired, Dim use/remove thik ache")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Grocery Expiry Tracker - meyad ses howar age janiye dey")
    parser.add_argument("--test", action="store_true",
                        help="self-test chalao")
    parser.add_argument("--add", nargs=4, metavar=("NAM", "TARIKH", "PORIMAN", "CATEGORY"),
                        help='item jog koro: --add "Dudh" 2026-12-05 2 Dairy')
    parser.add_argument("--list", action="store_true",
                        help="sob item dekhao, meyad onujayi sajano")
    parser.add_argument("--expiring-soon", action="store_true",
                        help="3 diner moddhe ja ses hobe ta dekhao")
    parser.add_argument("--expired", action="store_true",
                        help="ja already expired ta dekhao")
    parser.add_argument("--use", nargs=2, metavar=("NAM", "PORIMAN"),
                        help='item use koro: --use "Dudh" 1')
    parser.add_argument("--remove", metavar="NAM",
                        help="item soriye dao")
    args = parser.parse_args(argv)

    if args.test:
        return run_tests()

    data = load_data()
    if args.add:
        name, expiry, qty, category = args.add
        try:
            qty = int(qty)
        except ValueError:
            print("Poriman ta number e dao.")
            return 1
        error = add_item(data, name, expiry, qty, category)
        if error:
            print(error)
            return 1
        save_data(data)
        print(f"'{name}' jog holo - meyad {expiry}, {qty} ta.")
    elif args.use:
        name, amount = args.use
        try:
            amount = int(amount)
        except ValueError:
            print("Poriman ta number e dao.")
            return 1
        print(use_item(data, name, amount))
        save_data(data)
    elif args.remove:
        if remove_item(data, args.remove):
            save_data(data)
            print(f"'{args.remove}' sorano holo.")
        else:
            print(f"'{args.remove}' list e pelam na.")
    elif args.expiring_soon:
        show_items(expiring_soon(data), title="Siggi ri ses hobe")
    elif args.expired:
        show_items(expired_items(data), title="Already expired")
    elif args.list:
        show_items(sorted_items(data))
    else:
        interactive()
    return 0


if __name__ == "__main__":
    sys.exit(main())
