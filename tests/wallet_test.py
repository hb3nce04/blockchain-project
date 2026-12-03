import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wallet import Wallet, verify_signature, address_from_pubkey

DATA = b"hello"

def test_valid_signature_accepted():
    w = Wallet()
    assert verify_signature(w.public_bytes, DATA, w.sign(DATA))

def test_tampered_data_rejected():
    w = Wallet()
    assert not verify_signature(w.public_bytes, b"hellO", w.sign(DATA))

def test_other_key_rejected():
    assert not verify_signature(Wallet().public_bytes, DATA, Wallet().sign(DATA))

def test_invalid_public_key_rejected():
    assert not verify_signature(b"random", DATA, Wallet().sign(DATA))

def test_address_is_pubkey_hash():
    w = Wallet()
    assert address_from_pubkey(w.public_bytes) == w.address
    assert len(w.address) == 64

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
