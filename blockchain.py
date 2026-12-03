import hashlib
import json
import time

from merkle import merkle_root
from transaction import Transaction

DEFAULT_DIFFICULTY = 4
GENESIS_PREVIOUS_HASH = "0" * 64

class Block:
    def __init__(self, transactions: list[Transaction], previous_hash: str, difficulty: int):
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.difficulty = difficulty
        self.timestamp = time.time()
        self.nonce = 0
        self.merkle_root = merkle_root([tx.hash() for tx in transactions])

    def header(self) -> bytes:
        data = {
            "previous_hash": self.previous_hash,
            "merkle_root": self.merkle_root,
            "timestamp": self.timestamp,
            "difficulty": self.difficulty,
            "nonce": self.nonce,
        }
        return json.dumps(data, sort_keys=True).encode()

    def hash(self) -> str:
        return hashlib.sha256(self.header()).hexdigest()

    def mine(self) -> None:
        while not self.hash().startswith("0" * self.difficulty):
            self.nonce += 1

class Blockchain:
    def __init__(self, authority_address: str, difficulty: int = DEFAULT_DIFFICULTY):
        self.authority_address = authority_address
        self.difficulty = difficulty
        self.chain: list[Block] = []
        self.owners: dict[str, str] = {}
        self.last_timestamps: dict[str, float] = {}

    def owner_of(self, asset_id: str) -> str | None:
        return self.owners.get(asset_id)

    def _apply(self, owners: dict[str, str], last_timestamps: dict[str, float], transaction: Transaction) -> None:
        if not transaction.is_valid():
            raise ValueError(f"Invalid signature: {transaction.asset_id}")
        last_timestamp = last_timestamps.get(transaction.asset_id)
        if last_timestamp is not None and transaction.timestamp <= last_timestamp:
            raise ValueError(f"Outdated transaction (replay): {transaction.asset_id}")
        current_owner = owners.get(transaction.asset_id)
        is_issuance = current_owner is None and transaction.sender == self.authority_address
        if not is_issuance and current_owner != transaction.sender:
            raise ValueError(f"Sender is not the owner of: {transaction.asset_id}")
        owners[transaction.asset_id] = transaction.recipient
        last_timestamps[transaction.asset_id] = transaction.timestamp

    def add_block(self, transactions: list[Transaction]) -> Block:
        new_owners = dict(self.owners)
        new_timestamps = dict(self.last_timestamps)
        for transaction in transactions:
            self._apply(new_owners, new_timestamps, transaction)

        if self.chain:
            previous_hash = self.chain[-1].hash()
        else:
            previous_hash = GENESIS_PREVIOUS_HASH
        block = Block(transactions, previous_hash, self.difficulty)
        block.mine()

        self.chain.append(block)
        self.owners = new_owners
        self.last_timestamps = new_timestamps
        return block

    def is_valid(self) -> bool:
        owners: dict[str, str] = {}
        last_timestamps: dict[str, float] = {}
        previous_hash = GENESIS_PREVIOUS_HASH
        for block in self.chain:
            if block.previous_hash != previous_hash:
                return False
            if block.merkle_root != merkle_root([transaction.hash() for transaction in block.transactions]):
                return False
            if not block.hash().startswith("0" * self.difficulty):
                return False
            try:
                for transaction in block.transactions:
                    self._apply(owners, last_timestamps, transaction)
            except ValueError:
                return False
            previous_hash = block.hash()
        return True
