#!/bin/sh
# Creates the local signing key and a .env with random client secrets, once
set -eu
cd "$(dirname "$0")"
mkdir -p keys
if [ -e keys/b2b-auth.key.pem ]; then
    echo "b2b-auth keys already exist"
else
    (umask 077 && openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out keys/b2b-auth.key.pem 2>/dev/null)
    openssl pkey -in keys/b2b-auth.key.pem -pubout -out keys/b2b-auth.pub.pem
    echo "b2b-auth keys created"
fi
if [ -e .env ]; then
    echo ".env already exists"
else
    (umask 077 && printf 'B2B_BFF_CLIENT_SECRET=%s\nB2B_OMS_CLIENT_SECRET=%s\n' \
        "$(openssl rand -hex 24)" "$(openssl rand -hex 24)" > .env)
    echo ".env created"
fi
