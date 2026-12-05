# b2b-auth

Colima authorization server (Python, FastAPI). It keeps the user credentials and issues their tokens,
and issues service tokens with the OAuth 2.0 client credentials grant.

## Local run

    make infra-up      # from the colima folder: database
    ./dev-keys.sh      # once: signing key in keys/ (ignored by git)
    make run           # http://localhost:8083, Swagger UI at /docs

`../infra/.env` provides `AUTH_DB_PASSWORD`, `B2B_BFF_CLIENT_SECRET` and `B2B_OMS_CLIENT_SECRET`
(a `.env` here overrides them). Migrations in `migrations/` run at startup, in the `auth` schema.

## Ask for a token

    set -a; . ../infra/.env; set +a
    curl -s http://localhost:8083/oauth/token \
      -d grant_type=client_credentials -d client_id=b2b-bff -d client_secret=$B2B_BFF_CLIENT_SECRET \
      -d audience=b2b-oms -d scope=orders:read

## Sign a user in

    curl -s http://localhost:8083/users/token -u b2b-bff:$B2B_BFF_CLIENT_SECRET \
      -H 'Content-Type: application/json' -d '{"email":"pepito@demo.test","password":"colima-demo"}'

Only clients with `userLogin` may do it. Five wrong passwords lock the account for 15 minutes.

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
| `AUTH_USER_AUDIENCE` | `b2b-bff` |
| `AUTH_USER_TOKEN_LIFETIME_SECONDS` | `3600` |
| `AUTH_MAX_FAILED_ATTEMPTS`, `AUTH_LOCK_MINUTES` | `5`, `15` |
| `AUTH_DB_HOST`, `DB_PORT`, `AUTH_DB_PASSWORD` | `localhost`, `5432`, required |
| `AUTH_DOCS_ENABLED` | `true`; `false` in production |

## Tests

    make test       # all, fails below 80 % coverage
    make test-u     # unit tests only
    make test-ct    # component tests only (needs Docker)

## Contract

`contracts/auth-token.yaml` and `contracts/auth-login.yaml`. Tests fail when a response does not match it or an endpoint exists on only one side.
