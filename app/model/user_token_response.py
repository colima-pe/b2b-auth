from uuid import UUID

from pydantic import BaseModel


class UserTokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    subject: UUID
