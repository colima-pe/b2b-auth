# b2b-auth

Colima authorization server (Python, FastAPI). For now it issues service tokens with the OAuth 2.0
client credentials grant; user login comes next.

## Local run

    ./dev-keys.sh      # once: signing key in keys/ and client secrets in .env (both ignored by git)
    make run           # http://localhost:8083, Swagger UI at /docs

## Ask for a token

    set -a; . ./.env; set +a
    curl -s http://localhost:8083/oauth/token \
      -d grant_type=client_credentials -d client_id=b2b-bff -d client_secret=$B2B_BFF_CLIENT_SECRET \
      -d audience=b2b-oms -d scope=orders:read

## Clients

`clients.json` lists each service with the audiences and scopes it may ask for. Secrets come from the
environment variable named in `secretEnv`; the service does not start if one is missing.

## Configuration

| Variable | Default |
|---|---|
| `AUTH_PRIVATE_KEY_LOCATION` | `keys/b2b-auth.key.pem` |
| `AUTH_CLIENTS_FILE` | `clients.json` |
| `AUTH_ISSUER` | `b2b-auth` |
| `AUTH_TOKEN_LIFETIME_SECONDS` | `120` (`pim` and `oms` reject longer tokens) |
| `AUTH_DOCS_ENABLED` | `true`; `false` in production |

## Tests

    make test       # all, fails below 80 % coverage
    make test-u     # unit tests only
    make test-ct    # component tests only

## Contract

`contracts/auth-token.yaml`. Tests fail when a response does not match it or an endpoint exists on only one side.
