# LunaOrbit prices

Public price file read by the LunaOrbit iOS app. It holds only public subscription prices with their source links. No personal data.

- `v1/prices-TR.json`: Turkey (TRY). Format version 1.
- Prices are kept per payment channel (`appStore`, `web`, `googlePlay`, `operator`). An unknown channel is left out; the app never guesses.
- Every plan has `verifiedAt` and `sourceUrl`.
- `isSample: true` means the figures are research numbers that still need to be re-verified.

- `v1/prices-TR.json.sig`: Ed25519 signature of the file's raw bytes (base64). LunaOrbit 1.1 and later use the file only with a valid signature. GitHub Actions (`.github/workflows/imza.yml`) checks and signs every change on `main`; a file that fails `tools/dogrula.py` is not signed.

A weekly task proposes updates on an `oneri/fiyat-YYYY-MM-DD` branch with a report in `ozet/HAFTALIK-OZET.md`. A run that cannot read a site keeps the old value and never publishes a 0 or empty price. Price changes reach `main` only after review.
