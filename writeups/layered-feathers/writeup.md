# Layered Feathers

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** CyberChef, Python 3

## Challenge

> Some feathers got lost in the sauce can you find them?

One handout, `chall.txt`, 416 bytes: a single base64 line with no other structure.

Crypto, 200 points, author Burd, 161 solves.

![the Layered Feathers challenge dialog](assets/01-challenge.png)

## What I tried

Peeled the layers from the outside: base64, decimal ASCII, hex, ROT47. The result looks almost right but shifted by 3 on letters; the Caesar dressing is the last layer.

## Solution

### Peeling the outer layers

Decoding the base64 gives space-separated decimal ASCII codes:

```
51 65 32 51 53 32 51 67 32 52 70 32 51 51 32 54 48 ...
```

Turning each decimal number into its character gives a hex string:

```
3A 35 3C 4F 33 60 46 35 5F 37 72 30 37 65 32 48 ...
```

Decoding the hex gives 35 bytes of printable text:

```
:5<O3`F5_7r07e2H96F07`@4<0H@86H96FQ
```

At this point the text is still gibberish, but it has the length and the punctuation mix of a flag: 35 characters, with underscores in the right places once decoded.

### The layer that looks almost right

ROT47 on that 35-character string gives:

```
idk~b1ud0fC_f6awheu_f1ock_wogewheu"
```

That is almost the flag. Read through the leet, it says "bird of a feather flock together": `b1ud0fC` corrects to `b1rd0f@`, `f6awheu` to `f3ather`, `f1ock` already reads flock, and `wogewheu` to `together`. The only problems are the braces (`~` and `"` instead of `{` and `}`) and a few characters that are off by exactly +3 (`r` became `u`, `t` became `w`, `@` became `C`, `3` became `6`).

![CyberChef ROT47 on the hex-decoded text: almost readable, but the braces and some letters are off by +3](assets/02-rot47-almost.png)

### Trying to explain the +3 (the failed attempts)

The first thought was a ROT47 over a slightly different alphabet, since "some feathers got lost" could mean some characters were missing from the alphabet. I tried removing 1 to 4 printable characters and rotating, and got flag-shaped outputs such as `idk{b.rd-fC_f3ather_f.lck_tlgether}`, but never a clean flag. Contiguous ASCII ranges and the common Python alphabet orderings (`string.printable`, `ascii_letters + digits + punctuation`, ...) did not match either.

I also tried treating the hex bytes as XOR or addition with themed keys (`feather`, `sauce`, `burd`, `caesar`, ...), and keyboard-layout or Atbash experiments on the ROT47 text. None of those produced readable text.

The clue that worked was the word "sauce": Caesar dressing. The missing layer is a Caesar shift of +3 on letters only. The encryption order was flag, then ROT47, then Caesar +3 on the letters. ROT47 is just `+47 mod 94`, so it commutes with `+3 mod 94`; that is why ROT47 alone shows the flag with +3 on exactly the characters whose ROT47 image is a letter, and why the result looks almost right.

### Undoing the Caesar dressing

Shift the letters of the hex-decoded text back by 3:

```
:5<L3`C5_7o07b2E96C07`@4<0E@86E96CN
```

Then apply ROT47:

```
idk{b1rd0f@_f3ather_f1ock_together}
```

In CyberChef the same recipe is `ROT13` with the amount set to `-3` (lower and upper case, numbers off) followed by `ROT47` with amount `47`:

![CyberChef recipe: ROT13 -3 on letters, then ROT47 47, gives the flag](assets/03-cyberchef-final.png)

The solver `solve/layered-feathers/solve.py` prints the same six layers and the flag; its output is kept in `work/layered-feathers/out/run.log`.

### Solver and verification

I wrote `solve/layered-feathers/solve.py` to repeat the solve (attached): it reads `chall.txt`, decodes the base64, decimal and hex layers, shows the ROT47 near-miss, shifts the letters back by 3 and applies ROT47 to print the flag. My working notes are in `notes.md`.

## Why it worked

- A chain of encodings is still just a chain: base64, decimal ASCII and hex cost nothing once you recognise each layer.
- "Sauce" was a hint to Caesar dressing, and the +3 error pattern was the confirmation.
- ROT47 commutes with any other shift on the printable alphabet, so doing ROT47 in the wrong order only shifts some characters and leaves a very convincing almost-flag.
- The solver asserts the forward direction (`ROT47` then Caesar +3 reproduces the hex-decoded text), so the flag is locally checked and not just guessed from the phrase.

## Flag

```
idk{b1rd0f@_f3ather_f1ock_together}
```
