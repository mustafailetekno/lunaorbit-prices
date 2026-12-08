# LunaOrbit prices

Public price file read by the LunaOrbit iOS app. It holds only public subscription prices with their source links. No personal data.

- `v1/prices-TR.json`: Turkey (TRY). Format version 1.
- Prices are kept per payment channel (`appStore`, `web`, `googlePlay`, `operator`). An unknown channel is left out; the app never guesses.
- Every plan has `verifiedAt` and `sourceUrl`.
- `isSample: true` means the figures are research numbers that still need to be re-verified.

A daily GitHub Actions job will update this file later. A run that cannot read a site keeps the old value and never publishes a 0 or empty price.
