#!/bin/bash
set -eu
umask 077
app=$(dirname "$(realpath "$0")")
ip=${MY_QVAULT_IP:-$(hostname -I | awk '{print $1}')}
state="$HOME/.config/my-qvault/tls-$ip"
mkdir -p "$state"
if [ ! -s "$state/cert.pem" ]; then
 openssl req -x509 -newkey rsa:3072 -nodes -days 365 -subj "/CN=MY-QVAULT" -addext "subjectAltName=IP:$ip" -keyout "$state/key.pem" -out "$state/cert.pem"
fi
openssl x509 -in "$state/cert.pem" -noout -fingerprint -sha256
echo "Open https://$ip:${MY_QVAULT_PORT:-8443} • user admin"
exec python3 "$app/web.py" --listen "$ip" --port "${MY_QVAULT_PORT:-8443}" --workspace "${MY_QVAULT_WORKSPACE:-$HOME/MY-QVAULT-Data}" --cert "$state/cert.pem" --key "$state/key.pem"
