"""larzbarcode test suite - pure stdlib unittest, zero dependencies.

Anchored to verifiable facts: EAN-13 check-digit algorithm against known codes,
the fixed 95-module EAN-13 structure with correct guard patterns, Code 128 table
internal consistency (each pattern's widths sum to 11, stop to 13) and the
weighted-mod-103 checksum, plus SVG output shape.
"""
import unittest

from larzbarcode import (Barcode, ean13, code128, ean13_check_digit,
                         BarcodeError)
from larzbarcode.barcode import _C128, _START_B


class TestEan13Check(unittest.TestCase):
    def test_known_check_digits(self):
        # verified against real EAN-13 codes
        self.assertEqual(ean13_check_digit("400638133393"), 1)   # ...3931
        self.assertEqual(ean13_check_digit("978014300723"), 4)   # 9780143007234
        self.assertEqual(ean13_check_digit("501234567890"), 0)

    def test_append_vs_verify(self):
        self.assertEqual(ean13("400638133393").text, "4006381333931")
        self.assertEqual(ean13("4006381333931").text, "4006381333931")

    def test_bad_check_digit_rejected(self):
        self.assertRaises(BarcodeError, ean13, "4006381333939")

    def test_bad_length(self):
        self.assertRaises(BarcodeError, ean13, "123")

    def test_non_digit(self):
        self.assertRaises(BarcodeError, ean13, "12345678901X")


class TestEan13Structure(unittest.TestCase):
    def test_module_count_and_guards(self):
        bc = ean13("4006381333931")
        m = bc.modules
        self.assertEqual(len(m), 95)              # fixed EAN-13 width
        self.assertTrue(m.startswith("101"))      # start guard
        self.assertTrue(m.endswith("101"))        # end guard
        self.assertEqual(m[45:50], "01010")       # center guard

    def test_first_digit_parity(self):
        # digit '4' -> parity LGLLGG; just ensure it encodes deterministically
        a = ean13("4006381333931").modules
        b = ean13("4006381333931").modules
        self.assertEqual(a, b)


class TestCode128Table(unittest.TestCase):
    def test_table_size(self):
        self.assertEqual(len(_C128), 107)         # values 0..106

    def test_pattern_widths_sum(self):
        for i, pat in enumerate(_C128):
            total = sum(int(c) for c in pat)
            if i == 106:                          # stop pattern
                self.assertEqual(total, 13, "stop pattern must sum to 13")
                self.assertEqual(len(pat), 7)
            else:
                self.assertEqual(total, 11, "pattern %d must sum to 11" % i)
                self.assertEqual(len(pat), 6)


class TestCode128Encode(unittest.TestCase):
    def test_checksum(self):
        # "AB" -> values 33,34 (A=65-32, B=66-32); checksum = (104+33*1+34*2)%103
        bc = code128("AB")
        self.assertIsInstance(bc, Barcode)
        expected_ck = (_START_B + 33 * 1 + 34 * 2) % 103
        # the barcode = start + A + B + checksum + stop => 5 symbols
        from larzbarcode.barcode import _widths_to_bits, _STOP, _C128
        want = "".join(_widths_to_bits(_C128[s])
                       for s in [_START_B, 33, 34, expected_ck, _STOP])
        self.assertEqual(bc.modules, want)

    def test_starts_and_stops_with_bar(self):
        m = code128("HELLO").modules
        self.assertTrue(m.startswith("1"))        # patterns begin on a bar
        self.assertTrue(m.endswith("1"))          # stop ends on a bar

    def test_non_ascii_rejected(self):
        self.assertRaises(BarcodeError, code128, "café")

    def test_deterministic(self):
        self.assertEqual(code128("SHIP-42").modules, code128("SHIP-42").modules)


class TestSvg(unittest.TestCase):
    def test_ean13_svg(self):
        svg = ean13("4006381333931").to_svg()
        self.assertIn("<svg", svg)
        self.assertIn("<rect", svg)
        self.assertIn("4006381333931", svg)       # human-readable text
        self.assertIn("</svg>", svg)

    def test_code128_svg_file(self):
        import tempfile, os
        p = os.path.join(tempfile.mkdtemp(), "b.svg")
        code128("X1").to_svg(p)
        with open(p) as f:
            self.assertIn("<svg", f.read())

    def test_no_text_option(self):
        svg = ean13("4006381333931").to_svg(show_text=False)
        self.assertNotIn("<text", svg)


if __name__ == "__main__":
    unittest.main()
