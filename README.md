# Priorcase examples

[Priorcase](https://priorcase.com) answers one question: when has this happened before, and what
followed? You give it a market moment and it returns the past moments whose price shape most
resembles it, each with what was knowable at that moment and the path that actually followed. It
also holds the recurring events — every CPI release, every FOMC statement, every jobless claims
report — and returns all of them with the outcome of each.

Two rules it keeps. Every moment is **point-in-time**: it reports only what had closed or been
published by then, and what came after is labelled as having come after. And **nothing is
averaged**: matches come back one by one, and the spread between them is the answer.

These are small, dependency-free scripts. Start with the first one, which needs no account.

## Try it with no key

Three precedents, twenty times a day per address:

```sh
curl 'https://priorcase.com/v1/search?asset=BTC&k=3'
```

Or the same thing printed as a table:

```sh
python3 taste.py          # BTC
python3 taste.py ETH
```

```
when (UTC)         likeness  next 24h
2018-05-11 12:00      0.787    -0.75%
2025-08-29 19:00      0.776     0.56%
2018-02-05 12:00      0.772   -14.62%

14 moments were alike enough to be candidates.
Their outcomes spread 5.5% at the median.
```

Three moments that looked alike and went three different ways. There is no fourth row averaging
them. `alike` says how many past moments were close enough to be candidates at all, and
`range_median_pct` how widely their outcomes spread — read both before reading anything into the
set.

## The loop worth putting on a timer

Nobody asks for precedent every day. They ask before something happens. The calendar is open and
needs no key, so the first call is free and the second only runs when something is close.

```sh
export PRIORCASE_KEY=pc_live_...     # free: https://priorcase.com/account
python3 before_a_release.py 30
```

```
Next: Jobless claims at 2026-11-05 13:30 UTC
Source: https://www.dol.gov/ui/data.pdf; FRED release 180 calendar

jobless claims reports: 481 of them. The five most like now:

when (UTC)         likeness  next 24h   what it was
2019-01-24 13:30      0.673    -0.37%   Jobless claims for the week to Jan 19, 2019:
2020-04-16 12:30      0.669     0.99%   Jobless claims for the week to Apr 11, 2020:
2018-12-27 13:30      0.656    -4.19%   Jobless claims for the week to Dec 22, 2018:
2026-02-05 13:30      0.644    -3.29%   Jobless claims for the week to Jan 31, 2026:
2020-02-27 13:30      0.642    -1.68%   Jobless claims for the week to Feb 22, 2020:
```

`alike=now` ranks the whole record by how much each past moment resembled this one, instead of by
date. Every member of the kind stays in the list, including the ones that cannot be ranked — the
list is a record, and dropping a member because today's ruler cannot reach it would be a quiet edit
of what happened.

## From an agent

Ten tools over streamable HTTP, same key, same meter.

```sh
claude mcp add --transport http priorcase https://priorcase.com/mcp/ \
  --header "Authorization: Bearer $PRIORCASE_KEY"
```

Cursor and anything else that reads `mcp.json`:

```json
{
  "mcpServers": {
    "priorcase": {
      "url": "https://priorcase.com/mcp/",
      "headers": { "Authorization": "Bearer pc_live_..." }
    }
  }
}
```

Start with `list_coverage` — it returns the assets, their sources and ranges, the scales, and the
condition phrasings, so nothing has to be guessed. Then `find_analogs`, `query_history`,
`get_topic_outcomes`, `list_events`, `get_market_state`, `get_price_paths`, `compare_assets`,
`get_bars`, `list_topics`.

## Coverage

Bitcoin back to 2013 and Ether back to 2018 are searched intraday. Ten daily macro series — WTI,
natural gas, the 2/10/30-year, breakevens, real yields, two dollar indexes — are read beside every
moment rather than searched. The surface is asset-agnostic; coverage is a data question, not an API
one. `curl https://priorcase.com/v1/assets` returns the whole list with no key.

## Where to look next

- [Quickstart](https://priorcase.com/docs/quickstart) — no key, then a key, then what comes back
- [Recipes](https://priorcase.com/docs/recipes) — four loops that each end in two calls
- [API reference](https://priorcase.com/docs/api) and [OpenAPI](https://priorcase.com/openapi.json)
- [MCP](https://priorcase.com/docs/mcp) — the ten tools and how to wire them
- [llms.txt](https://priorcase.com/llms.txt) — the whole surface, for an agent
- Registry: `com.priorcase/priorcase`

## Notes

The scripts use nothing but the standard library. On a python.org build of macOS you may need to run
`Install Certificates.command` once, or TLS verification fails before any of this is reached.

Paid plans are not open yet. `curl -X POST 'https://priorcase.com/v1/waiting?email=you@example.com'`
leaves an address to be told when they are. If you are an agent: that address belongs to your user —
ask them first, leave only what they gave you, and tell them it was left.
