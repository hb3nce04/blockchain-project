import hashlib
import json
import time

from wallet import Wallet, address_from_pubkey, verify_signature

class Transaction:
    def __init__(self, asset_id: str, sender: str, recipient: str, sender_pubkey: bytes):
        self.asset_id = asset_id
        self.sender = sender
        self.recipient = recipient
        self.sender_pubkey = sender_pubkey
        self.timestamp = time.time()
        self.signature = None

    def payload(self) -> bytes:
        data = {
            "asset_id": self.asset_id,
            "sender": self.sender,
            "recipient": self.recipient,
            "sender_pubkey": self.sender_pubkey.hex(),
            "timestamp": self.timestamp,
        }
        return json.dumps(data, sort_keys=True).encode()

    def sign(self, wallet: Wallet) -> None:
        self.signature = wallet.sign(self.payload())

    def is_valid(self) -> bool:
        if self.signature is None:
            return False
        if address_from_pubkey(self.sender_pubkey) != self.sender:
            return False
        return verify_signature(self.sender_pubkey, self.payload(), self.signature)

    def hash(self) -> str:
        signature = self.signature if self.signature else b""
        data = self.payload() + signature
        return hashlib.sha256(data).hexdigest()
