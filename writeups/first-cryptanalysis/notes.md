# First_Cryptanalysis - crypto, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **First_Cryptanalysis**, category `crypto`, 100 points, author `pork_roast/Highest-Climber`, 136 solves.
- Description (verbatim): "Atbash has 1 possibility and Caesar has 26. This one has 403291461126605635584000000. Surely it's unbreakable, right?"
- Files: `ciphertext.txt` (628 bytes): two paragraphs of text, spaces kept.

## Reading the number

- 403291461126605635584000000 = 26! -> simple monoalphabetic substitution cipher (26! keys).
- The plaintext is about Al-Kindi, the first cryptanalyst and frequency analysis.

## First attempts (none gave the flag)

- Caesar: `koh` would have to be `idk`; k->i is -2, o->d is -11, h->k is +3, so no single shift. Not Caesar.
- Atbash: `koh` -> `pls`, not `idk`. Not Atbash.
- Shifted/keyed alphabet: the most common cipher letter is y (54), not e, so the mapping is a full permutation.
- Reading the flag line by hand only got the first few letters: `koh{l34o_...}` -> `idk{r34d_...}` (k=i, o=d, h=k, l=r, 3=3, 4=4, o=d).

## Frequency analysis

- 496 letters; most common: y 54, e 46, k 41, p 36, m 36, l 34, s 32, d 28, a 27, o 23, j 23, r 17.
- `y` = e (most common). `pdy` = the -> p=t, d=h, y=e. `koh` = idk -> k=i, o=d, h=k.
  `es` = an -> e=a, s=n.
- Word patterns confirm and extend: `Elen` = Arab (l=r, n=b); `fepdyfepkjkes` = mathematician (f=m, j=c);
  `eso` = and; `rdkcamardyl` = philosopher (a=o, r=p, m=s); `jlxrpesecxmkm` = cryptanalysis (x=y);
  `oyuycaryo` = developed (u=v); `hsavs` = known (v=w); `ilybqysjx` = frequency (b=q, q=u);
  `fymmegym` = messages.
- Recovered cipher -> plain alphabet:
    cipher: abcdefghijklmnopqrstuvwxyz
    plain:  oqlhamgkfcirsbdtupnjvwxyez

## Decode

- CyberChef `Substitute` (Plaintext alphabet a-z, Ciphertext alphabet the recovered plain alphabet,
  Ignore case) gives the full text and the flag:
  `idk{r34d_A_M4nu5Cr1p7_0n_D3c1PH3r1n6_Cryp706R4pH1c_Me5S4g3s!_39}`
- Note: the first CyberChef try used a mistyped plain alphabet (`...fir...` instead of `...fci...`),
  which produced readable-looking garbage ("Al-Krjdr"); fixing i->f, j->c, k->i gave the real text.

## Decision

- Flag: `idk{r34d_A_M4nu5Cr1p7_0n_D3c1PH3r1n6_Cryp706R4pH1c_Me5S4g3s!_39}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
