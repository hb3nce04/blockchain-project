import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from merkle import merkle_root, merkle_proof, verify_proof, sha256

def leaves(n: int) -> list[str]:
    return [sha256(f"tx{i}") for i in range(n)]

def test_single_leaf_root_is_the_leaf():
    l = leaves(1)
    assert merkle_root(l) == l[0]

def test_two_leaves_root():
    a, b = leaves(2)
    assert merkle_root([a, b]) == sha256(a + b)

def test_odd_count_promotes_last():
    a, b, c = leaves(3)
    assert merkle_root([a, b, c]) == sha256(sha256(a + b) + c)

def test_duplicated_last_leaf_changes_root():
    a, b, c = leaves(3)
    assert merkle_root([a, b, c]) != merkle_root([a, b, c, c])

def test_changed_leaf_changes_root():
    l = leaves(4)
    tampered = l.copy()
    tampered[2] = sha256("hamis")
    assert merkle_root(l) != merkle_root(tampered)

@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 8])
def test_proof_valid_for_every_leaf(n):
    l = leaves(n)
    root = merkle_root(l)
    for i in range(n):
        assert verify_proof(l[i], merkle_proof(l, i), root)

def test_proof_rejects_foreign_leaf():
    l = leaves(5)
    assert not verify_proof(sha256("hamis"), merkle_proof(l, 2), merkle_root(l))

def test_proof_length_is_logarithmic():
    l = leaves(8)
    assert len(merkle_proof(l, 0)) == 3

def test_empty_raises():
    with pytest.raises(ValueError):
        merkle_root([])

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
