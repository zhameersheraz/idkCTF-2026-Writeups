# Spartan_Attack

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> Do you like anagrams? The Spartans sure did!

One handout, `ciphertext.txt`: a single 561-character line with no spaces, mixing letters, digits and punctuation:

```
Ttp,oiirnsretmtrrodb,vtrsisfn3L39hhttcepadsontbciauisteeeiqpijny3beeorinoprasuelogpnathsratuogod536sogaatfpigsnreuipdmietsriesuy_a5aclrdtSpeceiwsdlniaetshoroiirtTn22ydaiepadawtra.danrtucefanstihhd95teptdaralasapTrlgoetyoanskine13eaashiwrcrrsspphemtdritrmg.nogf5r5}ltioithoowupeeceho.oaieeTontl__3XekcntamudrrearosefUnlgsshw.haf3eXindahnen,ifdrevsstnceistinGag1e2Xsoeltsndata,eceathlipnahsaot!487Xowvlh.tantctdirgreipragetsooig9dXnniyeAwcdeehspteiskheleietdud_67Xeccaasayan.ecihbpaeeslbrcrjtkt31XoresntslmaWlreeyamsreeuphao!{066XfysscrwiecheanowreusrttonnbES_e2X
```

Crypto, 100 points, 196 solves.

![the Spartan_Attack challenge dialog](assets/01-challenge.png)

## What I tried

Looked at the 561-character line as an anagram. I tried a few column counts by hand, then looped 2 to 560 in Python; 17 columns gives English.

## Solution

### The Spartan scytale

Anagrams plus Spartans points at the scytale, the Spartan transposition cipher: the message was written across a strip of parchment wrapped around a rod, and the strip was then read down the columns. Decrypting means guessing how many columns the strip had, laying the ciphertext back out column by column and reading it row by row.

The length is 561, and one width gives English immediately: 17 columns.

### Reading the 17-column strip

With 17 columns, the 561 characters make 33 rows. Putting the letters back row by row gives a short text about the scytale, ending with "Good job figuring that out! Enjoy the flag!", the flag, and nine X's of padding.

The grid below shows the whole strip laid out: each column is one 33-character chunk of the ciphertext, and reading across a row gives the plaintext. The flag starts at offset 488, row 28 column 12.

![the 17 x 33 scytale grid, column 0 in orange, row 0 in green, the flag cells in yellow](assets/03-scytale.png)

![terminal: scytale decode with 17 columns](assets/02-decode.png)

### Solver and verification

I wrote `solve/spartan-attack/solve.py` to repeat the solve (attached): it tries every column width, keeps the one whose plaintext contains `idk{`, and prints the plaintext and the flag. My working notes are in `notes.md`.

## Why it worked

- "Anagrams" is the tell for a transposition cipher: the letters are the same as the plaintext, only their positions changed.
- Scytale has one parameter (the column count), so a loop over 2 to length-1 finds it in a moment.
- The nine X's at the end are padding to fill the last row of the 17-column grid.

## Flag

```
idk{S3nd_Th15_f14g_t0_Ly5and3r_3e89636e333529e53e27d71629b6a25a}
```
