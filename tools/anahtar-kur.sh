#!/bin/zsh
# LunaOrbit fiyat imzasi icin tek seferlik kurulum (Mustafa'nin Mac'inde, gh oturumu acik olmali).
# Ozel anahtar ekrana ve diske yazilmaz. Yedegi Anahtar Zinciri'ne gider ("LunaOrbit fiyat imza" / k1).
# Yaptiklari: 1) anahtar uretir (varsa yeniden uretmez)  2) GitHub secret FIYAT_IMZA_ANAHTARI yazar
#             3) acik anahtari LunaOrbit uygulamasina (surum-1.1 dalinda PriceFeedSignature.swift) yazar.
# Kullanim: tools/anahtar-kur.sh [LunaOrbit klasoru, varsayilan ~/Documents/LunaOrbit]
set -euo pipefail
cd "$(dirname "$0")/.."
REPO=mustafailetekno/lunaorbit-prices
APP=${1:-$HOME/Documents/LunaOrbit}
SWIFT_FILE="$APP/LunaOrbit/Services/PriceFeed/PriceFeedSignature.swift"
gh auth status >/dev/null 2>&1 || { echo "HATA: gh oturumu yok (gh auth login)"; exit 1; }
[[ -f "$SWIFT_FILE" ]] || { echo "HATA: $SWIFT_FILE yok (LunaOrbit surum-1.1 dalinda olmali)"; exit 1; }

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
cat > "$TMP/yeni.swift" <<'SW'
import CryptoKit
print(Curve25519.Signing.PrivateKey().rawRepresentation.base64EncodedString())
SW
cat > "$TMP/acik.swift" <<'SW'
import CryptoKit
import Foundation
let d = Data(base64Encoded: ProcessInfo.processInfo.environment["PRIV"]!)!
print(try! Curve25519.Signing.PrivateKey(rawRepresentation: d).publicKey.rawRepresentation.base64EncodedString())
SW

if security find-generic-password -s "LunaOrbit fiyat imza" -a k1 >/dev/null 2>&1; then
  echo "Imza anahtari Anahtar Zinciri'nde zaten var; yeniden uretilmedi."
  PRIV=$(security find-generic-password -s "LunaOrbit fiyat imza" -a k1 -w)
else
  PRIV=$(swift "$TMP/yeni.swift")
  [[ ${#PRIV} -eq 44 ]] || { echo "HATA: anahtar uretilemedi"; exit 1; }
  security add-generic-password -s "LunaOrbit fiyat imza" -a k1 -w "$PRIV"
  echo "Imza anahtari uretildi, yedegi Anahtar Zinciri'nde (LunaOrbit fiyat imza / k1)."
fi
PUB=$(PRIV="$PRIV" swift "$TMP/acik.swift")
[[ -n "$PUB" ]] || { echo "HATA: acik anahtar hesaplanamadi"; exit 1; }
print -rn -- "$PRIV" | gh secret set FIYAT_IMZA_ANAHTARI -R $REPO
unset PRIV
echo "GitHub secret yazildi: FIYAT_IMZA_ANAHTARI ($REPO)"

if grep -q "ANAHTAR_KURULUMDA_YAZILACAK" "$SWIFT_FILE"; then
  sed -i '' "s|\"ANAHTAR_KURULUMDA_YAZILACAK\"|\"$PUB\"|" "$SWIFT_FILE"
fi
grep -q "$PUB" "$SWIFT_FILE" && echo "Acik anahtar (k1) uygulamada: $PUB" || { echo "UYARI: acik anahtar $SWIFT_FILE icine yazilamadi: $PUB"; exit 1; }
echo "Sonraki adim: gh workflow run Imza -R $REPO  (ilk .sig dosyasini uretir)"
