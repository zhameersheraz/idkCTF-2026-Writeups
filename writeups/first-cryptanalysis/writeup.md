# First_Cryptanalysis

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** CyberChef, Python 3

## Challenge

> Atbash has 1 possibility and Caesar has 26. This one has 403291461126605635584000000. Surely it's unbreakable, right?

One handout, `ciphertext.txt`: two paragraphs of text with the spaces kept:

```
Ec-Hksok, es Elen fepdyfepkjkes eso rdkcamardyl, km aipys lygeloyo em pdy iepdyl ai jlxrpesecxmkm. ...
```

Crypto, 100 points, 136 solves.

![the First_Cryptanalysis challenge dialog](assets/01-challenge.png)

## What I tried

Counted letters and tried simple substitutions first. Frequency analysis gives the mapping; the early attempts did not give the flag until the mapping was applied carefully in CyberChef.

## Solution

### Reading the number

`403291461126605635584000000` is `26!`, the number of ways to arrange the alphabet: a simple monoalphabetic substitution cipher. The plaintext itself is about Al-Kindi, who wrote the first book on cryptanalysis and described frequency analysis. So the way in is frequency analysis, not a key search.

### The first attempts (none of them gave the flag)

- Caesar: `koh{` would have to become `idk{`, but k to i is -2, o to d is -11 and h to k is +3. There is no single shift, so not Caesar.
- Atbash: `koh` becomes `pls`, not `idk`. Not Atbash either.
- Shifted or keyed alphabet: the most common cipher letter is `y` (54 times), not `e`, so the mapping is a full permutation, not an alphabet in order.
- Reading the flag line by hand only got the first few letters: `koh{l34o_...}` becomes `idk{r34d_...}` (k=i, o=d, h=k, l=r, 3=3, 4=4, o=d). That confirmed the cipher but not the rest of the flag.

### Frequency analysis

Counting the 496 letters of the ciphertext gives:

| cipher | y | e | k | p | m | l | s | d | a | o | j | r |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| count | 54 | 46 | 41 | 36 | 36 | 34 | 32 | 28 | 27 | 23 | 23 | 17 |

English most common letters are e, t, a, o, i, n, so the guesses start at the top: `y` = e. The 3-letter word `pdy` appears often and ends in `y`, so `pdy` = the gives p=t, d=h, y=e. `koh` = idk gives k=i, o=d, h=k. `es` = an gives e=a, s=n.

Longer words then confirm the guesses and fill in the rest: `Elen` = Arab (l=r, n=b), `fepdyfepkjkes` = mathematician (f=m, j=c), `eso` = and, `rdkcamardyl` = philosopher (a=o, r=p, m=s), `jlxrpesecxmkm` = cryptanalysis (x=y), `oyuycaryo` = developed (u=v), `hsavs` = known (v=w), `ilybqysjx` = frequency (b=q, q=u), `fymmegym` = messages.

The recovered cipher-to-plain alphabet:

```
cipher: abcdefghijklmnopqrstuvwxyz
plain:  oqlhamgkfcirsbdtupnjvwxyez
```

### Applying the mapping in CyberChef

With the alphabet recovered, the whole text decodes at once. In CyberChef: `Substitute` (Operations panel, search "substitute"), Plaintext `abcdefghijklmnopqrstuvwxyz`, Ciphertext `oqlhamgkfcirsbdtupnjvwxyez`, Ignore case ticked. The output is the Al-Kindi paragraph and the flag line:

`Of course you want the flag, so here it is: idk{r34d_A_M4nu5Cr1p7_0n_D3c1PH3r1n6_Cryp706R4pH1c_Me5S4g3s!_39}`

![CyberChef Substitute with the recovered alphabet](assets/02-cyberchef.png)

One small stumble on the way: my first CyberChef run had three letters of the alphabet in the wrong order (`fir` instead of `fci`), which produced readable-looking garbage ("Al-Krjdr"). Fixing i->f, j->c, k->i gave the real text.

### Solver and verification

I wrote `solve/first-cryptanalysis/solve.py` to repeat the solve (attached): it applies the recovered alphabet to `ciphertext.txt` and prints the flag. My working notes are in `notes.md`.

![terminal: solve.py prints the decoded Al-Kindi paragraph and the flag](assets/03-solver.png)

## Why it worked

- `26!` in the description is the key space of a monoalphabetic substitution; the plaintext (Al-Kindi, frequency analysis) is a hint at the attack.
- The known prefix `koh{` to `idk{` is a free crib, and `pdy` = the is the other one that opens the rest.
- Guessing one word at a time and checking it against every occurrence is what makes the substitution fall apart; the long words (mathematician, philosopher, cryptanalysis) confirm the mapping.

## Flag

```
idk{r34d_A_M4nu5Cr1p7_0n_D3c1PH3r1n6_Cryp706R4pH1c_Me5S4g3s!_39}
```
