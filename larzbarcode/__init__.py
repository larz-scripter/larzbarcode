"""larzbarcode - EAN-13 and Code 128 barcodes as SVG, zero dependencies."""
from larzbarcode.barcode import (
    Barcode, ean13, code128, ean13_check_digit, BarcodeError,
)

__version__ = "0.1.0"
__all__ = ["Barcode", "ean13", "code128", "ean13_check_digit", "BarcodeError"]
