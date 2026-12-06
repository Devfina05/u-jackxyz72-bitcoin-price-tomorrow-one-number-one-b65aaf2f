#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason.

Writes a single exact Bitcoin price call, plus one sentence of reasoning,
to /output/entry.txt for make.fun's
"Bitcoin Price Tomorrow: One Number, One Reason" bounty.

The call is for the Binance BTC/USDT daily close at 00:00 UTC on
7 December 2026 (the day after the entry deadline).

The market, as observed on 6 December 2026 (~02:00 UTC):
  * Bitcoin fell from about $59,600 to about $43,000 in two days
    (daily closes near $59,600 on 2 Dec, $52,885 on 4 Dec, $45,365
    on 5 Dec), a ~28% capitulation flush.
  * The flush stalled at the $43,000 round number: the low printed
    near $43,042 and price bounced back above $43,300 within hours,
    i.e. buyers defended the round-number low.
  * The first overhead supply shelf sits at $44,500, the level the
    market broke down through during the flush.

The call: after a flush that violent, the tape is deeply oversold and
the round-number low is defended, so dip buyers plus short-covering
carry the close back up toward the shelf -- but not through it, since
sellers wait at the shelf itself. The target therefore stops just
short of the shelf: shelf minus a small margin.

No network is used: every input is a constant baked in at build time,
because the grading sandbox runs with no network.

Usage:
  python3 main.py            write /output/entry.txt (default mode)
  python3 main.py --verify   re-derive the call from the constants,
                             validate the entry, re-write the file and
                             print one verification line per check
"""

import argparse
import os
import re
import sys

# --- Observed market levels (USD), 6 December 2026 ~02:00 UTC --------
FLUSH_HIGH = 59_600   # where the two-day flush started (2 Dec area)
FLUSH_LOW = 43_042    # flush low, at the $43,000 round number
CURRENT = 43_345      # price while this call was written
SHELF = 44_500        # breakdown shelf: first overhead supply

# --- Derivation --------------------------------------------------------
# Drop of the flush, as a whole percent, for the reasoning sentence.
drop_pct = round((FLUSH_HIGH - FLUSH_LOW) / FLUSH_HIGH * 100)

# Target: the close recovers toward the shelf but stops short of it,
# where sellers wait. Margin of $320 keeps the call on the buy side
# of the shelf rather than betting on a break through it.
MARGIN_BELOW_SHELF = 320
target = SHELF - MARGIN_BELOW_SHELF  # 44,180

# --- The entry text ----------------------------------------------------
# Exactly one price, one sentence of reasoning, well under 280 chars.
ENTRY = (
    f"${target:,}. "
    f"After a {drop_pct}% two-day flush, buyers defended the "
    f"round-number low and short-covering lifts the close back "
    f"toward the {SHELF:,} breakdown shelf."
)

PRICE_RE = re.compile(r"\$(\d{1,3}(?:,\d{3})*)")


# --- Input validation --------------------------------------------------
def validate_levels() -> None:
    """Validate the baked-in market constants before any output."""
    for name, value in (
        ("FLUSH_HIGH", FLUSH_HIGH),
        ("FLUSH_LOW", FLUSH_LOW),
        ("CURRENT", CURRENT),
        ("SHELF", SHELF),
    ):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name} must be an int, got {value!r}")
        if value <= 0:
            raise ValueError(f"{name} must be positive, got {value}")
    if not FLUSH_LOW < FLUSH_HIGH:
        raise ValueError("FLUSH_LOW must be below FLUSH_HIGH")
    if not FLUSH_LOW <= CURRENT <= FLUSH_HIGH:
        raise ValueError("CURRENT must sit inside the flush range")
    if not 0 < drop_pct < 100:
        raise ValueError(f"drop_pct out of range: {drop_pct}")
    if not 0 < MARGIN_BELOW_SHELF < SHELF:
        raise ValueError("MARGIN_BELOW_SHELF out of range")
    if not FLUSH_LOW < target < SHELF:
        raise ValueError(
            f"target {target} must sit above the flush low and "
            f"below the shelf {SHELF}"
        )


def validate_entry(entry: str) -> list[str]:
    """Validate the entry text; return a list of failure messages."""
    failures: list[str] = []
    if not isinstance(entry, str) or not entry:
        failures.append("entry is empty")
        return failures
    if not 1 <= len(entry) <= 280:
        failures.append(f"entry is {len(entry)} chars, must be 1-280")
    prices = PRICE_RE.findall(entry)
    if len(prices) != 1:
        failures.append(f"entry must carry exactly one price, found {len(prices)}")
    elif int(prices[0].replace(",", "")) != target:
        failures.append(
            f"entry price ${prices[0]} does not match derived target ${target:,}"
        )
    if entry.count("$") != 1:
        failures.append(f"entry has {entry.count('$')} '$' signs, must be 1")
    if entry.count(".") < 1 or not entry.endswith("."):
        failures.append("entry must end with a full stop")
    return failures


def write_entry() -> str:
    """Write ENTRY to /output/entry.txt and return the path."""
    validate_levels()
    failures = validate_entry(ENTRY)
    if failures:
        raise ValueError("invalid entry: " + "; ".join(failures))
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ENTRY)
    return path


def verify() -> int:
    """Re-derive the call, validate it, rewrite the file, print checks."""
    try:
        validate_levels()
    except ValueError as exc:
        print(f"verify: levels FAIL: {exc}")
        return 1
    print(
        f"verify: levels OK "
        f"(flush {FLUSH_HIGH:,} -> {FLUSH_LOW:,}, current {CURRENT:,}, "
        f"shelf {SHELF:,})"
    )
    print(f"verify: drop {drop_pct}% within 0-100 OK")
    print(
        f"verify: target {target:,} == SHELF {SHELF:,} "
        f"- MARGIN {MARGIN_BELOW_SHELF} OK"
    )
    failures = validate_entry(ENTRY)
    if failures:
        for failure in failures:
            print(f"verify: entry FAIL: {failure}")
        return 1
    print(f"verify: entry length {len(ENTRY)} chars (<= 280) OK")
    print(f"verify: exactly one price (${target:,}) OK")
    path = write_entry()
    with open(path, encoding="utf-8") as fh:
        on_disk = fh.read()
    if on_disk != ENTRY:
        print("verify: entry.txt on disk does NOT match computed ENTRY FAIL")
        return 1
    print(f"verify: {path} matches computed ENTRY byte-for-byte OK")
    print(f"verify: {ENTRY}")
    print("verify: ALL CHECKS PASSED")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the Bitcoin price call to /output/entry.txt."
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="re-derive the call, validate it, and print verification lines",
    )
    args = parser.parse_args(argv)
    if args.verify:
        return verify()
    write_entry()
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
