#!/usr/bin/env sh
set -eu
base=$(dirname "$(realpath "$0")")
chmod u+x "$base/my-qvault"
exec python3 "$base/MY-QVAULT.pyw"
