import base64
import hashlib
import json
from pathlib import Path

import jwt
from cryptography.hazmat.primitives.serialization import load_pem_private_key


class SigningKey:
    """RSA key that signs the tokens; only its public part leaves the service."""

    def __init__(self, file: Path):
        self._private = load_pem_private_key(file.read_bytes(), password=None)
        public = jwt.algorithms.RSAAlgorithm.to_jwk(self._private.public_key(), as_dict=True)
        self.kid = _thumbprint(public)
        self.public_jwk = {"kty": "RSA", "kid": self.kid, "use": "sig", "alg": "RS256",
                           "n": public["n"], "e": public["e"]}

    def sign(self, claims: dict) -> str:
        return jwt.encode(claims, self._private, algorithm="RS256", headers={"kid": self.kid})


# Standard key id (RFC 7638), stable for the same key
def _thumbprint(jwk: dict) -> str:
    required = json.dumps({name: jwk[name] for name in ("e", "kty", "n")}, separators=(",", ":"), sort_keys=True)
    return base64.urlsafe_b64encode(hashlib.sha256(required.encode()).digest()).rstrip(b"=").decode()
