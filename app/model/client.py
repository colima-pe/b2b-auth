from dataclasses import dataclass


@dataclass(frozen=True)
class Client:
    id: str
    secret: str
    # Scopes allowed for each audience
    grants: dict[str, frozenset[str]]
    # Whether it may sign users in with their password
    user_login: bool = False
