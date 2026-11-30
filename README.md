# SLA Uptime Credit Console

A complete GenLayer application for machine-to-machine service-level agreements.
Buyers register a public vendor status page, required uptime, and an explicit
inclusive billing interval; anyone can trigger a validator-backed assessment and
price the resulting service credit. A report that covers a different interval, or
whose interval cannot be determined, routes to human review.

**Live app:** https://fan-yu0.github.io/sla-credit-console/

## Live contract and sample

- StudioNet contract: [`0xBa500e539f8a27b8d9ad3a08dBb8F8cDb617aA9a`](https://explorer-studio.genlayer.com/address/0xBa500e539f8a27b8d9ad3a08dBb8F8cDb617aA9a)
- Contract source: [`contracts/sla_credit_adjudicator.py`](./contracts/sla_credit_adjudicator.py)
- 18 direct-mode contract tests: [`tests/direct`](./tests/direct)
- Deploy transaction: `0x8117c5462ea4dd53e73f5addb45a67e166289f5a50c8c80caae59231cc455de1`
- Live claim `nw-2026-11c`: report coverage `2026-11-01..2026-11-30` matched the
  registered interval, 86 minutes down in a 30-day period, 99.80% measured uptime
  against a 99.90% target, Tier 1 credit of 10% of the monthly fee.
- Assessment transaction: `0x15ee43b5998f1e49df485a21c2a27b589a7619a54304c59d08e7d0d304a7d3a3`

## Use it

Public reads require no wallet. Connect an EIP-1193 wallet for writes; the app adds
or switches to gasless GenLayer StudioNet (chain ID 61999).

1. Register a unique claim ID, vendor name, public HTTPS status URL, uptime target in
   basis points, and an inclusive billing interval (start and end date). The contract
   derives the day count on-chain; the caller cannot supply a conflicting day count.
2. Inspect an existing claim or select **Assess claim**. Every validator independently
   re-reads the status page and extracts both its actual coverage and downtime before
   consensus. Matching, mismatched, and unknown coverage are checked deterministically.
3. The contract computes uptime and applies the frozen `sla-credit-v1` schedule:
   no credit, 10%, 25%, or 50% of the monthly fee. Unclear evidence routes to human review.
4. Inspect the verdict, uptime, credit, evidence summary, and `is_credit_owed` result.

## Development

```sh
npm ci
npm run check
npm run dev
npm run deploy
```

React, TypeScript, Vite, `genlayer-js`, and Lucide icons. No backend or custody service.
Writes verify transaction finalization and execution results rather than trusting a
submitted hash. Optional overrides are documented in `.env.example`.

## Contract tests

The submitted repository includes the adjudicator source, its policy example, and
the direct-mode test suite. From this directory:

```sh
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
python -m pytest tests/direct -q
```

The suite covers matching coverage, mismatched coverage, unknown and partial coverage,
unreadable sources, contradictory reports, downtime beyond the interval, leap-day
interval derivation, and invalid calendar dates.
