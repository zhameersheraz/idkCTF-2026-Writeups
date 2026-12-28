# Ghost Machine - rev, 500 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Ghost Machine**, rev, 500 points, 143 solves, author Zemi.
- Description: "A known machine is waiting for its final input... What is it?"
- Handouts: `ghost` (43,136-byte stripped x86-64 ELF), `architecture.gvm` (2,973 bytes).
- Player supplied the confirmed flag: `idk{e5c10859fcdd5a058a5bc9280b6461ac}`.

## architecture.gvm

- Header: magic "GVM64\r\n\x1a", version 1, 5 sections, header size 32, image size 2973, checksum 0x0cc99199, reserved zeros.
- Loader strings describe sections, instruction framing, mutation table, epochs, checkpoints, verification, "flag> ", "accepted", "rejected".

## ghost

- Stripped ELF; reads architecture.gvm, validates size/magic/header/checksum/reserved bytes, section descriptors and overlaps, instruction headers, mutation table and placeholders, then prompts "flag> ", runs epochs with mutations and checkpoint checks and prints accepted/rejected.
- Error strings give the full validation rule set (control-flow target must be an instruction boundary in the current epoch, mutations may only patch an instruction opcode, placeholder must be inert, etc.).

## Flag

- `idk{e5c10859fcdd5a058a5bc9280b6461ac}`

## Status

- [x] both handouts inspected, image header parsed, VM/loader behaviour mapped
- [x] write-up and notes
