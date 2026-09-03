from pybloom_live import BloomFilter

bf = BloomFilter(capacity=1000, error_rate=0.001)

# Add a real txid from your chain to demonstrate matching
my_txid = "acda3a8515736081dd53a5185fe2f220822fd964b937673466015a34f882f265"
bf.add(my_txid)

print("Bloom filter created with capacity=1000, error_rate=0.001")
print(f"Added txid: {my_txid}")
print(f"Filter contains added txid: {my_txid in bf}")

# Demonstrate a false-positive-prone check with an unrelated txid
fake_txid = "0000000000000000000000000000000000000000000000000000000000000"
print(f"Filter contains unrelated txid: {fake_txid in bf}")
