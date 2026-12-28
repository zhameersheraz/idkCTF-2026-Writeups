# Laurel_Wreath

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** CyberChef, Python 3

## Challenge

> I remember seeing a laurel wreath somewhere. Who wore it?

One handout, `ciphertext.txt`:

```
lgn{1_V4z_Mxo1x5_F4h5du_z1Wk_7kH_o4xu31_zu3d7k!_2d1i96hegd3g4f6}
```

Crypto, 100 points, 146 solves.

![the Laurel_Wreath challenge dialog](assets/01-challenge.png)

## What I tried

Followed the hint from laurel wreath to Julius Caesar to a Caesar cipher, then tried shifts by hand until -3 gave readable text.

## Solution

### Who wore the laurel wreath?

Julius Caesar. That points at the Caesar cipher, which shifts every letter by a fixed amount. The wrapper gives the shift away: `lgn` is `idk` moved forward by 3, so decrypting means shifting every letter back by 3.

### Shifting back by 3 in CyberChef

Paste the ciphertext into CyberChef and add `ROT13` from the Operations panel (search "rot13"), then set Amount to -3 with lower and upper case rotation on. The output is the flag:

`idk{1_S4w_Jul1u5_C4e5ar_w1Th_7hE_l4ur31_wr3a7h!_2a1f96ebda3d4c6}`

The body reads "1 S4w Jul1u5 C4e5ar w1Th 7hE l4ur31 wr3a7h!", "I saw Julius Caesar with the laurel wreath", followed by a hex tail.

![CyberChef ROT13 with amount -3 on the ciphertext](assets/02-cyberchef.png)

### Solver and verification

I wrote `solve/laurel-wreath/solve.py` to repeat the solve (attached): it tries all 26 Caesar shifts, keeps the one that starts with `idk{`, and prints the flag. My working notes are in `notes.md`.

![terminal: solve.py finds shift -3, prints the plaintext and the flag](assets/03-solver.png)

## Why it worked

- The riddle names the cipher: laurel wreath -> Julius Caesar -> Caesar cipher.
- The known prefix `idk{` gives the shift immediately (`l` back 3 is `i`), so no brute force is needed by hand.
- CyberChef's ROT13 operation accepts a negative amount, which turns it into a Caesar decrypt.

## Flag

```
idk{1_S4w_Jul1u5_C4e5ar_w1Th_7hE_l4ur31_wr3a7h!_2a1f96ebda3d4c6}
```
