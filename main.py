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
"""

import os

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


def main() -> None:
    assert 1 <= len(ENTRY) <= 280, f"entry is {len(ENTRY)} chars"
    assert ENTRY.count("$") == 1, "entry must carry exactly one price"
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ENTRY)
    print(ENTRY)


if __name__ == "__main__":
    main()
