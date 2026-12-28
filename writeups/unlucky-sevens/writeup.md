# unlucky sevens

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> Some sevens were never meant to be trusted. Good thing luck corrects itself. But bad luck always leaves a trail.

Crypto, 400 points, 160 solves, author zemi. One handout, `message.txt`, 448 bytes: 8 lines of 7 space-separated groups, each group 7 digits, and every digit is either `6` or `7`.

```
7666666 6667766 6667666 6676767 7766667 7776667 7667666
6777666 7767677 7777766 7677766 7666776 6666667 6777767
6666766 6667766 6766777 7776767 7767767 7676667 7667666
...
```

![the unlucky sevens challenge dialog](assets/01-challenge.png)

## What I tried

Read the seven-digit words first. Each is a Hamming(7,4) codeword with one flipped bit; after correction the XOR layer gives the flag.

## Solution

### Reading the sevens

The digits are a binary alphabet: `6 -> 0`, `7 -> 1`. The first line becomes seven 7-bit words:

```
1000000 0001100 0001000 0010101 1100001 1110001 1001000
  64      12       8       21      97      113      72
```

Read as ASCII those words are control characters and low-weight values, so they are not text. The shape is the clue: 8 x 7 = 56 seven-bit words = 392 bits. 56 words x 4 data bits = 224 bits = 28 bytes, exactly the length of a flag. The flag itself also points at Hamming(7,4): `h4mm1ng_7s_ar3_lucky_6s`.

![message.txt: 56 seven-bit words, 392 bits, the shape fits Hamming(7,4)](assets/02-words.png)

### Hamming(7,4) decode

Use the standard layout: positions 1..7 from the most significant bit, parity at positions 1, 2 and 4, data at positions 3, 5, 6 and 7.

```
position  1  2  3  4  5  6  7
          p1 p2 d1 p4 d2 d3 d4
```

The syndrome is the XOR of the positions of every 1 bit. A zero syndrome means the word is already a codeword; a value 1..7 means the bit at that position is flipped and has to be flipped back. After correcting, the data nibble is read from positions 3, 5, 6, 7 as d1 d2 d3 d4.

Every one of the 56 words has a nonzero syndrome, so every word has exactly one flipped bit. The first four words:

```
digits   bits    1 bits   syndrome  corrected  d1d2d3d4  nibble
7666666  1000000  1        1       0000000    0000      0
6667766  0001100  4,5      4^5=1   1001100    0100      4
6667666  0001000  4        4       0000000    0000      0
6676767  0010101  3,5,7    3^5^7=1 1010101    1101      d
```

![Hamming(7,4): parity at 1,2,4, data at 3,5,6,7, first four words decoded](assets/03-hamming.png)

The 56 nibbles pack MSB-first into 28 bytes:

```
04 0d 18 4c 1c 46 0c 04 5d 1d 46 32 5e 00 68 15
00 52 36 00 06 42 06 10 2c 01 07 0f
```

The first attempts assumed these nibbles were the flag. They are not printable text (many low nibbles and `00` bytes), so there is one more layer. The "trail" in the description is the syndrome sequence, the 56 error positions:

```
11414755613277516255566112176166411652611112435424642434
```

It confirms every word has exactly one flipped bit: 15 errors at position 1, 7 at position 2, 3 at position 3, 9 at position 4, 8 at position 5, 10 at position 6 and 4 at position 7.

### The XOR layer

The 28 decoded bytes are XOR ciphertext. With a repeating key, the known start of the flag gives the key directly:

```
ct[0:4]  = 04 0d 18 4c          XOR  idk{     -> mis7
ct[4:11] = 1c 46 0c 04 5d 1d 46 XOR  h4mm1ng  -> trails!
key = mis7trails!  (11 bytes)
```

`mis7trails!` repeated over 28 bytes is `mis7trails!mis7trails!mis7tr`. XORing it with the ciphertext gives the flag.

![the solve chain: message.txt -> Hamming(7,4) -> 28-byte ciphertext -> XOR mis7trails! -> flag](assets/05-chain.png)

### Solver and verification

The decoded 28 bytes are the flag:

![terminal: solver output, 56/56 single-bit errors corrected, ciphertext, key and flag](assets/04-solver.png)

I wrote `solve/unlucky-sevens/solve.py` to repeat the solve (attached): it reads `message.txt`, maps `6 -> 0` and `7 -> 1`, Hamming(7,4)-decodes all 56 words, packs the 56 nibbles into 28 bytes, XORs with the repeating key `mis7trails!` and checks the flag. My working notes are in `notes.md`.

## Why it worked

- The digits `6` and `7` are a binary alphabet in disguise. The riddle ("some sevens were never meant to be trusted", "luck corrects itself", "leaves a trail") points at an error-correcting code, and the flag hint `h4mm1ng_7s_ar3_lucky_6s` names Hamming(7,4).
- 392 bits = 56 x 7 = 56 Hamming(7,4) codewords, and 56 x 4 = 224 bits = 28 bytes matches the flag length.
- Hamming(7,4) is a perfect code: every 7-bit word is within distance 1 of exactly one codeword, so a nonzero syndrome locates the flipped bit without guessing.
- The decoded data bits were not the flag: they were 28 bytes of XOR ciphertext. Assuming the decoded nibbles were plaintext led to dead ends across all 30 Hamming codes and bit/nibble orders.
- A repeating-key XOR with a known prefix is easy to recover: `ct[0:4] ^ "idk{"` gives `mis7` and `ct[4:11] ^ "h4mm1ng"` gives `trails!`, which is the whole 11-byte key. The syndrome trail was not needed for the key, though the description's "trail" hint probably intends it.

## Flag

```
idk{h4mm1ng_7s_ar3_lucky_6s}
```
