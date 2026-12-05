import json
from collections.abc import Mapping
from pathlib import Path

from app.model.client import Client


class ClientRepository:
    """Registered services: permissions come from a file, secrets from the environment."""

    def __init__(self, file: Path, env: Mapping[str, str]):
        self._clients = {}
        for entry in json.loads(file.read_text())["clients"]:
            secret = env.get(entry["secretEnv"])
            if not secret:
                raise ValueError(f"Missing environment variable {entry['secretEnv']}")
            grants = {audience: frozenset(scopes) for audience, scopes in entry["grants"].items()}
            self._clients[entry["id"]] = Client(entry["id"], secret, grants, entry.get("userLogin", False))

    def find(self, client_id: str) -> Client | None:
        return self._clients.get(client_id)
