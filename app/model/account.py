from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class Account:
    id: UUID
    password_hash: str
    active: bool
    locked_until: datetime | None
