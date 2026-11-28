#!/usr/bin/env bash
# Generate a project-only testing CA and an IP-specific HTTPS certificate.
set -euo pipefail
cd "$(dirname "$0")"
ip=$(python3 -c 'import ipaddress,sys; print(ipaddress.IPv4Address(sys.argv[1]))' "${1:-127.0.0.1}")
umask 077
mkdir -p .local/tls
cd .local/tls
if [[ ! -e ca.crt && ! -e ca.key ]]; then
    openssl req -x509 -newkey rsa:3072 -nodes -days 365 -sha256 \
        -subj '/CN=Kodiaq Intelligence V2 Local Test CA' \
        -addext 'basicConstraints=critical,CA:TRUE,pathlen:0' \
        -addext 'keyUsage=critical,keyCertSign,cRLSign' -keyout ca.key -out ca.crt
fi
openssl req -new -newkey rsa:2048 -nodes -subj "/CN=$ip" -keyout "$ip.key" -out "$ip.csr"
openssl x509 -req -in "$ip.csr" -CA ca.crt -CAkey ca.key -CAcreateserial \
    -days 90 -sha256 -out "$ip.crt" -extfile <(printf '%s\n' \
    "subjectAltName=IP:$ip" 'basicConstraints=critical,CA:FALSE' \
    'keyUsage=critical,digitalSignature,keyEncipherment' 'extendedKeyUsage=serverAuth')
echo "Start HTTPS with ./start.sh --bind $ip --cert .local/tls/$ip.crt --key .local/tls/$ip.key"
