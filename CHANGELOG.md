# Changelog

## 0.1.0
First release. Pure Python, zero dependencies.
- EAN-13: check-digit computation (append or verify), standard 95-module
  encoding with correct L/G/R parity and guard bars.
- Code 128 (set B, printable ASCII): standard 107-pattern table, weighted
  mod-103 checksum, start/stop.
- Render to SVG (crisp bars, optional human-readable text) or use the raw
  0/1 module string. 16 tests, all passing.
