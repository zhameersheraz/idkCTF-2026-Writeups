# Debitum - osint, 200 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026 (26-28 Dec 2026), played as zham (0xZen).
- Challenge: **Debitum**, 200 points, author **ForeverFlames**, 55 solves at capture. Category: `osint`.
- No handout. Dialog text (verbatim):

      Three accounts on a small Bitcoin forum say they are him. Only one of them is.

      The real one says his debt is paid, on chain. He didn't post a transaction ID. He
      told you when.

      Your task: find his transaction. The flag is written inside it.

      https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev

      Flag format: idk{...}

- Dialog screenshot: `writeups/debitum/assets/raw/dialog-raw.png`.
- Mode: GUIDED. Public chain data read only; nothing submitted.

## The forum (same Blockhearth as Copycat / It Doesn't Sleep)

- "I paid". Then prove it." (General Discussion, utxo_ghost, 22 Dec 2026):
  - utxo_ghost: "all three of you keep saying the debt is paid. when? if it's on chain, the time is on
    chain too"
  - S.Nakamuda 2026-12-22 14:44:10 UTC: "I paid it this morning, after breakfast. Debitum meum solvi."
  - satoshi_nakamuda 2026-12-22 17:05:36 UTC: "It is not paid. Die Natali, mane. Non diutius exspectabo."
  - kettle_miner: "Christmas morning deadline. Very festive."
  - nakamuda 2026-12-23 22:12:47 UTC: "Debitum solutum est, ante diem IX Kalendas Ianuarias, mane."
  - satoshi_nakamuda 2026-12-23 22:19:20 UTC: "Vidi."
  - utxo_ghost: "no txid from any of you. i checked mainnet around then too, nothing there. that
    settles nothing"
- The real one is **nakamuda** (lives near Fujiyoshida; careful Latin; Roman date). "ante diem IX
  Kalendas Ianuarias" = 9th day before the Kalends of January (inclusive) = **24 December**; "mane" =
  morning. Posted 2026-12-23 22:12:47 UTC = **2026-12-24 07:12 JST** -> the payment was that Tokyo
  morning: 2026-12-24 00:00-12:00 JST = **2026-12-23 15:00 UTC .. 2026-12-24 03:00 UTC**.
- Chain: nakamuda in "Testnet4 faucets are all dry?" (2026-12-11 14:20:11 UTC): "Mine finally came
  through. It took two days. I only use the test network now. Real coins are what got me into this."
  -> **Bitcoin testnet4**. utxo_ghost checked mainnet and found nothing.

## Mainnet check (negative)

- Scanned mainnet blocks 981315..981390 (2026-12-23 15:05 UTC .. 2026-12-24 ~04:00 UTC, 76 blocks,
  ~121 MB raw from blockstream.info, cached in `out/blocks/`). One OP_RETURN containing "idk":
  block 981351, `cj9:to:USDT(TRON):TPecWBCavnkUVM4TY3amurmPppzeDxidkM` (a bridge note, "idk" inside a
  TRON address) - false positive. No `idk{` on mainnet in the window.

## Testnet4 scan (found)

- mempool.space testnet4 API: tip 168863 at 2026-12-28 06:32 UTC. Height search:
  - 167917 = 2026-12-23 15:15:54 UTC (first block >= 15:00 UTC)
  - 167980 = 2026-12-23 22:22:17 UTC (near the post)
  - 168023 = 2026-12-24 03:03:44 UTC (first block >= 03:00 UTC)
- Scanned testnet4 blocks 167910..168030 (121 blocks, 845 KB raw, cached in `out/blocks_testnet4/`)
  for OP_RETURN containing `idk{`. One match:
  - **block 167994**, 2026-12-23 23:03:20 UTC = **2026-12-24 08:03:20 JST**
  - txid **b53bed7a3ebc7740272762fc26f06e7996cf3ead24e6a588cbe57e0ec84aec8e**, vout 0, value 0
  - OP_RETURN script `6a20 69646b7b643362745f733374746c33645f30705f72337475726e5f396634637d`
  - data `idk{d3bt_s3ttl3d_0p_r3turn_9f4c}`
- First pass had a segwit-txid bug (the witness was included in the preimage, giving eb064b73...);
  fixed by hashing version + vin + vout + locktime only (txid in the block's txid list is b53bed7a...).
- Tx details (mempool.space testnet4): 1 input tb1qelmt7nn4z6uyujz3cvwlf06kuu24flq5aeyf09
  0.00331928 tBTC; outputs: OP_RETURN 0 + change tb1qelmt... 0.00328103 tBTC; fee 3,825 sats; size
  235 B; vsize 152.5 vB; weight 610 WU; version 2; locktime 0; "Confirmed after 1 hour"; 876
  confirmations at capture. Page clock UTC+8: timestamp shows 2026-12-24 07:03:20 (= 08:03:20 JST).

## Answer

`idk{d3bt_s3ttl3d_0p_r3turn_9f4c}` - player to submit. Solver `solve/debitum/solve.py` reads
`solve/debitum/{forum/,blocks_testnet4/,tx.json}`.
