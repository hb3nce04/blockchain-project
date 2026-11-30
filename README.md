# Decentralizált Tulajdon-nyilvántartó Rendszer

Kriptográfiai beadandó feladat.

Peer-to-peer (P2P) elven működő, manipulációbiztos nyílt rendszer, amely digitális eszközök
(pl. ingatlanok, virtuális javak, járművek) tulajdonjogának átruházását követi nyomon biztonságos módon.

## Telepítés és futtatás

Virtuális környezet és függőségek (Windows; Linux/macOS alatt az aktiválás: `source .venv/bin/activate`):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Demonstrációs szcenárió:

```
python main.py
```

Tesztek:

```
python -m pytest
```

## Projektstruktúra

| Fájl | Feladat |
|---|---|
| `wallet.py` | Kulcspár (ed25519), cím képzése, aláírás és ellenőrzés |
| `transaction.py` | Tulajdonjog-átruházó tranzakció létrehozása, aláírása, ellenőrzése |
| `merkle.py` | Merkle-fa, Merkle-gyökér, Merkle-bizonyíték generálása és ellenőrzése |
| `blockchain.py` | Blokk, hash-lánc, Proof-of-Work, lánc-validálás |
| `main.py` | CLI demonstráció |
| `tests/` | Egységtesztek |

## Követelmények

### 1. Digitális aláírás és aszimmetrikus kriptográfia (ECC)

**Cél:** a tulajdonjogok átruházásának és a tranzakciók hitelesítésének biztosítása.

- [ ] Elliptikus görbe kriptográfia (ECC) használata (pl. secp256k1 vagy ed25519 görbe)
- [ ] Minden felhasználó rendelkezik privát és nyilvános kulcspárral; a nyilvános kulcs vagy annak hash-e szolgál címként
- [ ] A tranzakciókat a feladó digitálisan aláírja a privát kulcsával
- [ ] A hálózat többi csomópontja a nyilvános kulcs segítségével ellenőrzi az aláírás érvényességét, mielőtt elfogadná a tranzakciót

### 2. Tranzakció- és blokk-láncolás (hash-lánc)

**Cél:** a tranzakciók történetiségének, időbeliségének és visszamenőleges módosíthatatlanságának garantálása.

- [ ] Kriptográfiai hash-függvény (pl. SHA-256) használata
- [ ] Minden blokk tartalmazza az előző blokk fejlécének hash-értékét (`previous_hash`)
- [ ] Bármely korábbi tranzakció vagy adat módosítása érvényteleníti az utána következő teljes láncot

### 3. Hatékony adatstruktúra (Merkle-fa)

**Cél:** a blokkban lévő tranzakciók integritásának gyors és hatékony ellenőrzése.

- [ ] A blokkban található tranzakciókból Merkle-fa (hash-fa) felépítése
- [ ] A blokkfejlécben csak a Merkle-gyökér (Merkle Root) kerül tárolásra
- [ ] Merkle-bizonyíték (Merkle Proof) generálása és ellenőrzése, amely lehetővé teszi egy adott tranzakció létezésének igazolását a teljes blokk letöltése nélkül

### 4. Konszenzus mechanizmus

**Cél:** a hálózati résztvevők közötti egyetértés biztosítása a főkönyv aktuális állapotáról, centralizált harmadik fél nélkül.

Legalább egy megvalósítása az alábbiak közül:

- [ ] **Proof-of-Work (PoW):** megfelelő bányászati nehézség (difficulty) és nonce mező használata; a blokk hash-ének megadott számú nullával kell kezdődnie
- [ ] *Alternatíva:* Proof-of-Authority (PoA) vagy Raft/PBFT alapú konszenzus modul

## Technikai elvárások

### Forráskód és architektúra

- Tetszőleges programozási nyelv használható (pl. Python, Go, Rust, C++) — ez a megvalósítás **Python**
- Kriptográfiai alapműveletekhez (ECC, SHA-256) elismert standard könyvtárak használhatók — itt: `cryptography` (ed25519) és `hashlib` (SHA-256)

### Demonstrációs szcenárió (CLI)

- [ ] Új kulcspár generálása
- [ ] Új tranzakció létrehozása és aláírása
- [ ] Új blokk bányászata / hozzáadása a lánchoz
- [ ] A lánc érvényességének ellenőrzése (tamper-check)
- [ ] Egy érvénytelen / hamisított tranzakció elutasításának bemutatása
