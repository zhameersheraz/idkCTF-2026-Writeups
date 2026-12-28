#!/usr/bin/env python3
"""Bad Ledger: validate records, de-duplicate accepted IDs, sum balances."""
import re
import sys

PATTERN = re.compile(
    rb'([A-Z0-9]{1,12})\|([a-z][a-z0-9_]{0,15})\|(0|-?[1-9][0-9]*)\|(0|[1-9][0-9]*)'
)


def main():
    lines = sys.stdin.buffer.read().split(b'\n')
    n = int(lines[0])
    seen = set()
    balances = {}
    for line in lines[1:n + 1]:
        m = PATTERN.fullmatch(line.rstrip(b'\r'))
        if not m:
            continue
        tx, account, amount, check = m.groups()
        value = int(amount)
        if not -1000000 <= value <= 1000000:
            continue
        if sum(tx + b':' + account + b':' + amount) % 997 != int(check):
            continue
        if tx in seen:
            continue
        seen.add(tx)
        balances[account] = balances.get(account, 0) + value
    for account in sorted(balances):
        print(account.decode(), balances[account])


if __name__ == "__main__":
    main()
