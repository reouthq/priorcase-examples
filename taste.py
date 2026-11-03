"""Three past moments that look like Bitcoin right now, and what followed each.

No key and no account: /v1/search answers k=3 to anyone, twenty times a day per
address. Everything larger needs a free key from https://priorcase.com/account

    python3 taste.py
    python3 taste.py ETH
"""

import json
import sys
import urllib.request

ASSET = sys.argv[1] if len(sys.argv) > 1 else "BTC"
URL = f"https://priorcase.com/v1/search?asset={ASSET}&k=3"


def main() -> None:
    with urllib.request.urlopen(URL, timeout=30) as answer:
        found = json.load(answer)

    print(f"{'when (UTC)':<18}{'likeness':>9}{'next 24h':>10}")
    for match in found["matches"]:
        moment = match["moment"]
        after = moment.get("after") or {}
        when = moment["time"][:16].replace("T", " ")
        print(f"{when:<18}{match['similarity']:>9.3f}{after.get('ret_24h_pct', 0.0):>9.2f}%")

    # Read this before reading anything into the set. `alike` is how many past
    # moments were close enough to be candidates at all; a handful means the
    # question is unusual, not that the answer is strong. `range_median_pct` is
    # how widely their outcomes spread — the spread is the answer, and there is
    # no row at the end averaging them.
    quality = found["quality"]
    print()
    print(f"{quality['alike']} moments were alike enough to be candidates.")
    print(f"Their outcomes spread {quality['range_median_pct']:.1f}% at the median.")


if __name__ == "__main__":
    main()
