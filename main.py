import time

from blockchain import Blockchain
from merkle import merkle_proof, verify_proof
from transaction import Transaction
from wallet import Wallet

def section(title: str) -> None:
    print(f"\n=== {title} ===")

def short(value: str) -> str:
    return value[:16] + "..."

def signed_transaction(asset_id: str, sender: Wallet, recipient: Wallet) -> Transaction:
    transaction = Transaction(asset_id, sender.address, recipient.address, sender.public_bytes)
    transaction.sign(sender)
    return transaction

def try_add(chain: Blockchain, transaction: Transaction, description: str) -> None:
    print(f"{description}")
    try:
        block = chain.add_block([transaction])
        print(f"  ELFOGADVA (blokk hash: {short(block.hash())})")
    except ValueError as error:
        print(f"  ELUTASÍTVA: {error}")

def main() -> None:
    section("Kulcspárok generálása")
    authority, alice, bob, carol = Wallet(), Wallet(), Wallet(), Wallet()
    entities = ("Authority", authority), ("Alice", alice), ("Bob", bob), ("Carol", carol)
    for name, wallet in entities:
        print(f"{name:<10} cím: {short(wallet.address)} kulcs: {short(wallet.public_bytes.hex())}")
    names = {wallet.address: name for name, wallet in entities}

    section("Kibocsátás")
    chain = Blockchain(authority.address)
    issuance = [
        signed_transaction("property-001", authority, alice),
        signed_transaction("property-002", authority, alice),
        signed_transaction("car-001", authority, bob),
        signed_transaction("car-002", authority, carol)
    ]
    start = time.time()
    block = chain.add_block(issuance)
    print(f"Blokk #{len(chain.chain) - 1} kibányászva ({time.time() - start:.2f} mp)")
    print(f"  nonce:         {block.nonce}")
    print(f"  hash:          {block.hash()}")
    print(f"  previous_hash: {short(block.previous_hash)}")
    print(f"  merkle_root:   {short(block.merkle_root)}")
    for transaction in issuance:
        print(f"  {transaction.asset_id:<13} -> {names[chain.owner_of(transaction.asset_id)]}")

    section("Átruházás")
    transfer = signed_transaction("property-001", alice, bob)
    print(f"Alice aláírja: property-001 -> Bob (aláírás: {short(transfer.signature.hex())})")
    start = time.time()
    block = chain.add_block([transfer])
    print(f"Blokk #{len(chain.chain) - 1} kibányászva ({time.time() - start:.2f} mp)")
    print(f"  nonce:         {block.nonce}")
    print(f"  hash:          {block.hash()}")
    print(f"  previous_hash: {short(block.previous_hash)}")
    print(f"  property-001 új tulajdonosa: {names[chain.owner_of('property-001')]}")

    section("Lánc ellenőrzése")
    print(f"Blokkok száma: {len(chain.chain)}")
    print(f"is_valid(): {chain.is_valid()}")

    section("Hamisított tranzakciók")
    forged = Transaction("property-002", alice.address, carol.address, alice.public_bytes)
    forged.sign(carol)
    try_add(chain, forged, "a) Carol aláírja Alice nevében: property-002 -> Carol")

    double_spend = signed_transaction("property-001", alice, carol)
    try_add(chain, double_spend, "b) Alice újra eladja a property-001-et Carolnak (double spend)")

    tampered = signed_transaction("car-001", bob, alice)
    tampered.recipient = carol.address
    try_add(chain, tampered, "c) Bob aláírja: car-001 -> Alice, utána átírják Carolra")

    give_back = signed_transaction("property-001", bob, alice)
    try_add(chain, give_back, "d) Bob visszaadja a property-001-et Alice-nak (szabályos)")
    try_add(chain, transfer, "   ...majd valaki újra beküldi a régi Alice -> Bob tranzakciót (replay)")

    print(f"\nA hamis tranzakciók nem kerültek be: {len(chain.chain)} blokk, is_valid(): {chain.is_valid()}")

    section("Merkle-fa")
    first_block = chain.chain[0]
    leaves = [transaction.hash() for transaction in first_block.transactions]
    index = 2
    proof = merkle_proof(leaves, index)
    print(f"Bizonyítandó: {first_block.transactions[index].asset_id} (levél: {short(leaves[index])})")
    print(f"Merkle-gyökér a fejlécből: {short(first_block.merkle_root)}")
    print(f"Bizonyíték ({len(proof)} hash a {len(leaves)} tranzakció helyett):")
    for sibling, side in proof:
        print(f"  {short(sibling)} ({side})")
    print(f"verify_proof(car-001):     {verify_proof(leaves[index], proof, first_block.merkle_root)}")
    fake = signed_transaction("car-001", authority, carol).hash()
    print(f"verify_proof(hamis tranzakció):    {verify_proof(fake, proof, first_block.merkle_root)}")

    section("Tamper-check")
    print(f"Módosítás előtt is_valid(): {chain.is_valid()}")
    victim = chain.chain[0].transactions[0]
    print(f"Hamisítás: az 1. blokkban a {victim.asset_id} címzettje Alice helyett Carol lesz")
    victim.recipient = carol.address
    print(f"Módosítás után is_valid():  {chain.is_valid()}")

if __name__ == "__main__":
    main()
