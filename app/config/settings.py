from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    private_key: Path
    clients_file: Path
    issuer: str = "b2b-auth"
    # pim and oms reject tokens that live longer than two minutes
    token_lifetime_seconds: int = 120
    docs_enabled: bool = True

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "Settings":
        return cls(
            private_key=Path(env.get("AUTH_PRIVATE_KEY_LOCATION", "keys/b2b-auth.key.pem")),
            clients_file=Path(env.get("AUTH_CLIENTS_FILE", "clients.json")),
            issuer=env.get("AUTH_ISSUER", "b2b-auth"),
            token_lifetime_seconds=int(env.get("AUTH_TOKEN_LIFETIME_SECONDS", "120")),
            docs_enabled=env.get("AUTH_DOCS_ENABLED", "true").lower() == "true",
        )
