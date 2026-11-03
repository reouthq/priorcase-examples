"""What is due next, and what happened the last time each one of its kind landed.

Two calls. The first is the calendar and needs no key, so an agent can run it on
a timer and only reach for the second when something is close.

    export PRIORCASE_KEY=pc_live_...
    python3 before_a_release.py            # look 30 days ahead
    python3 before_a_release.py 7          # look a week ahead
"""

import json
import os
import sys
import urllib.parse
import urllib.request

BASE = "https://priorcase.com"
KEY = os.environ.get("PRIORCASE_KEY", "")
DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 30


def ask(path: str, keyed: bool = False) -> dict:
    request = urllib.request.Request(BASE + path)
    if keyed:
        if not KEY:
            sys.exit("Set PRIORCASE_KEY. A free one: https://priorcase.com/account")
        request.add_header("Authorization", f"Bearer {KEY}")
    with urllib.request.urlopen(request, timeout=60) as answer:
        return json.load(answer)


def main() -> None:
    ahead = ask(f"/v1/events/upcoming?limit=1&days={DAYS}")["events"]
    if not ahead:
        print(f"Nothing scheduled in the next {DAYS} days.")
        return

    event = ahead[0]
    print(f"Next: {event['name']} at {event['known_at'][:16].replace('T', ' ')} UTC")
    print(f"Source: {event['source']}")

    # A scheduled event carries only its kind until it lands: the calendar is
    # public in advance, what the release will say is not.
    topics = event.get("topics") or []
    if not topics:
        print("No topic on it, so there is no record to line up.")
        return

    # `alike=now` ranks the record by how much each past moment resembled this
    # one, instead of by date. Every member of the kind stays in the list.
    topic = topics[0]
    record = ask(f"/v1/after/{urllib.parse.quote(topic)}?asset=BTC&alike=now", keyed=True)
    items = record["items"]
    print()
    print(f"{record['topic']['label']}: {len(items)} of them. The five most like now:")
    print()
    print(f"{'when (UTC)':<18}{'likeness':>9}{'next 24h':>10}   what it was")
    for item in items[:5]:
        moment = item["moment"]
        after = moment.get("after") or {}
        when = item["event"]["known_at"][:16].replace("T", " ")
        alike = item.get("similarity") or moment.get("similarity") or 0.0
        print(
            f"{when:<18}{alike:>9.3f}{after.get('ret_24h_pct', 0.0):>9.2f}%"
            f"   {item['event']['name'][:44]}"
        )


if __name__ == "__main__":
    main()
