# Easy Math

**Category:** Misc
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

The whole challenge is three lines:

> 2+3=10
>
> 22+33=?
>
> Wrap your answer in idk{...}

Misc, 50 points, 223 solves. No files, no endpoint.

![the Easy Math challenge dialog](assets/01-challenge.png)

## What I tried

Tried the sum in base 10 first, which gives 55, not the 10 in the clue. The clue fixes the base: 2 + 3 = 10 only works in base 5, so I rewrote both numbers in base 5 and added them.

## Solution

### The clue picks the base

`2+3=10` is false in base 10, so the `10` on the right has to be a numeral in a smaller base. In base *b*, `10` is worth *b*, so the clue reads `2+3 = b` and gives *b* = 5. No other base fits: bases 2 and 3 do not have the digits 2 and 3, base 4 writes the sum as `11`, and base 6 writes it as `5`.

The digits in `22` and `33` are both below 5, so they are valid base-5 numerals and the question stays in the same base as the clue.

### Adding 22 and 33 in base 5

Converting to decimal is a quick check: `22` in base 5 is `2*5 + 2 = 12`, `33` is `3*5 + 3 = 18`, and `12 + 18 = 30`. In base 5, 30 is `1*25 + 1*5 + 0 = 110`.

Column addition gives the same answer using the clue as the single-column rule: the units column is `2+3 = 10`, write 0 and carry 1; the fives column is `2+3+1 = 11`, write 1 and carry 1; the last carry becomes the leading 1. Result: `110`.

I checked the conversions in CyberChef. The Operations panel on the left is where `From Base` and `To Base` are picked: `From Base` with radix 5 turns `22` into 12 and `33` into 18, and `To Base` with radix 5 turns 30 into 110.

![CyberChef From Base radix 5 on 22 gives 12](assets/02-cyberchef-from-base-22.png)

![CyberChef From Base radix 5 on 33 gives 18](assets/03-cyberchef-from-base-33.png)

![CyberChef To Base radix 5 on 30 gives 110](assets/04-cyberchef-to-base-30.png)

The transcript below is the solver script doing the same arithmetic in the terminal.

![offline base-5 verification](assets/05-offline-check.png)

### Solver and verification

I wrote `solve/easy-math/solve.py` to repeat the solve (attached): it finds the base from the clue, converts `22` and `33` from base 5, checks the column addition and prints the flag. My working notes are in `notes.md`.

## Why it worked

- `2+3=10` is only true in base 5. Once the base is fixed, `22` and `33` have to be read in the same base.
- Other readings fail: `210` comes from treating `22` and `33` as decimal and converting 55 to base 5, `1210` comes from the viral `a*(a+b)` operator, and `10` comes from taking the base to be the sum itself.

## Flag

```
idk{110}
```
