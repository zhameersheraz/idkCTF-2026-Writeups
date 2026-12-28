# Debitum

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** Python 3, mempool.space

## Challenge

> Three accounts on a small Bitcoin forum say they are him. Only one of them is.
>
> The real one says his debt is paid, on chain. He didn't post a transaction ID. He told you when.
>
> Your task: find his transaction. The flag is written inside it.
>
> https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev
>
> Flag format: idk{...}

OSINT, 200 points, 55 solves, author ForeverFlames. No handout: the same Blockhearth forum link as Copycat and It Doesn't Sleep.

![the Debitum challenge dialog](assets/01-challenge.png)

The three accounts are the ones from the forum thread "Is Satoshi back?": `satoshi_nakamuda` (Japan, signature "Pacta sunt servanda."), `nakamuda` (no location) and `S.Nakamuda` (Osaka, JP).

![the thread Is Satoshi back? with the three accounts](assets/03-thread-back.png)

![the members page with the three new accounts](assets/04-members.png)

## What I tried

Read the payment thread and tried mainnet first. The real Satoshi says he only uses the test network now, so I scanned testnet4 blocks for the OP_RETURN.

## Solution

### The payment thread

The forum is the same Blockhearth archive as in the other two challenges (3 boards, 7 threads, 79 posts; the posts are base64 in `data-b` spans and the exact UTC time is in `<time datetime>`).

![the Blockhearth forum home page](assets/02-forum-home.png)

The thread `"I paid". Then prove it.` in General Discussion is where the debt is argued about. utxo_ghost opens it on 22 December 2026 with the line that sets the rules: "all three of you keep saying the debt is paid. when? if it's on chain, the time is on chain too".

![the I paid thread](assets/05-thread-proof.png)

The three claims are all different:

- `S.Nakamuda` (22 Dec, 14:44 UTC): "I paid it this morning, after breakfast. Debitum meum solvi."
- `satoshi_nakamuda` (22 Dec, 17:05 UTC): "It is not paid. Die Natali, mane. Non diutius exspectabo." ("It is not paid. On Christmas Day, in the morning. I will not wait any longer.")
- `nakamuda` (23 Dec, 22:12 UTC): "Debitum solutum est, ante diem IX Kalendas Ianuarias, mane."
- `satoshi_nakamuda` (23 Dec, 22:19 UTC): "Vidi." ("I saw.")
- utxo_ghost (23 Dec, 22:32 UTC): "no txid from any of you. i checked mainnet around then too, nothing there. that settles nothing"

The real one is `nakamuda`, the account that lives near Fujiyoshida and writes the careful Latin. His sentence is the "when": "ante diem IX Kalendas Ianuarias" is the ninth day before the Kalends of January, counting inclusively, so 24 December; "mane" is the morning. The post is timestamped 2026-12-23 22:12:47 UTC, which is 24 December 07:12 in Tokyo, so the payment was that morning in Japan: 24 December 2026, 00:00 to 12:00 JST, which is 2026-12-23 15:00 UTC to 2026-12-24 03:00 UTC.

### Which chain

utxo_ghost checked mainnet around then and found nothing, and another thread says why. In "Testnet4 faucets are all dry?" nakamuda writes: "Mine finally came through. It took two days. I only use the test network now. Real coins are what got me into this."

![thread Testnet4 faucets are all dry?](assets/06-thread-faucets.png)

So the transaction is on Bitcoin testnet4, not mainnet. I still scanned mainnet for the window (blocks 981315 to 981390, 76 blocks, about 121 MB of raw blocks from blockstream.info): the only OP_RETURN containing "idk" was a cross-chain bridge note, `cj9:to:USDT(TRON):TPecWBCavnkUVM4TY3amurmPppzeDxidkM`, where "idk" is just part of a TRON address. Nothing there.

### Finding the transaction

Testnet4 is small, about 200 blocks a day. The first block after 2026-12-23 15:00 UTC is 167917, and the first block after 2026-12-24 03:00 UTC is 168023, so the Tokyo morning is 167917 to 168022. I downloaded the raw blocks 167910 to 168030 from the mempool.space testnet4 API, parsed each block locally and decoded every OP_RETURN scriptPubKey. One output matches.

![the solver output](assets/07-solver.png)

- Block 167994, timestamp 2026-12-23 23:03:20 UTC = 2026-12-24 08:03:20 JST
- txid `b53bed7a3ebc7740272762fc26f06e7996cf3ead24e6a588cbe57e0ec84aec8e`
- vout 0: OP_RETURN, 0 tBTC, data `idk{d3bt_s3ttl3d_0p_r3turn_9f4c}`

The transaction on mempool.space (testnet4):

![mempool.space testnet4 transaction page](assets/08-mempool-tx.png)

One input, `tb1qelmt7nn4z6uyujz3cvwlf06kuu24flq5aeyf09`, 0.00331928 tBTC; two outputs, the OP_RETURN and the change back to the same address, 0.00328103 tBTC; fee 3,825 sats, size 235 bytes, 152.5 vB, weight 610 WU, version 2. The page prints the timestamp in UTC+8 (2026-12-24 07:03:20); in UTC it is 23:03:20 on 23 December, and in Tokyo 08:03:20 on 24 December, the morning nakamuda named.

The flag is the 32-byte OP_RETURN push: `69646b7b643362745f733374746c33645f30705f72337475726e5f396634637d` decodes to `idk{d3bt_s3ttl3d_0p_r3turn_9f4c}`.

### Solver and verification

The flag is written in the transaction output:

Solver: `solve/debitum/solve.py` (attached): it reads the saved forum pages in `solve/debitum/forum/`, prints nakamuda's claim and his "I only use the test network now" line, works out the 24 December morning window, scans the cached testnet4 raw blocks in `solve/debitum/blocks_testnet4/` (167910 to 168030) for an OP_RETURN containing `idk{`, computes the txid from the raw transaction, and cross-checks the result against `solve/debitum/tx.json`. Working notes are in `notes.md`.

## Why it worked

- "He told you when" is the Roman date: ante diem IX Kalendas Ianuarias, mane = 24 December, morning. The post's own timestamp (07:12 JST) pins "morning" to Tokyo time.
- "On chain" does not mean mainnet. The real Satoshi said "I only use the test network now" in the faucet thread, and utxo_ghost's mainnet check came up empty.
- A mainnet false positive: "idk" inside a TRON address in a bridge OP_RETURN. Searching for `idk{` instead of `idk` avoids it.
- Raw block parsing is cheaper than transaction lookups: the 121 testnet4 blocks are under 1 MB in total.
- The OP_RETURN is a plain 32-byte push (`6a 20 ...`), and the flag is exactly 32 bytes.
- A segwit txid must hash version + vin + vout + locktime only. My first parser included the witness and produced the wrong txid; the block's txid list caught it.

## Flag

```
idk{d3bt_s3ttl3d_0p_r3turn_9f4c}
```
