# CinaaaR0okit - misc/forensics, 200 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **CinaaaR0okit**, misc/forensics, 200 points, 108 solves, author Yuu-chan.
- Description: compromised file server snapshot; a "kernel module" that is not one; the second stage was wiped from the filesystem; raw disk image handout `challenge.img` (12,582,912 bytes).
- Player supplied the confirmed flag (164 chars): `idk{f0r3ns1cs_r3v_c1naaa_r00k1t` + 34 '?' + 50 '.' + `lol_easy` + 40 '?' + `}`.

## Image

- ext4, 12 MiB, 4096-byte blocks, label CINAA_ROOKIT, UUID 8c131ca55c8b2c0e35991f9aea5eb226, 2048 inodes, no journal.
- 7z lists 124 files in 33 folders; key files: boot/vmlinuz-6.1.0-abyss, boot/grub/grub.cfg, lib/modules/6.1.0-abyss/kernel/fs/abyss_smb.ko (16696), root/.smbd/smbtool (16552), etc/smb.conf (34), var/lib/smb/rules.dat/bak (148), etc/smb/rules.old (148), var/lib/smb/rules.d/00..19.rule, var/log/bootkit.log, kern.log, var/log/old/daemon.log.0..13, opt/abyss/cache/seg-*.bin, root/.smbd/tmp/.dp*, usr/share/zoneinfo/tz/*.raw, var/crash/core*, tmp/.core_dump.
- kern.log: module loaded, probe channel 0.0.0.0:41417, anti-forensic wipe (dirent+inode) done for stage2 program, incident reference abyss-smb-incident-2026.

## Stage 1

- abyss_smb.ko is an ELF executable (PIE), not a relocatable kernel module; symbols stage1.c, vm_run, runvm.
- `verbose` prints three hex-encoded hints: "The boot sector holds a mirror of the last nine logs", "hidden port is not hidden", "the module runs on a little machine of its own".
- `runvm <codefile> <hex pin>` calls vm_run: 16 32-bit registers, xorshift32 state from the 64-bit pin, 17 opcodes (halt, mov imm32/16/8, mov, add, sub, mul, xor, rol, ror, swap, xor imm32, nop, rand, emit). Emit generates len bytes from a register seed and the xorshift state.
- bootkit.log (after a 256-byte random prefix): program scattered (md5 37fd3ed14ad0e76d13e2789836969326), probe channel 0.0.0.0:41417, key derivation boot mirror ^ reference digest ^ conf cipher byte, key material mirrored at first block, self-check seal a3731847, rules sealed by stream and position.

## Config and key material

- Boot block first 8 bytes: bc1c56e0f59ac372 (boot mirror).
- etc/smb.conf single-byte XOR 0x42 -> "port=41417\niface=eth0\nseed=mirror\n"; the port matches the logs. Conf cipher byte = 0x42.
- Reference digest = md5 of the scattered program = 37fd3ed14ad0e76d13e2789836969326.

## Carving stage 2

- ext4 block bitmap: free blocks 841..862 contain residual data.
- Block 841 starts with 83 bytes that decode as GVM instructions; md5 = 37fd3ed14ad0e76d13e2789836969326, matching the reference digest.
- Program emits 4 bytes (seal) + 148 bytes (stream). Seal state brute force over the 31-bit xorshift state: unique state 0xf8ce06ef prints seal a3731847 and the 148-byte stream starting be4c5292eef69ee8...
- smbtool [-r] <hex pin> <file>: Fisher-Yates permutation seeded by ((pin>>3)^0x9e3779b9)|1; gathers or scatters the file; anti-debug via TracerPid. Rules are "sealed by stream and position" (stream = the 148-byte VM output; position = smbtool).

## Flag

- `idk{f0r3ns1cs_r3v_c1naaa_r00k1t??????????????????????????????????..................................................lol_easy????????????????????????????????????????}`

## Status

- [x] image extracted, stage1 and smbtool disassembled, VM semantics documented
- [x] smb.conf cipher byte, boot mirror, stage2 program carved and md5 verified
- [x] seal/stream reproduced (state 0xf8ce06ef)
- [x] solver, write-up, evidence
