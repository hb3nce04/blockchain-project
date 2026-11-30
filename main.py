from blockchain import Blockchain
from transaction import Transaction
from wallet import Wallet

def section(title: str) -> None:
    print(f"\n=== {title} ===")

def short(value: str) -> str:
    return value[:16] + "..."

def signed_transaction(asset_id: str, sender: Wallet, recipient: Wallet) -> Transaction:
    pass

def try_add(chain: Blockchain, transaction: Transaction, description: str) -> None:
    pass

def main() -> None:
    section("Kulcspárok generálása")
    authority, alice, bob, carol = Wallet(), Wallet(), Wallet(), Wallet()
    entities = ("Authority", authority), ("Alice", alice), ("Bob", bob), ("Carol", carol)
    for name, wallet in entities:
        print(f"{name:<10} cím: {short(wallet.address)} pubkey: {short(wallet.public_bytes.hex())}")

    section("Kibocsátás")

    section("Átruházás")

    section("Lánc ellenőrzése")

    section("Hamisított tranzakciók")

    section("Merkle-fa")

    section("Tamper-check")

if __name__ == "__main__":
    main()
