# Stonkfish - crypto, 400 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026.
- Challenge: **Stonkfish**, crypto, 400 points, 71 solves, author Qu1ck5h0t.
- Handout: single page `https://qu1ck5h0t.xyz/stonkfish.html` (7,933,836 bytes), self-contained.
- Description: "Tuff mango phonk sigma edit 🔥🔥💀🍇🪨".
- Flag recovered locally: `idk{1_h0p3_y0u_3nj0y3d_my_f1n4l_f1shy_ch4l1}` (44 chars).

## Page contents

- `SFG_B64`: 100 SFG2 chess broadcasts, 14,186 bytes decoded.
- `STONKFISH_SRC_B64`: 43,376-byte C chess engine, 1,341 lines.
- `FLAG_IV_B64`: 12 bytes, `b90dfaa3a03c4c23acf96176`.
- `FLAG_CT_B64`: 60 bytes (44 ciphertext + 16 GCM tag).
- `btnDecrypt` expects exactly 32 hex chars (`/^[0-9a-f]{32}$/`), uses them as 16 raw AES-128-GCM key bytes, decrypts with the IV, and shows the flag if the tag checks out.
- Page also embeds a large audio track and a victory sound effect; those are irrelevant.

## SFG2 data

- Magic `SFG2`, `numGames` u16 LE = 100.
- Per game: flags (bit0 sfSide, bits1-2 result), oppLen, oppName, plyCount u16, then plyCount x (moveIndex u8, eval i16).
- `moveIndex` indexes `MiniChess.legalMoves()` sorted alphabetically; decoded with the page's own MiniChess class in Node.
- 100 games (50 Stonkfish White, 50 Black), 100 distinct opponents, 4,038 plies.
- 2,044 Stonkfish moves, 6 forced, 2,038 non-forced (one PRNG choice each).

## Engine and PRNG

- C engine `handle_go`: if n==1 prints `string forced` and returns before PRNG; else computes top two moves (score desc, UCI asc), calls `prng_next_bit`, returns moves[0] or moves[1].
- `parse_hex_u128`: 32 hex chars big-endian into `(hi, lo)`.
- `hash_opponent`: SHA256(opponent)[:16] big-endian.
- `reset_prng`: `state = gf2_mul(seed, hash_opponent(opponent))`.
- `gf2_mul`: GF(2^128) with reduction polynomial `x^128 + x^7 + x^2 + x + 1` (left shift out of bit 127 XORs 0x87).
- `prng_next_bit`: two `lfsr_step`s, return `b1 & b2`.
- So for game g, initial state S0 = h_g * seed; j-th non-forced move output = msb(x^(2j) S0) & msb(x^(2j+1) S0).

## Engine batch

- Extracted `stonkfish.c` from `STONKFISH_SRC_B64`; compiled with portable TinyCC 0.9.27 (x86_64 Windows) to `work/stonkfish/out/stonkfish.exe`.
- `run_engine.py` fed `position startpos moves <prefix>` + `go` for every Stonkfish position with MultiPV=2.
- 2,044 positions across 8 workers: 551.0 s.
- 6 forced, 0 mismatches, top1=1,542, top2=496.
- `engine_moves.json` stores game, opp, ply, played, top[2], forced.

## Seed recovery

- For each game, precompute 128-bit masks M_t where bit i = msb(x^t * h * x^i).
- c=1 -> two linear equations M_{2j}.seed=1 and M_{2j+1}.seed=1.
- c=0 -> clause (M_{2j}.seed=0 OR M_{2j+1}.seed=0), checked on replay.
- 496 ones -> 992 equations; GF(2) Gaussian elimination rank 128/128.
- First 16 games already reach rank 128; remaining games are redundancy.
- seed = `3a12dbd4531eb1e9fd0daed230a4cc94`.
- Replay all 2,038 non-forced choices: 2,038 match, 0 mismatches.

## Decryption and verification

- AES-128-GCM key = seed bytes, IV = `b90dfaa3a03c4c23acf96176`, ct+tag = 60 bytes.
- Python `cryptography` AESGCM decrypt -> `idk{1_h0p3_y0u_3nj0y3d_my_f1n4l_f1shy_ch4l1}`.
- Node `crypto.createDecipheriv('aes-128-gcm', key, iv)` -> same flag.
- Local page in headless Chromium: entered seed, clicked FLAG GET -> `Key verified! Wait for it...`, then `Flag: idk{...}` and victory banner showed the same flag.
- No platform submission made (guided mode).

## Failed attempts / detours

- Chess puzzle angle: none. The games are carrier data, not a mate puzzle.
- Brute-forcing 128-bit seed: impossible.
- Treating state as seed XOR opponent hash: wrong; `reset_prng` uses `gf2_mul`.
- Treating c=0 as a linear equation: wrong; only c=1 gives two linear equations.
- Counting forced moves as PRNG steps: wrong; C code returns before `prng_next_bit` when n==1.
- Local gcc/clang/cl not installed; compiled with portable TinyCC instead. WSL blocked by security policy, not used.
- Engine batch was slow with TinyCC (551 s on 8 cores), but deterministic and gave 0 mismatches.

## Other tool paths

- Kali/Linux: `wget` page, Python/Node extract constants, `gcc -O2 stonkfish.c -o stonkfish`, run UCI batch, Python/Sage/z3 GF(2) solve, decrypt with `cryptography`/Node/CyberChef.
- Online C compiler: Compiler Explorer or Wandbox can compile the engine; batch can be split, but slower than local build. TinyCC used here because Windows host had no gcc/clang.
- SageMathCell/z3: solve the 992 equations after choice bits are known (Sage GF(2) matrix or z3 clauses).
- CyberChef AES Decrypt (online, final step only): Key = seed hex, IV = b90dfaa3a03c4c23acf96176, IV Length 12, Mode GCM, Input Hex, Output Raw, GCM Tag = d475d29cbb4e9e37dfea91c3ec28ee3f, AAD empty -> output `idk{1_h0p3_y0u_3nj0y3d_my_f1n4l_f1shy_ch4l1}`. Screenshot `assets/08-cyberchef.png`; URL in `work/stonkfish/out/cc_gcm_url.txt`.
- What online tools cannot do: the 2,044 depth-6 engine searches / full replay. CyberChef/dCode have no chess engine.

## Artifacts

- `solve/stonkfish/solve.py`: final solver (reads stonkfish.html + engine_moves.json).
- `solve/stonkfish/stonkfish.html`, `stonkfish.c`, `engine_moves.json`: handout, extracted source, top-two table.
- `work/stonkfish/scr/decode_games.mjs`: SFG2 decode + MiniChess replay -> games.json.
- `work/stonkfish/scr/run_engine.py`: parallel engine batch.
- `work/stonkfish/scr/solve_seed.py`: seed recovery scratch (same as final solver core).
- `work/stonkfish/scr/make_figs.py`: builds all 7 figures.
- `work/stonkfish/scr/page_shot.mjs`: local page verification screenshots.
- `work/stonkfish/out/run.log`: solver terminal transcript.
- `work/stonkfish/out/engine.log`: engine demo + batch summary transcript.
- `work/stonkfish/out/engine_moves.json`, `games.json`, `seed.txt`, `flag.txt`.

## Status

- [x] extracted SFG2, C source, IV and ciphertext from page
- [x] decoded 100 games and 2,044 Stonkfish moves
- [x] compiled engine, computed top two moves for all positions
- [x] recovered seed via GF(2) linear system, replay 2038/2038
- [x] decrypted flag with AES-128-GCM, verified in page and Node
- [x] figures, writeup, README/CONTEXT/challenges.json updated
