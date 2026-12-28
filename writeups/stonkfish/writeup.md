# Stonkfish

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, C (TinyCC), CyberChef, SageMathCell

## Challenge

> Tuff mango phonk sigma edit 🔥🔥💀🍇🪨

Crypto, 400 points, 71 solves, author Qu1ck5h0t. One link, no separate handout: `https://qu1ck5h0t.xyz/stonkfish.html`.

![the Stonkfish challenge dialog](assets/01-challenge.png)

The page is a fake chess broadcast called **Stonkfish Broadcast**. It shows a board, a live game with a Stonkfish engine playing a pun-named chess player, and a box asking for a **32 hex character seed**. The button under the box says `FLAG GET`, and there is a `DOWNLOAD STONKFISH` link that serves the engine source.

![the Stonkfish Broadcast page: opponent, recorded moves, and the 32 hex seed input](assets/02-page.png)

The HTML is 7,933,836 bytes, but almost all of that is base64 audio and sprites. The interesting parts are small:

- `SFG_B64` holds 100 compressed chess broadcasts (14,186 bytes after base64 decoding).
- `STONKFISH_SRC_B64` decodes to a 43,376-byte C chess engine, 1,341 lines.
- `FLAG_IV_B64` is a 12-byte GCM IV: `b90dfaa3a03c4c23acf96176`.
- `FLAG_CT_B64` is 60 bytes: 44 bytes of ciphertext plus a 16-byte GCM tag.

The page's own decrypt function takes the 32 hex characters as 16 raw key bytes and calls AES-128-GCM with that IV and ciphertext. If the tag checks out, the page shows the flag. So the seed is not a hash preimage: it is literally the AES-128 key.

## What I tried

Read the page and the engine first. The PRNG output is b1 & b2 from two LFSR steps; top-two move choices give linear equations for the seed.

- The chess games are not a puzzle to solve move by move. The board is the carrier for the PRNG choices; the actual flag is encrypted with AES-GCM and the seed is the key.
- The 128-bit seed cannot be brute-forced. The linear structure of `gf2_mul` and the `b1 & b2` output is what makes it recoverable from about a thousand bits.
- The opponent hash is not XORed with the seed. `reset_prng` uses `gf2_mul(seed, h)`, a field multiplication; treating it as `seed ^ h` gives the wrong state for every game.
- The `c = 0` choices are not linear equations. Only `c = 1` gives two linear equations; the zero choices are clauses and are checked during replay instead.
- Forced moves must be skipped. The C code returns before `prng_next_bit` when there is only one legal move, so counting those as PRNG steps would desynchronise the LFSR.
- The description `Tuff mango phonk sigma edit` is brainrot flavor, not a hint about the cipher. The real hint is the page's `32 hex char seed` box and the downloadable engine source.

## Solution

### Summary and the path that worked

The page is a chess broadcast plus a seed box. The 100 games record Stonkfish's moves, and the C engine chooses between its top two moves using a 128-bit GF(2) PRNG whose state is `seed * SHA256(opponent)[:16]`. Replaying the games and running the engine with `MultiPV=2` recovers 2,038 choice bits; the 496 top-2 choices give 992 linear equations in the seed, with rank 128/128. The unique seed is the AES-128-GCM key for the flag blob, and the page accepts it and displays the flag.

The two things that make this work are the forced-move skip and the AND output. Forced moves do not advance the LFSR, and a choice bit of 1 means both LFSR output bits were 1, which linearises the otherwise nonlinear `b1 & b2`.

### Easy version

1. The page gives you 100 recorded chess games and the C engine that played them. The flag is locked with AES-128-GCM, and the key is a 16-byte seed.
2. Each game has a different opponent name. The engine mixes the seed with `SHA256(opponent name)[:16]` to get that game's starting PRNG state.
3. On every Stonkfish turn, the engine computes its best move and its second-best move. A random bit picks one: `0` means best move, `1` means second-best move. If there is only one legal move, the engine does not call the PRNG at all.
4. The recorded game tells us which move was actually played. We run the engine ourselves with `MultiPV=2` to see the top two, so we know the random bit for every Stonkfish turn.
5. The random bit is `b1 AND b2`, where `b1` and `b2` are two consecutive bits from the LFSR. If the bit is `1`, then both `b1` and `b2` must be `1`, which gives two linear equations in the seed. If the bit is `0`, we just remember it and check it later.
6. Across the 100 games there are 2,044 Stonkfish moves: 6 forced and 2,038 real choices. Of those choices, 496 picked the second-best move, giving 496 x 2 = 992 linear equations for the 128 seed bits. Solving them gives a unique seed: `3a12dbd4531eb1e9fd0daed230a4cc94`.
7. Use that seed as the AES-128 key with the page's IV and ciphertext. It decrypts to the flag. Entering the same seed into the page's `FLAG GET` box makes the page show the same flag, so the answer is confirmed.

A one-sentence analogy: the seed is a 128-bit lock combination, each game shows a different scrambled copy of it, and every time Stonkfish chose its second-best move, it leaked two linear clues about that combination. Enough clues solve it directly.

### The SFG2 broadcast format

The 100 games are packed into an `SFG2` byte stream. The format is simple enough to decode by hand:

- 4-byte magic `SFG2`.
- `numGames`, a little-endian `u16` (100).
- Each record: `flags` (bit 0 is Stonkfish's side, bits 1-2 are the result), `oppLen`, the opponent name, `plyCount`, then `plyCount` pairs of `moveIndex` (`u8`) and `eval` (`i16`).

`moveIndex` is not a UCI move. It indexes `MiniChess.legalMoves()` after that array is sorted alphabetically, so the moves have to be replayed with the page's own `MiniChess` class to recover the actual UCI strings.

![SFG2 record layout and the broadcast totals: 100 games, 100 opponents, 2,044 Stonkfish moves](assets/03-format.png)

After replaying all 100 games:

- 100 games, 50 with Stonkfish as White and 50 as Black.
- 100 distinct opponent names, one per game.
- 4,038 plies and **2,044 Stonkfish moves**.
- **6 forced moves** (only one legal move).
- **2,038 non-forced moves**, each one a choice between two engine moves.

The opponent names are brainrot versions of real chess players, for example `Moggnus Skibidi`, `Nodirbek Abdu-sussy-rov`, `Hikarizz Gyattamura` and `Garry Kaspa-mog`. Each name is unique, and that matters because the engine hashes the opponent name into the PRNG state.

### The engine and its PRNG

The downloaded C source is a small but complete UCI chess engine: move generation, Zobrist hashing, quiescence search, negamax with alpha-beta, history/killer heuristics and a depth-6 search. The crypto-relevant part is much shorter.

The engine stores a 128-bit seed as `u128_t { uint64_t hi, lo; }`. `parse_hex_u128` reads the 32 hex characters big-endian, so the hex string is the 128-bit integer in the natural order.

At the start of each game, `reset_prng` does:

```
h  = SHA256(opponent)[0..15]          (big-endian 128-bit)
S0 = gf2_mul(seed, h)                 in GF(2^128)
```

`gf2_mul` is a 128-step Russian-peasant multiply. A left shift out of bit 127 XORs `0x87` into the low byte, which is the reduction polynomial `x^128 + x^7 + x^2 + x + 1`.

Each call to `prng_next_bit` advances the LFSR twice:

```
b1 = msb(S);  S = x*S mod P
b2 = msb(S);  S = x*S mod P
return b1 & b2
```

In `handle_go`, the engine first computes its legal moves. If there is only one, it prints `string forced` and returns **before** calling the PRNG. Otherwise it computes the top two moves (score descending, then UCI ascending), calls `prng_next_bit`, and returns `moves[0]` for bit 0 or `moves[1]` for bit 1.

![the PRNG: seed multiplied by the opponent hash, two LFSR steps per move, and the choice between the top two engine moves](assets/04-prng.png)

This is the whole challenge. The broadcast records which of the two moves was played, so every non-forced Stonkfish move leaks one bit of the PRNG output. Because the output is `b1 & b2`, a 1 means **both** LFSR output bits were 1, which gives two linear equations over GF(2) in the seed. A 0 only says at least one of the two bits was 0, which is a clause to check later.

### Getting the engine's top two moves

The games only store the move that was played, not the two candidates. I had to run the engine on every Stonkfish position to recover the pair.

I compiled the extracted `stonkfish.c` locally with TinyCC (portable, no system compiler needed) and fed the engine one `position startpos moves ...` plus `go` per Stonkfish move, with `MultiPV` set to 2. The engine prints the two candidates as `multipv 1` and `multipv 2`, then a `bestmove` chosen by its own PRNG.

![terminal: MultiPV=2 shows the two candidates, and the batch summary over all 2,044 positions](assets/05-engine.png)

The batch covered all 2,044 positions across 8 workers in 551 seconds. It found:

- 6 forced positions, where no PRNG bit is consumed.
- 2,038 non-forced positions, each with a top-1 and a top-2.
- 1,542 moves matched top-1 (choice bit 0) and 496 matched top-2 (choice bit 1).
- 0 mismatches: every recorded move was in the engine's top two.

The 496 top-2 choices are the useful ones. Each gives two linear equations, so there are 992 equations for 128 seed bits.

### Recovering the seed

For a fixed game, let `S0 = h * seed` in `GF(2^128)`. The output after `t` LFSR steps is `msb(x^t * S0)`, which is a linear function of `seed` because both multiplication by `h` and the LFSR step are linear over GF(2).

For each game I precomputed a table of 128-bit masks `M_t`, where bit `i` of `M_t` is `msb(x^t * h * x^i)`. Then `msb(x^t * S0) = parity(M_t & seed)`. For the `j`-th non-forced move of that game:

- If the recorded choice is 1: add the two linear equations `M_{2j} . seed = 1` and `M_{2j+1} . seed = 1`.
- If the recorded choice is 0: store the clause `(M_{2j} . seed = 0) OR (M_{2j+1} . seed = 0)` for replay.

Gaussian elimination over GF(2) on the 992 equations gives **rank 128/128**, so the seed is unique. In fact the first 16 games already reach full rank; the other 84 games are redundancy.

The recovered seed, as 32 lowercase hex characters, is:

```
3a12dbd4531eb1e9fd0daed230a4cc94
```

Replaying the PRNG from that seed for every game reproduces all 2,038 observed choices with 0 mismatches, including all 1,542 zero choices and the 6 forced moves that do not advance the state.

![terminal: the solver recovers the seed, replays all 2,038 choices, and decrypts the flag](assets/06-solver.png)

The seed is also the AES-128 key. The solver decrypts the 60-byte `FLAG_CT_B64` blob with `FLAG_IV_B64` and gets:

```
idk{1_h0p3_y0u_3nj0y3d_my_f1n4l_f1shy_ch4l1}
```

### Verifying it in the page

The strongest check is the page's own code. I opened the local copy of `stonkfish.html` in a headless browser, entered the recovered seed into the `32 hex char seed` box, and clicked `FLAG GET`. The page's JavaScript ran its own AES-128-GCM decrypt, accepted the tag, printed `Key verified! Wait for it...`, and then showed the flag banner:

![the Stonkfish page after entering the recovered seed: the flag banner appears](assets/07-page-flag.png)

I also decrypted the same blob independently with Node's `crypto.createDecipheriv('aes-128-gcm', key, iv)`, which returned the same 44-character flag. So the seed, the PRNG replay, the GCM tag and the page all agree.

### Other tool paths: Kali and online tools

The solve is mostly plumbing, so different parts can be done with different tools. The only part that really needs the engine is the 2,044-position top-two batch; everything else can be done on Kali or with public online tools.

On Kali or any Linux box, the same steps run with standard packages: `wget` the page, extract `SFG_B64`, `STONKFISH_SRC_B64`, `FLAG_IV_B64` and `FLAG_CT_B64` with a short Python or Node script, compile the engine with `gcc -O2 stonkfish.c -o stonkfish` (Kali has gcc; this Windows host had no gcc or clang, so I used portable TinyCC), run the UCI batch with `MultiPV=2`, solve the GF(2) system with Python, SageMath or z3, and decrypt with Python `cryptography`, Node `crypto`, or CyberChef.

If there is no local C compiler, Compiler Explorer or Wandbox can compile `stonkfish.c`. The engine is deterministic, so the batch can be split into chunks; that is slower and more awkward than a local build, but it avoids installing anything. After the choice bits are known, SageMathCell can solve the 992 linear equations as a matrix over `GF(2)`, or z3 can take the 1-equations and 0-clauses directly. The local solver uses a small Gaussian elimination, which is faster and has no dependencies.

CyberChef can do the last step cleanly. Its `AES Decrypt` operation takes the seed as the hex key, the IV, IV length 12, mode `GCM`, input `Hex`, output `Raw`, and the 16-byte GCM tag. It returns the flag directly.

![CyberChef AES Decrypt: key = seed, IV, mode GCM, 16-byte tag; output is the flag](assets/08-cyberchef.png)

What online tools cannot do is the heavy part: the 2,044 depth-6 engine searches and the full replay. CyberChef and dCode have no chess engine, and running the batch through a web compiler is much slower than compiling locally. The realistic split is a script or Kali for the game/engine/linear algebra, and CyberChef or a one-line library call for the final AES-GCM decrypt.

### Files and evidence

The eight figures in `assets/` are the annotated challenge dialog, the broadcast page, the SFG2 format/totals diagram, the PRNG diagram, the engine demo and batch summary, the solver terminal, the page's flag banner, and the CyberChef AES-GCM check. Originals are in `assets/raw/`. The solver is `solve/stonkfish/solve.py`; the handout copy is `solve/stonkfish/stonkfish.html`; the extracted engine source is `solve/stonkfish/stonkfish.c`; the precomputed top-two table is `solve/stonkfish/engine_moves.json`; the engine batch, CyberChef capture and figure scripts are in `work/stonkfish/scr/`.

### Solver and verification

The flag is the following string:

It reads "I hope you enjoyed my final fishy challenge", which fits the challenge's `Stonkfish` name and the page's `A Qu1ck5h0t production` footer.

I wrote `solve/stonkfish/solve.py` to repeat the solve (attached): it it parses the SFG2 header from `stonkfish.html`, loads the precomputed `engine_moves.json` top-two table, builds the GF(2) linear system from the 496 top-2 choices, solves for the 128-bit seed, replays all 2,038 choices, decrypts `FLAG_CT_B64` with AES-128-GCM, and asserts the expected flag. My working notes are in `notes.md`.

## Why it worked

- A "crypto" challenge can hide its cipher inside a game replay format. The move list is a side channel: the played move tells you which of two engine candidates was chosen, and that choice is the PRNG output.
- `b1 & b2` looks nonlinear, but a 1 output is a conjunction of two linear bits. Those 1s are enough to build a linear system; the 0s only need to be checked after solving. This is the same trick as filtering noisy linear data for the positions where the nonlinear mask is guaranteed to be 1.
- Multiplying the seed by a per-game opponent hash makes every game a different linear image of the same 128-bit unknown. It does not add a new unknown; it just gives more equations.
- Rank is the thing to watch. With 992 equations the rank is 128/128, and the first 16 games already reach full rank. The other games are a free consistency check.
- The exact C integer conventions matter: the seed hex is big-endian into `(hi, lo)`, the LFSR shifts left and reduces with `0x87`, and the opponent hash is the first 16 bytes of SHA-256 in big-endian order. A one-bit endianness mistake would break the replay.
- Compiling the engine and running it with `MultiPV=2` was the slow part (551 seconds over 8 workers with TinyCC), but it removed all guesswork about the top two moves.

## Flag

```
idk{1_h0p3_y0u_3nj0y3d_my_f1n4l_f1shy_ch4l1}
```
