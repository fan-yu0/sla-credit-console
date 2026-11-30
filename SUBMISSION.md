# Portal submission draft

## Category

Builder -> Projects

## Contribution date

2026-11-24

## Title

SLA Uptime Credit Console

## One-line summary

Validator-backed SLA claims console that turns public incident evidence into deterministic service-credit decisions.

## Description

SLA Uptime Credit Console is a complete GenLayer application for machine-to-machine service agreements. Buyers register a vendor status page, uptime target, and an explicit inclusive billing interval; anyone can run a consensus assessment. Validators independently fetch the public report and agree on both the period it actually covers and its downtime. Deterministic contract code verifies coverage matches the registered interval, computes uptime, and maps the shortfall to a frozen 10%, 25%, or 50% monthly-fee credit schedule. Mismatched or unknown coverage, unreadable or contradictory reports, and impossible downtime route to human review. The console handles wallet signing, StudioNet switching, finalization, execution-result checks, and fresh public reads. It displays measured uptime, credit, reported coverage, evidence consistency, the fixed policy table, and the live is_credit_owed result. The repository includes the adjudicator contract source, 18 direct-mode contract tests covering matching, mismatched and unknown coverage, a responsive frontend, documentation, and GitHub Pages deployment.

## Usage step 1

Open the live console and inspect `nw-2026-11c` without connecting a wallet.

## Expected verification result

The sample shows Tier 1 credit, 9980 bps uptime, 86 downtime minutes of 43200, matched 2026-11-01..2026-11-30 coverage, 1000 bps credit, consistent evidence, and credit owed = yes. A reviewer can connect any EIP-1193 wallet, register a unique SLA claim, and run a new finalized assessment on gasless StudioNet.

## Links

- Website: https://fan-yu0.github.io/sla-credit-console/
- Repository: https://github.com/fan-yu0/sla-credit-console
- Contract: https://explorer-studio.genlayer.com/address/0xBa500e539f8a27b8d9ad3a08dBb8F8cDb617aA9a
- Contract source: https://github.com/fan-yu0/sla-credit-console/blob/master/contracts/sla_credit_adjudicator.py
- Required evidence: https://github.com/fan-yu0/sla-credit-console

## Submission status

- Contract tests: `python -m pytest tests/direct -q` covers matching, mismatched and
  unknown report coverage.
- `npm run check`: lint clean, frontend tests passed, production build successful.
- Live verification on 2026-11-30: claim `nw-2026-11c` returned decision 2 (Tier 1),
  9980 bps uptime, 86 downtime minutes of 43200, coverage status 1 (matched), 1000 bps
  credit, and `is_credit_owed = true`.
- Portal Projects form filled and left ready for interactive reCAPTCHA and final
  submission confirmation on 2026-11-24. Screenshot:
  `../artifacts/sla_project_form_ready.png`.
- Submitted successfully on 2026-11-24 and visible in **My submissions** as
  **SLA Uptime Credit Console**, category **Projects**, status **Pending review**.
