from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote


@dataclass(frozen=True)
class Settings:
    private_key: Path
    clients_file: Path
    database_url: str
    issuer: str = "b2b-auth"
    # pim and oms reject tokens that live longer than two minutes
    token_lifetime_seconds: int = 120
    user_audience: str = "b2b-bff"
    user_token_lifetime_seconds: int = 3600
    max_failed_attempts: int = 5
    lock_minutes: int = 15
    docs_enabled: bool = True

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "Settings":
        return cls(
            private_key=Path(env.get("AUTH_PRIVATE_KEY_LOCATION", "keys/b2b-auth.key.pem")),
            clients_file=Path(env.get("AUTH_CLIENTS_FILE", "clients.json")),
            database_url=_database_url(env),
            issuer=env.get("AUTH_ISSUER", "b2b-auth"),
            token_lifetime_seconds=int(env.get("AUTH_TOKEN_LIFETIME_SECONDS", "120")),
            user_audience=env.get("AUTH_USER_AUDIENCE", "b2b-bff"),
            user_token_lifetime_seconds=int(env.get("AUTH_USER_TOKEN_LIFETIME_SECONDS", "3600")),
            max_failed_attempts=int(env.get("AUTH_MAX_FAILED_ATTEMPTS", "5")),
            lock_minutes=int(env.get("AUTH_LOCK_MINUTES", "15")),
            docs_enabled=env.get("AUTH_DOCS_ENABLED", "true").lower() == "true",
        )


# The auth user owns the schema of the same name, which PostgreSQL searches first
def _database_url(env: Mapping[str, str]) -> str:
    password = quote(env["AUTH_DB_PASSWORD"], safe="")
    host = env.get("AUTH_DB_HOST", "localhost")
    port = env.get("DB_PORT", "5432")
    return f"postgresql://auth:{password}@{host}:{port}/colima"
