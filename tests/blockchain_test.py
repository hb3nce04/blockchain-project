import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blockchain import Blockchain
from merkle import merkle_root
from transaction import Transaction
from wallet import Wallet

TEST_DIFFICULTY = 2

def signed_tx(asset_id: str, sender: Wallet, recipient: Wallet) -> Transaction:
    tx = Transaction(asset_id, sender.address, recipient.address, sender.public_bytes)
    tx.sign(sender)
    return tx

@pytest.fixture
def setup():
    authority, alice, bob, carol = Wallet(), Wallet(), Wallet(), Wallet()
    chain = Blockchain(authority.address, difficulty=TEST_DIFFICULTY)
    chain.add_block([signed_tx("property-001", authority, alice)])
    chain.add_block([signed_tx("property-001", alice, bob)])
    return chain, authority, alice, bob, carol


def test_issuance_sets_owner():
    authority, alice = Wallet(), Wallet()
    chain = Blockchain(authority.address, difficulty=TEST_DIFFICULTY)
    chain.add_block([signed_tx("property-001", authority, alice)])
    assert chain.owner_of("property-001") == alice.address


def test_unknown_asset_has_no_owner(setup):
    chain, *_ = setup
    assert chain.owner_of("empty") is None

def test_transfer_changes_owner(setup):
    chain, authority, alice, bob, carol = setup
    assert chain.owner_of("property-001") == bob.address

def test_first_block_previous_hash_is_zeros(setup):
    chain, *_ = setup
    assert chain.chain[0].previous_hash == "0" * 64

def test_blocks_are_linked(setup):
    chain, *_ = setup
    assert chain.chain[1].previous_hash == chain.chain[0].hash()

def test_blocks_are_mined(setup):
    chain, *_ = setup
    for block in chain.chain:
        assert block.hash().startswith("0" * TEST_DIFFICULTY)

def test_valid_chain(setup):
    chain, *_ = setup
    assert chain.is_valid()

def test_double_spend_rejected(setup):
    chain, authority, alice, bob, carol = setup
    with pytest.raises(ValueError):
        chain.add_block([signed_tx("property-001", alice, carol)])
    assert chain.owner_of("property-001") == bob.address
    assert len(chain.chain) == 2

def test_reissuance_rejected(setup):
    chain, authority, alice, bob, carol = setup
    with pytest.raises(ValueError):
        chain.add_block([signed_tx("property-001", authority, carol)])

def test_non_authority_cannot_issue():
    authority, carol = Wallet(), Wallet()
    chain = Blockchain(authority.address, difficulty=TEST_DIFFICULTY)
    with pytest.raises(ValueError):
        chain.add_block([signed_tx("property-999", carol, carol)])

def test_forged_transaction_rejected(setup):
    chain, authority, alice, bob, carol = setup
    tx = signed_tx("property-001", bob, carol)
    tx.recipient = alice.address
    with pytest.raises(ValueError):
        chain.add_block([tx])

def test_invalid_block_is_atomic(setup):
    chain, authority, alice, bob, carol = setup
    with pytest.raises(ValueError):
        chain.add_block([
            signed_tx("property-002", authority, carol),
            signed_tx("property-001", alice, carol),
        ])
    assert chain.owner_of("property-002") is None
    assert len(chain.chain) == 2

def test_tampered_transaction_detected(setup):
    chain, authority, alice, bob, carol = setup
    chain.chain[0].transactions[0].recipient = carol.address
    assert not chain.is_valid()

def test_tampered_and_remined_block_detected(setup):
    chain, authority, alice, bob, carol = setup
    block = chain.chain[0]
    block.transactions[0] = signed_tx("property-001", authority, carol)
    block.merkle_root = merkle_root([tx.hash() for tx in block.transactions])
    block.nonce = 0
    block.mine()
    assert not chain.is_valid()

def test_removed_block_detected(setup):
    chain, *_ = setup
    del chain.chain[0]
    assert not chain.is_valid()

def test_lowered_difficulty_detected(setup):
    chain, authority, alice, bob, carol = setup
    block = chain.chain[-1]
    block.transactions[0] = signed_tx("property-001", alice, carol)
    block.merkle_root = merkle_root([tx.hash() for tx in block.transactions])
    block.difficulty = 0
    assert not chain.is_valid()

def test_replay_rejected(setup):
    chain, authority, alice, bob, carol = setup
    old_transfer = chain.chain[1].transactions[0]
    chain.add_block([signed_tx("property-001", bob, alice)])
    with pytest.raises(ValueError):
        chain.add_block([old_transfer])
    assert chain.owner_of("property-001") == alice.address
    assert len(chain.chain) == 3

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
