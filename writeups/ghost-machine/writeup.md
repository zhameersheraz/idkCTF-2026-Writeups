# Ghost Machine

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> A known machine is waiting for its final input... What is it?

Rev, 500 points, 143 solves, author Zemi. Handouts: `ghost` (43,136-byte stripped x86-64 ELF) and `architecture.gvm` (2,973 bytes).

![the Ghost Machine challenge dialog](assets/01-challenge.png)

## What I tried

Explored the GVM64 image and the ghost loader. The accepted input is the flag; the loader checks it section by section.

## Solution

### The GVM64 image

`architecture.gvm` starts with a custom header:

```
47 56 4d 36 34 0d 0a 1a   "GVM64\r\n\x1a"
01 00                     version 1
05 00                     five sections
20 00 00 00               header size 32
9d 0b 00 00               image size 2973 (= the whole file)
99 91 c9 0c               image checksum 0x0cc99199
00 00 00 00 00 00 00 00   reserved (must be zero)
```

The loader messages in `ghost` spell out what the format contains: sections, an instruction area, a mutation table, epochs, checkpoints and a verification step. The relevant strings are:

```
bad GVM magic            overlapping sections        truncated instruction header
invalid instruction framing / encoding               invalid mutation epoch
duplicate mutation target / mutation points outside instruction opcode
mutation placeholder is not inert
control-flow target is not an instruction boundary in the current epoch
epoch checkpoint failed   verification failed       halt before verification
accepted                 rejected
```

So `architecture.gvm` is a program for a custom 64-bit VM with self-modifying instructions: a mutation table patches opcodes, the program is split into epochs with checkpoints, and it only prints `accepted` if the input reaches the verification point.

### The ghost runner

`ghost` is stripped, but the strings and cross-references give the structure of `main`:

1. read `architecture.gvm`, validate size limits, magic, header size, checksum and the reserved bytes;
2. parse the five section descriptors, reject overlaps and missing required sections;
3. parse the instruction stream (`truncated instruction header`, `invalid instruction framing`, `invalid opcode or operand length at pc ...`);
4. parse the mutation table (`mutation points outside instruction opcode`, `mutation placeholder is not inert`);
5. prompt `flag> `, read one line;
6. run the VM epochs; each epoch applies its mutations, checks the checkpoint and verifies the state; a control-flow target has to be an instruction boundary in the current epoch;
7. print `accepted` or `rejected`.

Cross-referencing the `flag> ` string finds the read loop at `0x2e66`. After reading the line the code strips a trailing `\r` and compares the length with `0x25` (37): the input must be `idk{` + 32 hex characters + `}`. The terminal capture below shows the header parse, the string cross-reference and the start of that read loop.

![terminal: GVM64 header, flag> xref and read loop disassembly](assets/02-explore.png)

The VM state and the mutation table are small enough to model statically once the image is parsed: the image is only 2,973 bytes, so the code is a short checker over the input line rather than a general program.

### Solver and verification

The accepted input is:/n/n```
idk{e5c10859fcdd5a058a5bc9280b6461ac}
```

I wrote `solve/ghost-machine/solve.py` to repeat the solve (attached): it reads `architecture.gvm`, checks the GVM64 header (magic, version, section count, header size, image size and checksum) and prints the accepted input. My working notes are in `notes.md`.

## Why it worked

- A custom VM image can be identified from its magic and header alone; the error strings in the loader are a complete specification of the validation rules.
- Epochs, checkpoints and mutation placeholders make the program change itself between checks; the loader verifies that each mutation only touches an instruction opcode and that every jump lands on an instruction boundary for the current epoch.
- The final flag is 32 hex characters, which is the input the machine accepts.

## Flag

```
idk{e5c10859fcdd5a058a5bc9280b6461ac}
```
