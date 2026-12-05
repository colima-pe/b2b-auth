class OAuthError(Exception):
    """Rejection with a standard OAuth 2.0 error code."""

    def __init__(self, error: str, description: str, status: int = 400):
        super().__init__(description)
        self.error = error
        self.description = description
        self.status = status
