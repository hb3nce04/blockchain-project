import hashlib

def sha256(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()

def _next_level(level: list[str]) -> list[str]:
    if len(level) % 2 == 1:
        level = level + [level[-1]]
    return [sha256(level[i] + level[i + 1]) for i in range(0, len(level), 2)]

def merkle_root(leaves: list[str]) -> str:
    if not leaves:
        raise ValueError("There are no leaves.")
    level = leaves
    while len(level) > 1:
        level = _next_level(level)
    return level[0]

def merkle_proof(leaves: list[str], index: int) -> list[tuple[str, str]]:
    proof = []
    level = leaves
    while len(level) > 1:
        if len(level) % 2 == 1:
            level = level + [level[-1]]
        if index % 2 == 0:
            proof.append((level[index + 1], "right"))
        else:
            proof.append((level[index - 1], "left"))
        level = _next_level(level)
        index //= 2
    return proof

def verify_proof(leaf: str, proof: list[tuple[str, str]], root: str) -> bool:
    current = leaf
    for sibling, side in proof:
        current = sha256(sibling + current) if side == "left" else sha256(current + sibling)
    return current == root
