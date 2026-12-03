import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transaction import Transaction
from wallet import Wallet

def make_tx(sender: Wallet, recipient: Wallet) -> Transaction:
    return Transaction("property-001", sender.address, recipient.address, sender.public_bytes)

def test_signed_transaction_is_valid():
    alice, bob = Wallet(), Wallet()
    tx = make_tx(alice, bob)
    tx.sign(alice)
    assert tx.is_valid()

def test_unsigned_transaction_is_invalid():
    alice, bob = Wallet(), Wallet()
    assert not make_tx(alice, bob).is_valid()

def test_tampered_recipient_is_invalid():
    alice, bob, carol = Wallet(), Wallet(), Wallet()
    tx = make_tx(alice, bob)
    tx.sign(alice)
    tx.recipient = carol.address
    assert not tx.is_valid()

def test_signed_by_someone_else_is_invalid():
    alice, bob, carol = Wallet(), Wallet(), Wallet()
    tx = make_tx(alice, bob)
    tx.sign(carol)
    assert not tx.is_valid()

def test_foreign_pubkey_next_to_sender_address_is_invalid():
    alice, bob, carol = Wallet(), Wallet(), Wallet()
    tx = Transaction("property-001", alice.address, bob.address, carol.public_bytes)
    tx.sign(carol)
    assert not tx.is_valid()

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
