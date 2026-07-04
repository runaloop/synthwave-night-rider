#!/usr/bin/env bash
# Build / run helper for the Synthwave Night Rider watch face.
# Usage:
#   ./build.sh key        generate a developer signing key (once)
#   ./build.sh build      compile a .prg for the simulator
#   ./build.sh run        compile and launch in the Connect IQ simulator
#   ./build.sh deploy     release-build and push to the plugged-in watch (MTP;
#                         needs `brew install libmtp`, OpenMTP/AFT closed)
#   ./build.sh package    build a .iq for sideloading onto the watch
set -e

DEVICE=fr970
NAME=SynthwaveNightRider
KEY="$HOME/.garmin_developer_key.der"
CFG="$HOME/Library/Application Support/Garmin/ConnectIQ/current-sdk.cfg"

SDK="$(cat "$CFG" 2>/dev/null)"
if [ -z "$SDK" ] || [ ! -d "$SDK" ]; then
    echo "Connect IQ SDK not found. Install it via the SDK Manager and 'Set as current'."
    echo "Looked in: $CFG"
    exit 1
fi
BIN="$SDK/bin"
cd "$(dirname "$0")"

case "$1" in
  key)
    openssl genrsa -out /tmp/ciq_key.pem 4096
    openssl pkcs8 -topk8 -inform PEM -outform DER -in /tmp/ciq_key.pem -out "$KEY" -nocrypt
    rm -f /tmp/ciq_key.pem
    echo "Developer key written to $KEY"
    ;;
  build)
    "$BIN/monkeyc" -d "$DEVICE" -f monkey.jungle -o "bin/$NAME.prg" -y "$KEY" -w
    echo "Built bin/$NAME.prg"
    ;;
  run)
    "$BIN/monkeyc" -d "$DEVICE" -f monkey.jungle -o "bin/$NAME.prg" -y "$KEY" -w
    "$BIN/connectiq" &
    sleep 3
    "$BIN/monkeydo" "bin/$NAME.prg" "$DEVICE"
    ;;
  deploy)
    "$BIN/monkeyc" -d "$DEVICE" -r -f monkey.jungle -o "bin/$NAME.prg" -y "$KEY" -w
    python3 tools/mtp_push.py "bin/$NAME.prg" "GARMIN/Apps"
    ;;
  package)
    "$BIN/monkeyc" -e -r -f monkey.jungle -o "bin/$NAME.iq" -y "$KEY" -w
    echo "Packaged bin/$NAME.iq (sideload via Garmin Express or copy .prg to GARMIN/APPS)"
    ;;
  *)
    echo "Usage: $0 {key|build|run|deploy|package}"
    exit 1
    ;;
esac
