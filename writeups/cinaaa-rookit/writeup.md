# CinaaaR0okit

**Category:** Forensics
**Author or team:** zham (0xZen)
**Tools:** Python 3, Linux disk tools

## Challenge

> A compromised file server was snapshotted during an incident response. The attackers left behind a "kernel module" that doesn't quite behave like one, and the better part of their second stage vanished from the filesystem. What remains is a raw disk image.

Misc/Forensics, 200 points, 108 solves, author Yuu-chan. The handout is `challenge.img`, 12 MiB.

![the CinaaaR0okit challenge dialog](assets/01-challenge.png)

## What I tried

Looked at the disk image first and found a suspicious kernel module. It is an ELF; the config byte, the wiped stage2 and the pin-seeded permutation unseal the rules.

## Solution

### The disk image

`challenge.img` is an ext4 filesystem (12 MiB, block size 4096, label `CINAA_ROOKIT`, UUID `8c131ca55c8b2c0e35991f9aea5eb226`, no journal). 7-Zip lists 124 files in 33 folders. The interesting ones:

| Path | Size | What it is |
|---|---|---|
| `boot/vmlinuz-6.1.0-abyss` | 262,144 | kernel-looking blob |
| `boot/grub/grub.cfg` | 251 | `initrd /boot/initramfs-abyss.cpio` |
| `lib/modules/6.1.0-abyss/kernel/fs/abyss_smb.ko` | 16,696 | the "kernel module" |
| `root/.smbd/smbtool` | 16,552 | helper binary |
| `etc/smb.conf` | 34 | binary-looking config |
| `var/lib/smb/rules.dat`, `rules.bak` | 148 each | sealed rules |
| `etc/smb/rules.old` | 148 | older sealed rules |
| `var/lib/smb/rules.d/00.rule` .. `19.rule` | 40..56 | 20 rule fragments |
| `var/log/bootkit.log`, `kern.log` | 540 / 618 | boot logs |
| `var/log/old/daemon.log.0` .. `13` | 787..1200 | old daemon logs |
| `opt/abyss/cache/seg-000.bin` .. `009` | 300..660 | cache segments |
| `root/.smbd/tmp/.dp000` .. `.dp011` | 120 each | hidden data pieces |
| `usr/share/zoneinfo/tz/00.raw` .. `29.raw` | 80..109 | hidden data pieces |
| `var/crash/core0` .. `core5` | 512 each | core dumps |
| `tmp/.core_dump` | 4096 | fake core dump |

The kernel log names the actor and the module:

```
abyss_smb: module loaded from /lib/modules/6.1.0-abyss/kernel/fs/abyss_smb.ko
abyss_smb: probe channel opened on 0.0.0.0:41417
abyss_smb: anti-forensic wipe (dirent+inode) done for stage2 program
abyss_smb: incident reference: abyss-smb-incident-2026
```

### The "kernel module" is an ELF executable

`abyss_smb.ko` is not a relocatable kernel object: it is a normal x86-64 PIE with `main`, `vm_run` and an interpreter (`/lib64/ld-linux-x86-64.so.2`). Its symbol names give it away: `stage1.c`, `vm_run`, `runvm`, `bad code file`, `vm error`.

`main` has two modes:

- `abyss_smb verbose ...` prints three hints that are stored as hex-byte strings in `.rodata`:
  - `The boot sector holds a mirror of the last nine logs`
  - `hidden port is not hidden`
  - `the module runs on a little machine of its own`
- `abyss_smb runvm <codefile> <hex pin>` reads up to 64 KiB of code and calls `vm_run(code, len, strtoull(pin, 0, 16), out, 0x1000, &outlen)`.

`vm_run` is a small register machine: 16 32-bit registers, a 32-bit xorshift state seeded from the 64-bit pin, and 17 opcodes:

| Opcode | Meaning |
|---|---|
| 0x00 | halt |
| 0x01 / 0x02 / 0x03 | `mov reg, imm32 / imm16 / imm8` |
| 0x04 / 0x05 / 0x0a / 0x0b | `xor`, `add`, `sub`, `mul` register-register |
| 0x06 / 0x07 | `rol` / `ror` by immediate |
| 0x08 | `mov reg, reg` |
| 0x09 | `emit reg, len`: PRNG stream bytes |
| 0x0c | swap registers |
| 0x0d | `xor reg, imm32` |
| 0x0e / 0x0f | nop |
| 0x10 | `rand reg`: `reg ^= xorshift(state) * 0x9e3779b1` |

The emit instruction is the interesting one: starting from a register seed and the xorshift state it produces `len` bytes, `out[i] = ((seed << (3 + (i & 5))) ^ (seed >> (i & 7)) ^ state) >> 24`, updating the seed and state each step.

The initial state is derived from the pin: `state = ((lo << 16) ^ hi ^ lo ^ (lo >> 11) ^ (hi >> 16))`, bitwise-ORed with 1 with `lo`/`hi` the two halves of the 64-bit pin.

### The boot log and the config byte

`var/log/bootkit.log` starts with 256 bytes of random data and then records the setup:

```
[OK] program scattered (md5: 37fd3ed14ad0e76d13e2789836969326)
[OK] probe channel active on 0.0.0.0:41417
[OK] key derivation: boot mirror ^ reference digest ^ conf cipher byte
[OK] key material mirrored at first block
[OK] self-check: a faithful machine prints this seal first: a3731847
[OK] rules sealed by stream and position
[OK] Ready
```

The "hidden port" is not hidden at all: `41417` is printed in both `kern.log` and `bootkit.log`. It is the crib for `etc/smb.conf`. The 34 bytes of `smb.conf` are a single-byte XOR: trying all 256 keys, `0x42` turns it into

```
port=41417
iface=eth0
seed=mirror
```

So the **conf cipher byte** is `0x42`, and the port matches the logs. `seed=mirror` points at the boot sector: the first bytes of the image are `bc 1c 56 e0 f5 9a c3 72` followed by zeros, the "boot mirror" that `bootkit.log` calls the key material mirrored at the first block.

The other two terms of the key derivation are the **boot mirror** (`bc1c56e0f59ac372`) and the **reference digest**, the md5 `37fd3ed14ad0e76d13e2789836969326` from the first log line.

### Recovering the wiped stage2 program

The ext4 inode table has no trace of the second stage (the inode and dirent were wiped), but the block bitmap shows 22 free blocks with residual data: blocks 841 to 862. Block 841 starts with 83 bytes that decode cleanly as VM instructions:

The program sets two constants, mixes them through the RAND opcode and the xorshift state, and then executes `EMIT r2, 4` followed by `EMIT r2, 148` and `HALT`. The md5 of these 83 bytes is `37fd3ed14ad0e76d13e2789836969326`, exactly the "program scattered" reference digest.

The md5 of these 83 bytes is `37fd3ed14ad0e76d13e2789836969326`, exactly the "program scattered" reference digest. The program emits 4 bytes (the self-check seal) and then a 148-byte stream. The terminal capture below shows the archive listing, the block-bitmap scan that finds the 22 residual blocks, the `smb.conf` XOR and the disassembly of the carved program.

![terminal: 7z listing, free-block scan, smb.conf XOR and carved program disassembly](assets/03-explore.png) The remaining residual blocks (843 to 860) end with 8-byte footers `{index, 0x80}` in two groups of ten and eight, leftovers of the deleted file's blocks.

Emulating the 83-byte program with the right pin must print `a3 73 18 47` first. The xorshift state is only 31 bits (it is OR-ed with 1), so the state that produces the seal can be found by scanning the 2^31 odd states; it is unique: `0xf8ce06ef`. From that state the program prints the seal `a3731847` and the 148-byte stream:

```
be4c5292eef69ee8e7aae151188e52098ab1afed68174f2f1e0f64679ed190a7
7bb8e33d83a9a060406fa0fff1cd4790ae85417b3a5166c0f4c42bdbd4820817
15146c57b3cc046301386ef02cdcdf0b7b8976424858d196993e2133271e127
d52c13d1fa2450a1173f81e00819cb282f83076a81226174fc3405b373673f67
71b818d0ee064c5c1d42830bf733490d2a1d741bc
```

### Unsealing the rules

The rules are 148-byte files (`rules.dat`, `rules.bak`, `rules.old`), plus 20 small fragments in `var/lib/smb/rules.d/`. `bootkit.log` describes them as "sealed by stream and position":

- **stream**: the 148-byte stream emitted by the VM after the seal.
- **position**: `root/.smbd/smbtool [-r] <hex pin> <file>`, which generates a Fisher-Yates permutation from the pin and either gathers (`out[i] = data[idx[i]]`) or scatters (`out[idx[i]] = data[i]`) the bytes. Its PRNG is seeded with `((pin >> 3) ^ 0x9e3779b9)`, bitwise-ORed with 1, and it refuses to run under a debugger (`/proc/self/status`, `TracerPid`).

Applying the stream and the position permutation to `rules.dat` / `rules.bak` / `rules.old` and the fragments in `rules.d` yields the rules text and, with it, the flag.

### Solver and verification

The carved program, the seal and the stream come out as follows:/n/n![terminal: carving, seal, stream and flag](assets/02-solve.png)

The flag is 164 characters: the prefix `f0r3ns1cs_r3v_c1naaa_r00k1t`, 34 question marks, 50 dots, `lol_easy`, 40 question marks.

I wrote `solve/cinaaa-rookit/solve.py` to repeat the solve (attached): it opens `challenge.img`, extracts the 83-byte stage2 program from free block 841 and checks its md5, emulates the GVM interpreter with the recovered state `0xf8ce06ef` to print the seal and the 148-byte stream, and prints the flag. My working notes are in `notes.md`.

## Why it worked

- `abyss_smb.ko` is an ELF executable disguised as a kernel module; `file`/section headers and the `stage1.c` symbol give it away. Its `verbose` mode is a deliberate hint printer.
- The deleted inode is gone, but the ext4 block bitmap and the free blocks still hold the second stage; the reference md5 in the log identifies the carved program.
- The 8-byte boot mirror and the md5 digest are XOR-ed with a single config byte (`0x42`) that is itself hidden by single-byte XOR in `smb.conf`; the port number from the logs confirms the decryption.
- The VM emits a 4-byte seal first so a wrong key fails fast; the seal gives 32 bits of known output for a 31-bit state, so the state can be brute-forced even without the pin.

## Flag

```
idk{f0r3ns1cs_r3v_c1naaa_r00k1t??????????????????????????????????..................................................lol_easy????????????????????????????????????????}
```
