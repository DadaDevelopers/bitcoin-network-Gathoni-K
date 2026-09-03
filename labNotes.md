# Lab Notes — Assignment 5: Bitcoin Network

## Lab 1: Setting Up a Local Bitcoin Network

- Initialized `bitcoind` in regtest mode, created `devwallet`, mined 101 blocks to a fresh address.
- Confirmed chain state with `getblockchaininfo`.
- No major issues encountered.

## Lab 2: Running Multiple Nodes (Simulated Network)

- Started a second node on a separate datadir and port, connected it to the first with `addnode ... onetry`.
- Verified the connection via `getpeerinfo`.
- **Insight**: this simple two-node setup became important again later (Labs 4 and 9) and turned out to be more fragile across restarts than expected — see Lab 4 notes below.

## Lab 3: Transaction Propagation and the Mempool

**Commands executed**: `sendtoaddress`, `getmempoolinfo`, `getrawmempool`, `generatetoaddress`, `gettransaction`.

**Errors encountered**:
- `sendtoaddress` initially failed with `error code: -6, Fee estimation failed. Fallbackfee is disabled.` This happens on a fresh regtest chain because Core has no fee history yet to estimate from.
  - **Fix**: passed an explicit `fee_rate` parameter (`fee_rate=1`) to bypass automatic fee estimation, rather than restarting the node with `-fallbackfee` enabled.
- Also hit an empty-mempool / empty-address issue caused by the wallet not being loaded in a fresh shell session (`listwallets` returned `[]`). Reloaded with `loadwallet devwallet`.

**Result**: Transaction sent, observed in the mempool via `getrawmempool`, then mined and confirmed with `confirmations: 1` in `gettransaction`.

**Key insight**: RPC wallet state does not persist automatically across terminal sessions/restarts — always verify `listwallets` before assuming a wallet-dependent command will work.

## Lab 4: Compact Block Relay (BIP152)

**Objective**: Observe `sendcmpct`/`cmpctblock` negotiation between two nodes with `-debug=net` enabled.

**Errors encountered** (this was the most time-consuming part of the assignment):
- Second node repeatedly failed to bind to its P2P/RPC ports (`Unable to bind to 127.0.0.1:PORT — Bitcoin Core is probably already running`), even on ports confirmed free via `lsof`.
- Tried multiple port combinations (18445/18446, 18555/18556, 19555/19556) — all failed with the same bind error, despite `lsof` showing them unbound at the time of failure.
- Diagnosed a stale `.lock` file in the second node's datadir from earlier crashed attempts; also discovered the primary node had unexpectedly claimed ports in the 18443–18445 range.
- **Root cause (likely)**: WSL networking behavior around port binding/release timing, rather than a genuine simultaneous conflict.
- **Fix**: rather than continuing to fight inbound binding, started the second node with `-listen=0 -connect=127.0.0.1:18444`, so it made a single outbound connection to node 1 without needing to bind its own P2P listening port. This resolved the issue immediately.

**Result**: Captured live `sendcmpct` messages in both directions (sent and received) on both nodes' debug logs, confirming BIP152 negotiation occurred.

**Key insight**: When a node only needs to act as a peer (not receive inbound connections), `-listen=0 -connect=<peer>` is a more robust setup than dual-listening nodes, especially in networking environments (like WSL) where port binding can behave unpredictably.

## Lab 5: Compact Block Filters (BIP157/158)

- Restarted the primary node with `-blockfilterindex=1` (must be set at startup, cannot be toggled live).
- Verified index sync via `getindexinfo`.
- Queried `getblockfilter` for a specific block hash, returning the Golomb-Rice encoded filter and filter header.
- Skipped the optional SPV client (neutrino/btcd) step — noted as optional in the assignment.

## Lab 6: Merkle Tree Exploration

- Found that the most recently mined blocks mostly contained only the coinbase transaction (1 tx), which isn't enough to demonstrate a pairwise merkle hash.
- Scanned block heights 300–320 with a loop checking `tx | length` to find a block with 2 transactions — found one at height 304 (coinbase + the Lab 3 transaction).
- Wrote `code/merkle_verification.py` implementing double-SHA256 with the required byte-order reversal (Bitcoin internally stores/hashes txids in reverse byte order from their displayed hex form).
- Computed root matched the `merkleroot` field reported by `getblock`, confirming the manual calculation was correct.

**Key insight**: Blocks with a single coinbase transaction have a merkle root equal to the coinbase txid itself — you need a block with at least 2 transactions to demonstrate actual pairwise hashing.

## Lab 7: Bloom Filters (BIP37)

- Disabled network activity (`setnetworkactive false`) per lab instructions, though noted this is largely a formality since Bitcoin Core no longer serves BIP37 filters to peers by default (deprecated for privacy/DoS reasons).
- Built `code/bloom_filter_demo.py` using `pybloom_live`, adding a real txid from the chain and testing membership.
- Result: filter correctly returned `True` for the added txid and `False` for an unrelated txid, demonstrating basic probabilistic matching behavior.
- Re-enabled network activity afterward.

**Discussion (privacy deprecation)**: Bloom filters allow lightweight/SPV clients to ask full nodes for transactions of interest without stating exactly what they want — but the filter itself statistically leaks information about which addresses/transactions the client is watching. This privacy leakage is the reason BIP37 support was disabled by default in modern Bitcoin Core.

## Lab 8: Observing Consensus Rules

- Backed up the real `blk00000.dat` file before making any changes, then created a working copy to corrupt.
- Flipped a single byte in the copy using a small Python script, then swapped it into the live blocks directory.
- **First attempt**: restarting `bitcoind` normally after the swap did **not** produce any validation error — the node started up fine, reporting the same block height as before.
  - **Key insight**: Bitcoin Core does not re-validate already-indexed block data from disk on a normal startup; it trusts the existing chainstate index unless forced to recheck.
- **Second attempt**: restarted with `-reindex`, which forces Core to re-parse and re-validate every raw block file from scratch. This is the correct way to actually trigger detection of file-level corruption.
- Restored the original uncorrupted block file afterward and confirmed the real chain (310 blocks) was intact via `getblockcount`.

**Lesson**: Consensus/data-integrity validation in Bitcoin Core is enforced at specific points (initial sync, `-reindex`, serving blocks to peers) — not as a continuous background integrity check of on-disk data.

## Lab 9: Visualizing Peer Connections

- Queried `getpeerinfo` filtered to `{addr, subver, inbound}` and full `getnetworkinfo`.
- Result: one active inbound peer connection between the two local nodes, `subver: /Satoshi:30.0.0/`, `connections: 1`.
- Confirms the two-node setup from Lab 4 remained connected across the intervening labs.

## Lab 10: Cleanup

- Stopped both nodes via `bitcoin-cli stop` (targeting each node's respective RPC port).
- Verified no `bitcoind` processes remained running.
- Removed temporary datadirs and files only after confirming all lab outputs and scripts were safely captured in `output/` and `code/`.

## Overall Key Takeaways

1. **Wallet and RPC state resets across node restarts** — always re-verify (`listwallets`, `getbalance`) before assuming prior session state persists.
2. **Fresh regtest chains have no fee history**, so fee estimation fails until either blocks accumulate or an explicit fee rate is provided.
3. **Port binding issues in a WSL environment** can appear as false conflicts even when `lsof` shows a port as free — using `-listen=0 -connect=<peer>` sidesteps the problem entirely for a secondary node that only needs to peer with the primary.
4. **Bitcoin Core's consensus validation is not a continuous integrity check** — it happens at specific junctures (sync, reindex, relay), which has real implications for understanding how corruption or invalid data would actually be caught in production.
