#!/usr/bin/env python3
"""M1cro$oft - idktheCTF 2026 - solver / verifier.

The handout (m1crosoft.xlsx) is a clocked logic circuit flattened into one
sheet:

  * rows 29..720   master D flip-flops
  * rows 721..1412 slave D flip-flops (their outputs are the state bits Q0..Q691)
  * rows 1413..15678 combinational gates: NOT, NAND, NOR
  * column J (J22:J3703) is a 3682-entry ROM of 3-bit symbols

The sheet's clock (B18) advances 162 ticks per frame.  The master latches load
the next state at MOD(B18,162) >= 83 and the slave latches copy the master at
MOD(B18,162) < 78, so the circuit advances one state transition per 162-tick
frame.  The ROM feeds one symbol per frame into the receiver:

  * symbol bit 2 (B25) is the valid flag (0 = sync / idle)
  * symbol bit 1 (B26) is lane A, symbol bit 0 (B27) is lane B
  * the LANE input (B28) picks which lane bit is sampled

64 frames of 57 symbols (one 0 sync + 56 data bits) make 64 seven-byte packets.
Each packet carries a frame index in byte 5 and a CRC-8 (poly 0x07) in byte 6.
The 64 route characters in B15 select the lane for each of the 64 frames.

With the right 64-character A/B route the receiver fills its 32-byte buffer,
drains it on frames 3650..3681 (D20 = B724 = 1, byte on D18 = B725..B732) and
the sheet joins the captured hex digits in SESSION (B10).

The route below was recovered with a SAT model of this netlist (64 route bits
as unknowns, capture condition as the target).  This script re-extracts the
netlist from the workbook, replays the route and prints the captured bytes.

Usage:
    python3 solve.py [--no-check] [route]
"""
import os
import re
import sys
import zipfile
import collections
import xml.etree.ElementTree as ET

import numpy as np

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

# Recovered route: 64 frames, one lane per frame ('A' = sample B26, 'B' = B27).
ROUTE = "AAAAAAABABAAAAABBBABAABBBBBBBBBBABBABABBBBABBAABAAABBAABBBABABBB"

# Capture window (spreadsheet clock values B18 for frames 3650..3681).
CAPTURE_FRAMES = range(3650, 3682)
FRAMES = 3682


def load_cells(xlsx_path):
    with zipfile.ZipFile(xlsx_path) as z:
        xml = z.read("xl/worksheets/sheet1.xml")
    root = ET.fromstring(xml)
    cells = {}
    for row in root.find(NS + "sheetData").findall(NS + "row"):
        for c in row.findall(NS + "c"):
            ref = c.get("r")
            f = c.find(NS + "f")
            v = c.find(NS + "v")
            isel = c.find(NS + "is")
            text = "".join(t.text or "" for t in isel.iter(NS + "t")) if isel is not None else None
            cells[ref] = (f.text if f is not None else None,
                          v.text if v is not None else None, text)
    return cells


def row_of(ref):
    return int(re.search(r"\d+", ref).group(0))


class Netlist:
    def __init__(self, xlsx_path):
        cells = load_cells(xlsx_path)
        self.cells = cells
        self.master = {}  # master row -> combinational D input row
        self.gates = {}   # gate row -> (kind, (input rows...))

        for r in range(29, 721):
            f = cells["B%d" % r][0]
            m = re.search(r">=83\),(B\d+),B%d\)\)$" % r, f)
            assert m, (r, f)
            self.master[r] = row_of(m.group(1))

        for r in range(721, 1413):
            f = cells["B%d" % r][0]
            m = re.search(r"<78\),(B\d+),B%d\)\)$" % r, f)
            assert m, (r, f)
            assert row_of(m.group(1)) == r - 692  # slave copies master B(r-692)

        for r in range(1413, 15679):
            f = cells["B%d" % r][0]
            m = re.fullmatch(r"--NOT\((B\d+)\)", f)
            if m:
                self.gates[r] = ("NOT", (row_of(m.group(1)),))
                continue
            m = re.fullmatch(r"--NOT\(AND\((B\d+),(B\d+)\)\)", f)
            if m:
                self.gates[r] = ("NAND", (row_of(m.group(1)), row_of(m.group(2))))
                continue
            m = re.fullmatch(r"--NOT\(OR\((B\d+),(B\d+)\)\)", f)
            if m:
                self.gates[r] = ("NOR", (row_of(m.group(1)), row_of(m.group(2))))
                continue
            raise ValueError((r, f))

        self.rom = []
        for r in range(22, 3704):
            v = cells["J%d" % r][1]
            self.rom.append(int(v) if v not in (None, "") else 0)

        self._build_levels()

    def _build_levels(self):
        gates = self.gates
        indeg = {r: 0 for r in gates}
        users = collections.defaultdict(list)
        for r, (kind, ins) in gates.items():
            for i in ins:
                if i in gates:
                    indeg[r] += 1
                    users[i].append(r)
        q = sorted(r for r in gates if indeg[r] == 0)
        levels = {}
        order = []
        head = 0
        while head < len(q):
            r = q[head]
            head += 1
            order.append(r)
            levels[r] = max([levels[i] + 1 for i in gates[r][1] if i in levels], default=0)
            for u in users[r]:
                indeg[u] -= 1
                if indeg[u] == 0:
                    q.append(u)
        assert len(order) == len(gates)

        self.levels = []
        for lv in range(max(levels.values()) + 1):
            rows = [r for r in gates if levels[r] == lv]
            nots = [(r, gates[r][1][0]) for r in rows if gates[r][0] == "NOT"]
            nands = [(r, gates[r][1][0], gates[r][1][1]) for r in rows if gates[r][0] == "NAND"]
            nors = [(r, gates[r][1][0], gates[r][1][1]) for r in rows if gates[r][0] == "NOR"]
            self.levels.append((
                np.array([x[0] for x in nots], dtype=np.int32),
                np.array([x[1] for x in nots], dtype=np.int32),
                np.array([x[0] for x in nands], dtype=np.int32),
                np.array([x[1] for x in nands], dtype=np.int32),
                np.array([x[2] for x in nands], dtype=np.int32),
                np.array([x[0] for x in nors], dtype=np.int32),
                np.array([x[1] for x in nors], dtype=np.int32),
                np.array([x[2] for x in nors], dtype=np.int32),
            ))

        self.maxrow = 15678
        master_rows = sorted(self.master)
        self.master_src = np.array([self.master[r] for r in master_rows], dtype=np.int32)

    def eval_frame(self, v, state):
        """Combinational evaluation for one 162-tick frame; returns the next state."""
        v[721:1413] = state
        for (no, na, ndo, nda, ndb, nro, nra, nrb) in self.levels:
            if len(no):
                v[no] = 1 - v[na]
            if len(ndo):
                v[ndo] = 1 - (v[nda] & v[ndb])
            if len(nro):
                v[nro] = 1 - (v[nra] | v[nrb])
        return v[self.master_src].copy()


def lane_for_frame(route, k):
    """B28: route character selected by INT((INT(B18/162)-1)/57)+1."""
    idx = min(64, max(1, (k - 1) // 57 + 1))
    return 1 if route[idx - 1] == "B" else 0


def crc8(data):
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def decode_frame(symbols, lane):
    """57 symbols (sync 0 + 56 data symbols) -> 7 bytes for the chosen lane."""
    bits = [((v >> 1) & 1) if lane == 0 else (v & 1) for v in symbols[1:]]
    out = bytearray()
    for i in range(0, 56, 8):
        byte = 0
        for bit in bits[i:i + 8]:
            byte = (byte << 1) | bit
        out.append(byte)
    return bytes(out)


def run(xlsx_path, route):
    nl = Netlist(xlsx_path)
    n_gates = len(nl.gates)
    n_not = sum(1 for k, _ in nl.gates.values() if k == "NOT")
    n_nand = sum(1 for k, _ in nl.gates.values() if k == "NAND")
    n_nor = sum(1 for k, _ in nl.gates.values() if k == "NOR")
    print("workbook : %s (sheet Terminal, %d cells)" % (os.path.basename(xlsx_path), len(nl.cells)))
    print("netlist  : 692 flip-flops, %d gates (%d NAND, %d NOR, %d NOT), ROM %d symbols"
          % (n_gates, n_nand, n_nor, n_not, len(nl.rom)))
    print("route    : %s" % route)

    # Show how the first ROM frame decodes on both lanes.
    f0 = nl.rom[0:57]
    for lane, label in ((0, "A"), (1, "B")):
        fr = decode_frame(f0, lane)
        print("frame 0 lane %s: %s  index=%02d  crc8=%02x (%s)"
              % (label, " ".join("%02x" % b for b in fr), fr[5], fr[6],
                 "ok" if crc8(fr[:6]) == fr[6] else "bad"))

    v = np.zeros(nl.maxrow + 1, dtype=np.uint8)
    state = np.zeros(692, dtype=np.uint8)  # Q0..Q691 = slave rows B721..B1412
    ok = err = 0
    captured = []
    drain = False

    for k in range(FRAMES):
        # Inputs for 162-tick frame k (B24..B28).
        v[24] = 1 if k == 0 else 0                      # first frame reset flag
        sym = nl.rom[k - 1] if 1 <= k <= 3681 else 0    # B20 = INDEX(J22:J3703, k)
        v[25] = (sym >> 2) & 1                          # symbol valid
        v[26] = (sym >> 1) & 1                          # lane A bit
        v[27] = sym & 1                                 # lane B bit
        v[28] = lane_for_frame(route, k)                # B28 LANE

        # Outputs are the first 20 state bits (slave rows B721..B740).
        e18, e19 = int(state[1]), int(state[2])         # FRAME OK / FRAME ERROR
        d20 = int(state[3])                             # B724: captured-byte strobe
        byte = int(sum(int(state[4 + i]) << i for i in range(8)))  # D18 = B725..B732
        f18 = int(state[12])                            # DRAIN
        f19 = int(sum(int(state[13 + i]) << i for i in range(7)))

        if e18:
            ok += 1
        if e19:
            err += 1
        if k in CAPTURE_FRAMES and d20 == 1:
            captured.append(byte)
        if k == 3649:
            print("frame 3649: FRAME OK #%d, DRAIN=%d" % (f19, f18))
        if k in CAPTURE_FRAMES and f18:
            drain = True

        state = nl.eval_frame(v, state)

    print("frames 0..3681: %d FRAME OK, %d FRAME ERROR, drain=%s" % (ok, err, drain))
    print("frames 3650..3681: %d/32 bytes captured (D20=1)" % len(captured))
    hexstr = "".join("%02x" % b for b in captured)
    print("SESSION  : %s" % hexstr)
    flag = "idk{%s}" % hexstr
    print("flag     : %s" % flag)
    return captured, flag


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    xlsx = os.path.join(here, "m1crosoft.xlsx")
    args = sys.argv[1:]
    check = True
    if args and args[0] == "--no-check":
        check = False
        args = args[1:]
    route = args[0].strip() if args else ROUTE
    if len(route) != 64 or set(route) - {"A", "B"}:
        sys.exit("route must be 64 characters of A/B")
    captured, flag = run(xlsx, route)
    if not check:
        return
    expected = "791e4da650212d4b62bcf3e3775643945cfafb0338933f8edae8ba9e83c0034f"
    if len(captured) != 32 or "".join("%02x" % b for b in captured) != expected:
        sys.exit("capture does not match the expected 32 bytes")
    print("check    : 32 bytes match, flag verified locally")


if __name__ == "__main__":
    main()
