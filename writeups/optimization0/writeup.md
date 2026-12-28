# optimization0

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, objdump, CyberChef

## Challenge

> Reversing this is as simple as 0, 1, 2, 3!

Rev, 100 points, 265 solves, created by pork_roast/Highest-Climber. Two files: `optimization0`, a 16,152-byte x86-64 ELF, and `output.txt`, one line of 128 hex characters.

![the optimization0 challenge dialog](assets/01-challenge.png)

## What I tried

Opened the ELF and read main and scramble. It is a plain -O0 build: hex-decode output.txt and XOR each byte with its index.

## Solution

### First look at the files

`output.txt` holds 128 hex characters, so 64 bytes:

```
69656978334d3230575e3e3e534e3e624020212427246f486d572a4b2b3c533e5a12467c141c11441b191d121b1e1c4d00090306570505055d585f035a5f0a42
```

The ELF is small and not stripped: `main` and `scramble` are in `.symtab`, and the only imports are `printf`, `fgets` and `sprintf`. The readable strings are `Enter flag: `, `%s`, `%02x`, and the source file names `main.c` and `scrambler0.c`. The compiler comment says GCC 14.2.0 (Debian).

### Disassembling main and scramble

There is no Ghidra on this machine, and for a 182-byte `main` and a 111-byte `scramble` capstone is enough. `main` zeroes a 65-byte buffer, prints `Enter flag: `, reads with `fgets(buf, 0x41, stdin)` (64 characters plus the NUL), calls `scramble(buf, out)`, and prints the 128-byte `out` with `%s`.

`scramble(input, output)` is a single loop:

```c
for (int i = 0; i <= 63; i++) {
    unsigned char c = input[i];
    c ^= (unsigned char)i;
    sprintf(output + 2 * i, "%02x", c);
}
```

In the disassembly that is `movzx eax, byte ptr [rax]` (load `input[i]`), `xor byte ptr [rbp - 5], al` with `al` = `i`, then `sprintf(output + 2*i, "%02x", c)` and `cmp dword ptr [rbp - 4], 0x3f; jle`.

![disassembly of main and scramble](assets/03-disasm.png)

The title and description make sense now: the binary is a plain `-O0` build (every variable sits on the stack), and the XOR key is the index sequence 0, 1, 2, 3, ...

### Undoing the scramble

The inverse is one line: hex-decode `output.txt`, then XOR byte `i` with `i`.

```python
raw = bytes.fromhex(open("output.txt").read().strip())
flag = bytes(c ^ i for i, c in enumerate(raw))
```

`solve/optimization0/solve.py` does exactly that, checks that the result is 64 bytes, and re-encodes it with the same transform to confirm it matches `output.txt` again.

![running the solver](assets/02-solver.png)

### The same XOR in CyberChef

The whole inverse fits in two CyberChef operations. Paste the 128 hex characters from `output.txt` as the Input, then add:

1. `From Hex` with delimiter `Auto`, which turns the hex into the 64 scrambled bytes.
2. `XOR` with key type `Hex` and the key `000102030405...3f` (the byte sequence 0 to 63), scheme `Standard`, Null preserving unchecked.

The Output pane shows the flag straight away. No script needed, and it is a quick way to check the solver's answer.

![CyberChef: From Hex then XOR with the key 00..3f gives the flag](assets/04-cyberchef.png)

### Solver and verification

The decoded 64 bytes are the flag:

I wrote `solve/optimization0/solve.py` to repeat the solve (attached): it hex-decodes the output and XORs each byte with its index, then re-encodes to verify. My working notes are in `notes.md`.

## Why it worked

- The description was literal: the key is 0, 1, 2, 3, ... = the byte index, and "optimization0" is the `-O0` build, where the loop reads almost like the C source.
- The binary is not stripped, so `main` and `scramble` are found by name in `.symtab`.
- `scramble` writes two hex characters per input byte at `output + 2*i`, so `output.txt` is twice as long as the flag (128 vs 64).
- Reading `.rodata` and the imports first (`fgets`, `sprintf`, `%02x`) already suggested a hex dump of the input; the loop showed what was applied to it.

## Flag

```
idk{7H47_W45_C0mP13731y_uN0P7!M!z3d_097c3079732b0815c032eae8fb4}
```
