import unittest

from card import BadCard, read


class CardTest(unittest.TestCase):
    def test_full_card(self):
        card = read("TCN03AnaQ0202P0450.0D042403C03SV2")
        self.assertEqual((card.name, card.guests, card.shares), ("Ana", 2, [2500, 2500]))
        self.assertEqual((card.date, card.gift, card.host_seat), ("24 Mar", "soup", "seat 1"))

    def test_bad_cards(self):
        for text in ("", "XX", "TCZ01a", "TCN09Ana", "TCD043203", "TCC02XX"):
            with self.assertRaises(BadCard):
                read(text)


if __name__ == "__main__":
    unittest.main()
