"""Reads booking cards for a small restaurant.

A card starts with TC. Then come records: a tag, a length of two digits, and the data.
Example: TCN03AnaQ0202P0450.0

    N  name of the host        Q  number of guests, two digits, 01 to 99
    P  price in dollars        D  day and month, four digits, such as 2403
    C  coupon: SV and one digit

read() returns a Card, or raises BadCard if the text breaks these rules.
Any other exception is a flaw. The shares of the guests must add up to the price.
"""

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
COUPONS = ["tea", "soup", "cake"]


class BadCard(Exception):
    """The text is not a valid card. This is the expected answer to bad input."""


class Card:
    def __init__(self):
        self.name = None
        self.guests = 1
        self.cents = None
        self.date = None
        self.gift = None
        self.shares = []
        self.host_seat = None


def digits(data, size):
    if len(data) != size or not (data.isascii() and data.isdigit()):
        raise BadCard("digits expected")
    return int(data)


def read_price(card, data):
    dollars, dot, dimes = data.partition(".")
    if not dot:
        raise BadCard("price needs a dot")
    card.cents = digits(dollars, len(dollars) or 1) * 100 + digits(dimes, 1) * 10


def read_date(card, data):
    value = digits(data, 4)
    day, month = value // 100, value % 100
    if day < 1 or day > 31:
        raise BadCard("no such day")
    card.date = f"{day} {MONTHS[month - 1]}"


def read_coupon(card, data):
    if data[:1] != "S":
        raise BadCard("unknown coupon")
    if data[1:2] != "V":
        raise BadCard("unknown coupon series")
    card.gift = COUPONS[digits(data[2:], 1) - 1]


def finish(card):
    if card.cents is not None:
        share = card.cents // card.guests
        card.shares = [share] * card.guests
    if card.name is not None:
        seats = [f"seat {n}" for n in range(1, card.guests + 1)]
        card.host_seat = seats[0]
    return card


def read(text):
    if text[:1] != "T":
        raise BadCard("not a card")
    if text[1:2] != "C":
        raise BadCard("not a card")
    card, at = Card(), 2
    while at < len(text):
        tag = text[at]
        size = int(text[at + 1:at + 3])
        data = text[at + 3:at + 3 + size]
        if size < 0 or len(data) != size:
            raise BadCard("record is cut short")
        if tag == "N":
            card.name = data
        elif tag == "Q":
            card.guests = digits(data, 2)
        elif tag == "P":
            read_price(card, data)
        elif tag == "D":
            read_date(card, data)
        elif tag == "C":
            read_coupon(card, data)
        else:
            raise BadCard("unknown tag")
        at += 3 + size
    return finish(card)
