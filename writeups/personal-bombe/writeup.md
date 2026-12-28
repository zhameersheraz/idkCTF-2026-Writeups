# Personal_Bombe - idktheCTF 2026

| Player | Team | Category |
|---|---|---|
| zham | 0xZen | Crypto |

**Flag:** `idk{m0dern_c0mput3r5_4r3_b3t73r_7h4n_b0mbe5_f46eb5bd4bf1dc1d3ce}`

---

## 1. What we got

> I just got my hands on a beautiful Enigma machine from a German army veteran. Unfortunately, half of the plugboard cables were lost over the years.

Crypto, 200 points, 67 solves, author pork_roast/Highest-Climber. One handout, `ciphertext.txt` (3,137 bytes): five paragraphs of English-looking text with spaces, punctuation and digits intact, and the last paragraph carries the flag in the form `pfi{...}`.

![the Personal_Bombe challenge dialog](assets/01-challenge.png)

The file has **2,608 letters** and **30 digits**. Spaces, punctuation, digits and case are preserved; only letters are encrypted. The index of coincidence over the letters is **0.03858**, essentially 1/26, so this is a polyalphabetic machine cipher. Several short cribs are visible immediately: `pfi` should decrypt to `idk`, `wqv vro xlmitdupg.` to "and all lowercase.", and `ul wqx 20sf fxgqmka` to "in the 20th century". Enigma also has the no-self-encryption property: no letter can encrypt to itself. After solving, none of the 2,608 positions has the same plaintext and ciphertext letter.

The machine is a three-rotor Enigma I: rotors I-V, reflector B or C, three ring settings, three window positions, and a plugboard. "Half of the plugboard cables were lost" means **five cables** remain (ten letters swapped, the other sixteen fixed).

---

## 2. Enigma in one page

![Enigma I signal path and recovered settings](assets/02-enigma.png)

Each letter goes through the plugboard, the right, middle and left rotors, the reflector, and back through the rotors and plugboard to a lamp. The right rotor steps before every letter; the middle rotor steps when the right rotor is at its notch or the middle rotor is at its own notch (double-step); the left rotor steps when the middle rotor is at its notch. For rotors I-V the notches are at Q, E, V, J and Z.

The key is the rotor order (left to right), the reflector, three ring settings, three window positions and the plugboard pairs. A rotor's ring setting and window position combine into its core offset, offset = window - ring mod 26, which is the electrical shift; the window letters also decide when the notches fire.

---

## 3. The path that worked: recovering the rotors with index of coincidence

The plugboard is the annoying part, so ignore it at first. Without the plugboard the machine is just the three rotors and reflector, and the search space is small enough for a personal computer: **60 rotor orders** (three of I-V) x **2 reflectors** x **26^3 starting positions** = **2,109,120 configurations**.

The score is the index of coincidence (IC) of the decrypted letter stream. A random stream has IC about 1/26 = 0.03846; English has IC about 0.066. The ciphertext IC is 0.03858. The plugboard is a monoalphabetic layer around the rotors, so the correct rotor settings still push the unsteckered decryption above the noise floor.

The scan singled out **reflector C** and **rotor order II, V, I** (left to right). The initial hit scored IC **0.0407**, about **21 sigma** above the random noise floor (the standard deviation of IC for 2,608 random letters is about 0.000104). Refining the ring/position timing raised the unsteckered IC to **0.0474**.

The recovered values are easier to state as core offsets (the internal electrical offsets) and window positions:

| item | left | middle | right |
|---|---|---|---|
| rotor | **II** | **V** | **I** |
| window | **A** (0) | **R** (17) | **A** (0) |
| core offset | **C** (2) | **F** (5) | **N** (13) |
| ring | **Y** (24) | **M** (12) | **N** (13) |

Ring = window - core offset mod 26 (0 - 24 = 2, 17 - 12 = 5, 0 - 13 = 13). The left window is a gauge choice: the left rotor never triggers stepping, so only its offset matters, and (A, 24) can be replaced by any other window/ring pair with the same difference.

![index of coincidence: ciphertext 0.0386, unsteckered 0.0474, plaintext 0.0654](assets/03-ic.png)

### What was ruled out

Before this IC search I tried a crib-based bombe/menu attack with guessed phrases from the plaintext. Two guesses were wrong: `THEFIRSTUSEDINTHETHCENTURY` at letters 78-103 and `TOSAFEGUARDMILITARYDIPLOMATICANDWARTIMECOMMUNICATIONS` at 104-156 both produced zero consistent rotor configurations, with and without double-stepping. The decrypted text later showed why: the actual phrases are "during the first half of the 20th century" and "to safeguard business, diplomatic, and defense correspondence." A bombe menu needs the exact crib; the IC search does not need any plaintext.

---

## 4. Recovering the plugboard

With the rotors fixed, the plugboard can be recovered greedily. Start with no cables, try each possible pair, keep the pair that raises the score the most, and repeat. The greedy search stopped after exactly five pairs:

```
HI  CL  BM  ST  EG
```

That matches the hint: **five cables, half of the original ten**. With those five pairs the decryption is clean English, and the IC rises from **0.0474 to 0.0654**, essentially English.

The plaintext is an article about Enigma: its history, the 26-letter alphabet, the rotor stepping, the daily key and message key procedures, the Polish breakthrough in December 1932, Bletchley Park and Ultra. The last paragraph reads:

> you don't have your own personal bombe, do you? if you did, you'd know the flag is idk{m0dern_c0mput3r5_4r3_b3t73r_7h4n_b0mbe5_f46eb5bd4bf1dc1d3ce} and all lowercase.

---

## 5. Flag

The decrypted flag is the following 64-character string:

```
idk{m0dern_c0mput3r5_4r3_b3t73r_7h4n_b0mbe5_f46eb5bd4bf1dc1d3ce}
```

It reads **"modern computers are better than bombes"**, which fits the title: instead of building a bombe, the 2.1 million rotor configurations can be swept on a modern machine by scoring IC. The "all lowercase" note matches: the flag is lowercase letters, digits and underscores only.

### Evidence

The annotated challenge dialog is `01-challenge.png`, the Enigma signal path and recovered settings are in `02-enigma.png`, the IC comparison and search summary are in `03-ic.png`, and the highlighted solver capture is below.

![terminal: solver output with key, IC values, plaintext and flag](assets/04-solver.png)

Solver: `solve/personal-bombe/solve.py` (attached): it implements the Enigma I rotors, reflector, stepping and plugboard, decrypts with the recovered key (rotors II V I, reflector C, window A R A, rings Y M N, plugboard HI CL BM ST EG), prints the IC values for the ciphertext, the unsteckered decryption and the plaintext, restores the original spacing and punctuation, prints the first and last paragraphs and the flag, and verifies that **re-encrypting the plaintext reproduces the exact 2,608-letter ciphertext**. Working notes are in `notes.md`.

---

## 6. Notes / what I learned

- Enigma has **no self-encryption**: no letter can map to itself. That makes many plaintext guesses easy to reject and is a quick sanity check on any recovered plaintext.
- The plugboard is a monoalphabetic layer around the rotors. Ignoring it and scoring by IC turns rotor recovery into a **2,109,120-configuration search** (60 rotor orders x 2 reflectors x 26^3 starting positions). Reflector C with rotor order II-V-I stands about **21 sigma** above the random noise floor (0.0407 vs 0.0385).
- Ring settings and window positions are not the same thing: **ring = window - core offset mod 26**. The left rotor's window is a gauge choice because it never drives another rotor.
- Five plugboard cables can be recovered greedily by adding the pair that raises the English score the most at each step. The result **HI CL BM ST EG** matches "half of the plugboard cables were lost".
- A bombe menu needs the exact crib. My guessed phrases were wrong by a few words, and every rotor configuration failed the menu test; the IC search, which needs no plaintext, found the rotors directly.
- The title "Personal_Bombe" and the flag "modern computers are better than bombes" are the joke: a 2.1M-configuration IC sweep on a modern computer replaces the bombe.
