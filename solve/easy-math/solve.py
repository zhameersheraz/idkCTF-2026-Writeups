#!/usr/bin/env python3
"""Easy Math (idktheCTF, misc 50) - offline arithmetic check.

Clue:  2 + 3 = 10
Task:  22 + 33 = ?

The clue is false in base 10.  Read as a numeral in base b, "10" equals b,
so the equation says 2 + 3 = b and therefore b = 5.  Every numeral in the
puzzle is then a base-5 numeral (all digits, 2 and 3, are valid in base 5),
and 22_5 + 33_5 is the addition to perform.

This script is offline only: no network code, no platform access, no
submission.  Run it yourself with:

    python -u solve.py
"""


def parse_base5(s: str) -> int:
    """Convert a base-5 numeral to decimal, rejecting digits >= 5."""
    if not s or any(ch not in "01234" for ch in s):
        raise ValueError(f"{s!r} is not a valid base-5 numeral")
    value = 0
    for ch in s:
        value = value * 5 + int(ch)
    return value


def to_base5(n: int) -> str:
    """Convert a non-negative decimal integer to its base-5 numeral."""
    if n < 0:
        raise ValueError("negative value")
    if n == 0:
        return "0"
    digits = []
    while n:
        n, r = divmod(n, 5)
        digits.append(str(r))
    return "".join(reversed(digits))


def bases_where_clue_holds() -> list[int]:
    """Every base b in 2..36 in which 2 + 3 = 10 is a true equation."""
    hits = []
    for b in range(2, 37):
        if b <= 3:
            continue  # the digits 2 and 3 do not exist in base 2 or 3
        if 2 + 3 == b:  # "10" in base b has value b
            hits.append(b)
    return hits


def add_base5_columnwise(a: str, b: str) -> tuple[str, list[str]]:
    """Schoolbook addition in base 5, right to left, returning the carry trace."""
    width = max(len(a), len(b))
    a, b = a.rjust(width, "0"), b.rjust(width, "0")
    carry = 0
    out = []
    trace = []
    for da, db in zip(reversed(a), reversed(b)):
        total = int(da) + int(db) + carry
        carried_in = carry
        carry = total // 5
        out.append(str(total % 5))
        trace.append(
            f"{da} + {db}"
            + (f" + carry {carried_in}" if carried_in else "")
            + f" = {total}  ->  digit {total % 5}, carry {carry}"
        )
    if carry:
        out.append(str(carry))
    return "".join(reversed(out)), trace


def main() -> None:
    bases = bases_where_clue_holds()
    print("bases where 2 + 3 = 10 holds:", bases)
    assert bases == [5], "the clue should pin the base uniquely to 5"

    a_dec, b_dec = parse_base5("22"), parse_base5("33")
    total_dec = a_dec + b_dec
    print(f"22_5 = {a_dec}, 33_5 = {b_dec}, sum = {total_dec} (decimal) = {to_base5(total_dec)}_5")

    result, trace = add_base5_columnwise("22", "33")
    print("column-by-column in base 5:")
    for line in trace:
        print("  " + line)
    print(f"result: {result}_5")
    assert result == to_base5(total_dec) == "110"

    # Shown only to make the rejected reading explicit: decimal operands with a
    # base-5 answer would give 55 = 210_5.  It mixes bases in one equation.
    print("for contrast, 55 written in base 5 is", to_base5(55), "(mixed-base reading, rejected)")
    print("flag candidate: idk{" + result + "}")


if __name__ == "__main__":
    main()
