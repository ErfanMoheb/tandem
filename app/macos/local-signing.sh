#!/bin/bash
# Make a signature for the Tandem you build on this Mac, so that macOS keeps its permissions
# (microphone, accessibility, screen) when you build it again. Run once; build.sh finds it.
#
#   app/macos/local-signing.sh            # make it (does nothing when there is one)
#   app/macos/local-signing.sh --remove   # take it away again
#
# It is a self-signed certificate in a keychain of its own (tandem-signing), good for signing on
# this Mac only: other Macs don't trust it, and nothing is added to what this Mac trusts. Its key
# never leaves the Mac. Whoever can read your files could sign with it, and an app signed as Tandem
# gets Tandem's permissions; without it (ad-hoc signing) you give them again after every build.
# Not needed with a "Developer ID Application" certificate.
set -euo pipefail
umask 077
NAME="Tandem Local Signing"
KEYCHAIN="${TANDEM_SIGNING_KEYCHAIN:-$HOME/Library/Keychains/tandem-signing.keychain-db}"
SECRET="${TANDEM_SIGNING_SECRET:-$HOME/.config/tandem/signing-password}"

if [ "${1:-}" = --remove ]; then
  security delete-keychain "$KEYCHAIN" 2>/dev/null || true
  rm -f "$SECRET"
  echo "the local signature is gone; the next build is signed ad hoc"
  exit 0
fi
if [ -f "$KEYCHAIN" ] && [ -s "$SECRET" ]; then echo "there is a local signature already"; exit 0; fi

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$(dirname "$SECRET")"
security delete-keychain "$KEYCHAIN" 2>/dev/null || true  # half made
PASS="$(/usr/bin/openssl rand -hex 24)"
cat > "$WORK/cert.conf" <<CONF
[req]
distinguished_name = name
x509_extensions = ext
prompt = no
[name]
CN = $NAME
[ext]
basicConstraints = critical, CA:false
keyUsage = critical, digitalSignature
extendedKeyUsage = critical, codeSigning
CONF
/usr/bin/openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -config "$WORK/cert.conf" \
  -keyout "$WORK/key.pem" -out "$WORK/cert.pem" 2> "$WORK/log" || { cat "$WORK/log"; exit 1; }
printf '%s' "$PASS" > "$WORK/pass"
/usr/bin/openssl pkcs12 -export -inkey "$WORK/key.pem" -in "$WORK/cert.pem" -name "$NAME" \
  -out "$WORK/id.p12" -passout "file:$WORK/pass"
security create-keychain -p "$PASS" "$KEYCHAIN"
security set-keychain-settings "$KEYCHAIN"  # no locking by the clock
security unlock-keychain -p "$PASS" "$KEYCHAIN"
security import "$WORK/id.p12" -k "$KEYCHAIN" -P "$PASS" -T /usr/bin/codesign > /dev/null
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$PASS" "$KEYCHAIN" > /dev/null 2>&1
printf '%s\n' "$PASS" > "$SECRET"
echo "made a signature for this Mac: from now on Tandem keeps its permissions when it is built again"
