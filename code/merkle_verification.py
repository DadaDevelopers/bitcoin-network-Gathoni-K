import hashlib

def double_sha256(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()

txids = [
    "acda3a8515736081dd53a5185fe2f220822fd964b937673466015a34f882f265",
    "e4a2b86ce72c978b044b6cd1eafc8b57d570ed3d326e59a26e73decf8adbe741"
]

tx_bytes = [bytes.fromhex(t)[::-1] for t in txids]

root = double_sha256(tx_bytes[0] + tx_bytes[1])[::-1].hex()
print("Computed merkle root:", root)
print("Expected merkle root: 546ff34286d8675e1bd474b332c6ffbc13dd75fc04acc18e4a6dc4b9e0917aeb")
