import hashlib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

class Wallet:
    def __init__(self):
        self._private_key = Ed25519PrivateKey.generate()
        self.public_bytes = self._private_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)

    @property
    def address(self) -> str:
        return address_from_pubkey(self.public_bytes)

    def sign(self, data: bytes) -> bytes:
        return self._private_key.sign(data)

def verify_signature(public_bytes: bytes, data: bytes, signature: bytes) -> bool:
    try:
        public_key = Ed25519PublicKey.from_public_bytes(public_bytes)
        public_key.verify(signature, data)
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False

def address_from_pubkey(public_bytes: bytes) -> str:
    return hashlib.sha256(public_bytes).hexdigest()
