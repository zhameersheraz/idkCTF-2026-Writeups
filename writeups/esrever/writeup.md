# esrever

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** CyberChef, Python 3

## Challenge

> .desrever fo dnik siht ton tub ,desrever s'ti

One handout, `ciphertext.txt`:

```
rwp{Z_g0_A_4mw_a_G0_z_yu0wvu3u75yuzv9yzy3u738483y200wux71y30742}
```

Crypto, 100 points, 228 solves.

![the esrever challenge dialog](assets/01-challenge.png)

## What I tried

Reversed the description first, then tried reversing the ciphertext. The description says it is not that kind of reversed, so the cipher is Atbash.

## Solution

### Not that kind of reversed

Read the description backwards: "it's reversed, but not this kind of reversed." So the answer is not a string reversal of the ciphertext. The other kind of "reversed" is a reversed alphabet, Atbash, where a swaps with z, b with y, and so on. The start confirms it: `rwp` becomes `idk`.

### Atbash in CyberChef

Paste the ciphertext into CyberChef and add the `Atbash Cipher` operation from the Operations panel (search "atbash"). The output is:

`idk{A_t0_Z_4nd_z_T0_a_bf0def3f75bfae9bab3f738483b200dfc71b30742}`

The body spells the trick out: "A_t0_Z_4nd_z_T0_a" is "A to Z and z to a", which is exactly what Atbash does.

![CyberChef Atbash Cipher on the ciphertext](assets/02-cyberchef.png)

### Solver and verification

I wrote `solve/esrever/solve.py` to repeat the solve (attached): it reads `ciphertext.txt`, maps every letter to its opposite in the alphabet and prints the flag. My working notes are in `notes.md`.

![terminal: solve.py prints the ciphertext, the Atbash result and the flag](assets/03-solver.png)

## Why it worked

- The description is a hint written in the same style as the trap: reversed as a string, telling you the ciphertext is not reversed as a string.
- Atbash keeps digits and underscores, so the leetspeak and the hex tail survive the decode unchanged.
- The decoded flag's first words ("A to Z and z to a") confirm the cipher after the fact.

## Flag

```
idk{A_t0_Z_4nd_z_T0_a_bf0def3f75bfae9bab3f738483b200dfc71b30742}
```
