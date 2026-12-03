# Decentralizált Tulajdon-nyilvántartó Rendszer

Kriptográfiai beadandó feladat.

Peer-to-peer (P2P) elven működő, manipulációbiztos nyílt rendszer, amely digitális eszközök
(pl. ingatlanok, virtuális javak, járművek) tulajdonjogának átruházását követi nyomon biztonságos módon.

## Telepítés és futtatás

Követelmény: **Python 3.10 vagy újabb**.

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

Tesztek (az összes):

```
python run_tests.py
```

Egy tesztfájl külön is futtatható, pl.:

```
python tests/merkle_test.py
```

## Projektstruktúra

| Fájl | Feladat |
|---|---|
| `wallet.py` | Kulcspár (ed25519), cím képzése, aláírás és ellenőrzés |
| `transaction.py` | Tulajdonjog-átruházó tranzakció létrehozása, aláírása, ellenőrzése |
| `merkle.py` | Merkle-fa, Merkle-gyökér, Merkle-bizonyíték generálása és ellenőrzése |
| `blockchain.py` | Blokk, hash-lánc, Proof-of-Work, lánc-validálás |
| `main.py` | CLI demonstráció |
| `tests/` | Egységtesztek (pytest, 39 teszt) |

## Követelmények

### 1. Digitális aláírás és aszimmetrikus kriptográfia (ECC)

**Cél:** a tulajdonjogok átruházásának és a tranzakciók hitelesítésének biztosítása.

- [x] Elliptikus görbe kriptográfia (ECC) használata (pl. secp256k1 vagy ed25519 görbe)
- [x] Minden felhasználó rendelkezik privát és nyilvános kulcspárral; a nyilvános kulcs vagy annak hash-e szolgál címként
- [x] A tranzakciókat a feladó digitálisan aláírja a privát kulcsával
- [x] A hálózat többi csomópontja a nyilvános kulcs segítségével ellenőrzi az aláírás érvényességét, mielőtt elfogadná a tranzakciót

### 2. Tranzakció- és blokk-láncolás (hash-lánc)

**Cél:** a tranzakciók történetiségének, időbeliségének és visszamenőleges módosíthatatlanságának garantálása.

- [x] Kriptográfiai hash-függvény (pl. SHA-256) használata
- [x] Minden blokk tartalmazza az előző blokk fejlécének hash-értékét (`previous_hash`)
- [x] Bármely korábbi tranzakció vagy adat módosítása érvényteleníti az utána következő teljes láncot

### 3. Hatékony adatstruktúra (Merkle-fa)

**Cél:** a blokkban lévő tranzakciók integritásának gyors és hatékony ellenőrzése.

- [x] A blokkban található tranzakciókból Merkle-fa (hash-fa) felépítése
- [x] A blokkfejlécben csak a Merkle-gyökér (Merkle Root) kerül tárolásra
- [x] Merkle-bizonyíték (Merkle Proof) generálása és ellenőrzése, amely lehetővé teszi egy adott tranzakció létezésének igazolását a teljes blokk letöltése nélkül

### 4. Konszenzus mechanizmus

**Cél:** a hálózati résztvevők közötti egyetértés biztosítása a főkönyv aktuális állapotáról, centralizált harmadik fél nélkül.

Legalább egy megvalósítása az alábbiak közül:

- [x] **Proof-of-Work (PoW):** megfelelő bányászati nehézség (difficulty) és nonce mező használata; a blokk hash-ének megadott számú nullával kell kezdődnie
- [ ] *Alternatíva:* Proof-of-Authority (PoA) vagy Raft/PBFT alapú konszenzus modul — nem került megvalósításra, a PoW teljesíti a követelményt

## Technikai elvárások

### Forráskód és architektúra

- Tetszőleges programozási nyelv használható (pl. Python, Go, Rust, C++) — ez a megvalósítás **Python**
- Kriptográfiai alapműveletekhez (ECC, SHA-256) elismert standard könyvtárak használhatók — itt: `cryptography` (ed25519) és `hashlib` (SHA-256)

### Demonstrációs szcenárió (CLI)

- [x] Új kulcspár generálása
- [x] Új tranzakció létrehozása és aláírása
- [x] Új blokk bányászata / hozzáadása a lánchoz
- [x] A lánc érvényességének ellenőrzése (tamper-check)
- [x] Egy érvénytelen / hamisított tranzakció elutasításának bemutatása

## Tervezési döntések

- **Kibocsátó (authority):** az eszközöket egy kitüntetett kulcspár bocsátja ki (pl. földhivatal).
  Csak olyan eszközt adhat ki, aminek még nincs tulajdonosa; a tranzakcióit ugyanúgy alá kell írnia.
  Minden további átruházást csak az eszköz aktuális tulajdonosa írhat alá.
- **Cím:** a nyilvános kulcs SHA-256 hash-e (hex).
- **Aláírt tartalom:** a tranzakció összes mezője az aláírás kivételével, determinisztikus JSON-ként (`sort_keys=True`).
- **Merkle-levél:** a tranzakció hash-e (payload + aláírás). Páratlan számú elemnél a pár nélküli elem változatlanul feljebb csúszik a következő szintre.
- **Blokk hash-e:** csak a fejléc hash-e; a tranzakciókat a Merkle-gyökér köti a fejléchez.
- **Genesis:** az első blokk `previous_hash` értéke 64 darab `0`.
- **Lánc-validálás:** az `is_valid()` minden blokkot és tranzakciót újraszámol, és az állapotot nulláról újrajátssza.
- **Replay-védelem:** a lánc eszközönként nyilvántartja a legutóbbi átruházás időbélyegét, és csak ennél újabb tranzakciót fogad el. A régi tranzakció időbélyege az aláírás miatt nem módosítható, így újraküldve elutasításra kerül.
- **Atomicitás:** ha egy blokk bármely tranzakciója érvénytelen, a blokk egyik tranzakciója sem kerül be.

## Ismert korlátok (tudatos egyszerűsítések)

- **Nincs valódi P2P hálózat:** a csomópontok ellenőrzési logikáját az `add_block()` és az `is_valid()` valósítja meg; hálózati kommunikáció, elágazás- (fork) kezelés és leghosszabb-lánc szabály nincs.
- **Fix nehézség:** a difficulty nem igazodik automatikusan a bányászati sebességhez.
- **Kulcsok csak memóriában:** a walletek nem kerülnek mentésre; élesben a privát kulcsot titkosítva kellene tárolni.
