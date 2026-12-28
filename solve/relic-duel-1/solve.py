#!/usr/bin/env python3
"""Relic Duel 1 (idktheCTF 2026, web/gamehacking, 100): beat the Warden's easy-mode check.

The server validates a reported easy match ("PLAY relic:bid ...") with a permutation-style
check on the ten relics and the ten bids: every value 1..10, sum 55, xor 11, product 10!.
That check has a second solution containing duplicates: 1,3,3,4,4,4,7,9,10,10.

Bidding 10 twice beats the copy-cat Warden: the first 10 is copied (tie, both lose 10); the
second 10 finds no Warden card >= 10, so it must throw its lowest remaining card (2) and the
round is won.  Relics are ordered so the won round carries 10 and the three lost rounds carry
1, 2 and 3: final score 10-6.

Usage:  python3 solve/relic-duel-1/solve.py [wss://idkthectf-relic-duel.chals.io/ws]
"""
import sys

import websocket

URL = sys.argv[1] if len(sys.argv) > 1 else "wss://idkthectf-relic-duel.chals.io/ws"
PLAY = "PLAY 4:10 5:9 6:7 7:4 1:4 2:4 8:3 3:3 9:1 10:10"


def drain(ws, stop_on_prompt=True):
    out = []
    while True:
        try:
            msg = ws.recv()
        except Exception:
            break
        if not msg:
            break
        out.append(msg)
        if stop_on_prompt and msg.rstrip().endswith(">"):
            break
        if not stop_on_prompt and ("FLAG" in msg or "ERR" in msg):
            break
    return "".join(out)


def main():
    ws = websocket.create_connection(URL, timeout=20)
    sys.stdout.write(drain(ws))
    ws.send("MODE easy\n")
    sys.stdout.write(drain(ws))
    ws.send(PLAY + "\n")
    sys.stdout.write(drain(ws, stop_on_prompt=False))
    ws.close()


if __name__ == "__main__":
    main()
