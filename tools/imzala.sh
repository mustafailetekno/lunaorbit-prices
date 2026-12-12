#!/bin/bash
# Fiyat dosyalarini imzalar: v1/<ad>.json -> v1/<ad>.json.sig (Ed25519, ham baytlar uzerine, base64).
# Anahtar ortam degiskeninden gelir: FIYAT_IMZA_ANAHTARI = 32 baytlik ozel anahtar (CryptoKit rawRepresentation), base64.
# Kullanim: FIYAT_IMZA_ANAHTARI=... tools/imzala.sh v1/prices-TR.json [...]
set -euo pipefail
: "${FIYAT_IMZA_ANAHTARI:?FIYAT_IMZA_ANAHTARI yok}"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
printf '%s' "$FIYAT_IMZA_ANAHTARI" | base64 -d > "$TMP/raw" 2>/dev/null || printf '%s' "$FIYAT_IMZA_ANAHTARI" | base64 -D > "$TMP/raw"
[ "$(wc -c < "$TMP/raw" | tr -d ' ')" = 32 ] || { echo "HATA: anahtar 32 bayt degil"; exit 1; }
# PKCS#8 DER: Ed25519 sabit oneki + 32 baytlik tohum
{ printf '\x30\x2e\x02\x01\x00\x30\x05\x06\x03\x2b\x65\x70\x04\x22\x04\x20'; cat "$TMP/raw"; } > "$TMP/key.der"
for f in "$@"; do
  openssl pkeyutl -sign -rawin -inkey "$TMP/key.der" -keyform DER -in "$f" -out "$TMP/sig"
  base64 < "$TMP/sig" | tr -d '\n' > "$f.sig"
  echo "imzalandi: $f.sig"
done
