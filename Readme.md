# Assignment 5 — Bitcoin Network

## Overview

This submission covers 10 hands-on labs exploring Bitcoin's network architecture, transaction propagation, and block validation, all performed using Bitcoin Core in regtest mode.

Environment: Bitcoin Core v30.0.0, running on WSL (Ubuntu), regtest network.

## Labs Completed

| Lab | Topic | Output |
|-----|-------|--------|
| 1 | Setting Up a Local Bitcoin Network | `output/lab1.txt` |
| 2 | Running Multiple Nodes (Simulated Network) | `output/lab2.txt` |
| 3 | Transaction Propagation and the Mempool | `output/lab3.txt` |
| 4 | Compact Block Relay (BIP152) | `output/lab4.txt` |
| 5 | Compact Block Filters (BIP157/158) | `output/lab5.txt` |
| 6 | Merkle Tree Exploration | `output/lab6.txt`, `code/merkle_verification.py` |
| 7 | Bloom Filters (BIP37) | `output/lab7.txt`, `code/bloom_filter_demo.py` |
| 8 | Observing Consensus Rules | `output/lab8.txt` |
| 9 | Visualizing Peer Connections | `output/lab9.txt` |
| 10 | Cleanup | — |

## Summary of Key Results

- **Lab 3**: Successfully sent a 5.0 BTC transaction on regtest, observed it enter the mempool unconfirmed, then confirmed it in a mined block (`confirmations: 1`).
- **Lab 4**: Ran two nodes and captured live `sendcmpct` handshake messages exchanged in both directions, confirming BIP152 compact block negotiation between peers.
- **Lab 5**: Queried a BIP158 compact block filter (Golomb-Rice encoded) for a specific block using `-blockfilterindex=1`.
- **Lab 6**: Manually recomputed a block's merkle root in Python from its two real transaction IDs and confirmed it matched the `merkleroot` field reported by `getblock`.
- **Lab 7**: Built a Python Bloom filter demo showing correct positive matching on an added txid and correct negative matching on an unrelated txid.
- **Lab 8**: Corrupted a raw block file byte and observed that Bitcoin Core does *not* re-validate already-indexed block data on a normal restart — rejection only surfaces when a `-reindex` forces full re-parsing of block files. See `lab-notes.md` for the full discussion.
- **Lab 9**: Captured live peer connection data (`getpeerinfo`, `getnetworkinfo`) showing an active inbound peer between the two local nodes.

## Notes

See `lab-notes.md` for detailed observations, errors encountered, and key insights from each lab — including several real-world debugging detours (port binding conflicts, wallet loading issues, fee estimation on a fresh regtest chain) that ended up being instructive in their own right.
