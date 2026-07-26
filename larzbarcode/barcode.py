"""Generate 1D barcodes — EAN-13 and Code 128 — as SVG, zero dependencies.

Encode retail EAN-13 product codes and general-purpose Code 128 (ASCII) into a
module bitmap and a crisp SVG, with correct check digits and the standard
patterns. The numeric side pairs naturally with QR from
`larzqr <https://github.com/larz-scripter/larzqr>`_ when you need both.

    from larzbarcode import ean13, code128

    ean13("400638133393").to_svg("product.svg")   # check digit added -> ...3931
    code128("SHIP-42").to_svg("label.svg")

    ean13("4006381333931").modules   # the 0/1 bar pattern (95 modules)
"""

__all__ = ["Barcode", "ean13", "code128", "ean13_check_digit", "BarcodeError"]


class BarcodeError(ValueError):
    """Invalid barcode input."""


class Barcode(object):
    """An encoded barcode: a ``modules`` bit-string (1=bar, 0=space)."""

    def __init__(self, modules, text="", symbology="", quiet=10):
        self.modules = modules
        self.text = text
        self.symbology = symbology
        self.quiet = quiet          # quiet-zone width in modules

    def __len__(self):
        return len(self.modules)

    def to_svg(self, path=None, module_width=2, height=60, quiet=None,
               show_text=True, color="#000", background="#fff"):
        """Render to an SVG string (written to ``path`` if given)."""
        quiet = self.quiet if quiet is None else quiet
        mods = self.modules
        total_mods = len(mods) + quiet * 2
        w = total_mods * module_width
        text_h = 16 if (show_text and self.text) else 0
        h = height + text_h
        parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
                 'viewBox="0 0 %d %d">' % (w, h, w, h),
                 '<rect width="%d" height="%d" fill="%s"/>' % (w, h, background)]
        x = quiet
        i = 0
        while i < len(mods):
            if mods[i] == "1":
                run = 1
                while i + run < len(mods) and mods[i + run] == "1":
                    run += 1
                parts.append('<rect x="%d" y="0" width="%d" height="%d" fill="%s"/>'
                             % (x * module_width, run * module_width, height, color))
                x += run
                i += run
            else:
                x += 1
                i += 1
        if show_text and self.text:
            parts.append('<text x="%d" y="%d" text-anchor="middle" '
                         'font-family="monospace" font-size="14" fill="%s">%s</text>'
                         % (w // 2, h - 3, color, self.text))
        parts.append("</svg>")
        svg = "".join(parts)
        if path:
            with open(path, "w") as f:
                f.write(svg)
        return svg


# ------------------------------------------------------------------ EAN-13 --

_L = ["0001101", "0011001", "0010011", "0111101", "0100011",
      "0110001", "0101111", "0111011", "0110111", "0001011"]
_G = ["0100111", "0110011", "0011011", "0100001", "0011101",
      "0111001", "0000101", "0010001", "0001001", "0010111"]
_R = ["1110010", "1100110", "1101100", "1000010", "1011100",
      "1001110", "1010000", "1000100", "1001000", "1110100"]
_PARITY = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG",
           "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def ean13_check_digit(digits12):
    """The EAN-13 check digit for the first 12 digits."""
    if len(digits12) != 12 or not digits12.isdigit():
        raise BarcodeError("EAN-13 needs 12 digits to compute a check digit")
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(digits12))
    return (10 - total % 10) % 10


def ean13(code):
    """Encode an EAN-13 barcode. Accepts 12 digits (check digit is appended) or
    13 (the check digit is verified)."""
    code = str(code).strip()
    if not code.isdigit():
        raise BarcodeError("EAN-13 must be digits")
    if len(code) == 12:
        code += str(ean13_check_digit(code))
    elif len(code) == 13:
        if int(code[12]) != ean13_check_digit(code[:12]):
            raise BarcodeError("bad EAN-13 check digit")
    else:
        raise BarcodeError("EAN-13 must be 12 or 13 digits")

    first = int(code[0])
    left, right = code[1:7], code[7:]
    parity = _PARITY[first]
    bits = ["101"]                                  # start guard
    for i, d in enumerate(left):
        bits.append(_L[int(d)] if parity[i] == "L" else _G[int(d)])
    bits.append("01010")                            # center guard
    for d in right:
        bits.append(_R[int(d)])
    bits.append("101")                              # end guard
    return Barcode("".join(bits), text=code, symbology="EAN-13", quiet=11)


# ----------------------------------------------------------------- Code 128 --
# 107 patterns (index = value). Each is 6 bar/space module widths (sum 11),
# except the stop pattern (value 106), which has 7 widths (13 modules).
_C128 = [
    "212222", "222122", "222221", "121223", "121322", "131222", "122213",
    "122312", "132212", "221213", "221312", "231212", "112232", "122132",
    "122231", "113222", "123122", "123221", "223211", "221132", "221231",
    "213212", "223112", "312131", "311222", "321122", "321221", "312212",
    "322112", "322211", "212123", "212321", "232121", "111323", "131123",
    "131321", "112313", "132113", "132311", "211313", "231113", "231311",
    "112133", "112331", "132131", "113123", "113321", "133121", "313121",
    "211331", "231131", "213113", "213311", "213131", "311123", "311321",
    "331121", "312113", "312311", "332111", "314111", "221411", "431111",
    "111224", "111422", "121124", "121421", "141122", "141221", "112214",
    "112412", "122114", "122411", "142112", "142211", "241211", "221114",
    "413111", "241112", "134111", "111242", "121142", "121241", "114212",
    "124112", "124211", "411212", "421112", "421211", "212141", "214121",
    "412121", "111143", "111341", "131141", "114113", "114311", "411113",
    "411311", "113141", "114131", "311141", "411131", "211412", "211214",
    "211232", "2331112",
]
_START_B = 104
_STOP = 106


def _widths_to_bits(widths, start_bar=True):
    bits, bar = [], start_bar
    for w in widths:
        bits.append(("1" if bar else "0") * int(w))
        bar = not bar
    return "".join(bits)


def code128(data):
    """Encode ``data`` (printable ASCII) as Code 128, code set B."""
    data = str(data)
    values = []
    for ch in data:
        o = ord(ch)
        if o < 32 or o > 126:
            raise BarcodeError("code128 (set B) needs printable ASCII: %r" % ch)
        values.append(o - 32)
    checksum = _START_B
    for i, v in enumerate(values):
        checksum += v * (i + 1)
    checksum %= 103

    symbols = [_START_B] + values + [checksum, _STOP]
    bits = "".join(_widths_to_bits(_C128[s]) for s in symbols)
    return Barcode(bits, text=data, symbology="Code128", quiet=10)
