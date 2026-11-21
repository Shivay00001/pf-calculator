# PF Calculator (EPF / EPS / EDLI)

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Employee 12% + employer 12% (3.67% EPF + 8.33% EPS) on PF wages (basic + DA), wage ceiling Rs 25,000/month, plus employer EDLI 0.5% + admin 0.5%. Monthly + annual break-up and a corpus projection. **Estimate only — verify on epfindia.gov.in.**

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded. Results are estimates — verify on epfindia.gov.in / with a labour consultant.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- **Wage ceiling Rs 25,000/month from 17 Sep 2026** — Gazette notification S.O. 5109(E), Ministry of Labour and Employment, under s.2(89) of the Code on Social Security, 2020 (Chapter III), superseding S.O. 2702(E) of 29 May 2026. It was Rs 15,000/month from 1 Sep 2014 to 16 Sep 2026. **The brief's expected Rs 15,000 ceiling is out of date — this tool uses the current Rs 25,000 ceiling.**
- Employee 12% of PF wages; employer 12%, split 8.33% to EPS (pension, on wages up to the ceiling — max Rs 2,082.50/month at the Rs 25,000 ceiling) + 3.67% to EPF.
- Employer also pays EDLI 0.5% + administrative charges 0.5% (minimum Rs 500/month per establishment — a per-establishment floor, not applied to the per-employee figure).
- Mandatory coverage: establishments with 20+ employees; employees with PF wages up to the ceiling must be enrolled in EPF, EPS and EDLI.
- Interest rate is user-editable (default 8.25% p.a., the EPFO-declared rate for FY 2025-26); later years are not yet declared. Projection adds the monthly EPF credit each month and applies interest on the monthly running balance (EPFO method, simplified).
- "Full wages (voluntary)" mode: contributions on full PF wages where the employer agrees; EPS stays capped at the ceiling and EDLI/admin stay on ceiling wages (verify with EPFO for voluntary cases).
- September 2026 is a split month (1–16 Sep on Rs 15,000, 17–30 Sep on Rs 25,000, single ECR) — this calculator uses the current ceiling and does NOT compute the split month.
- The Code on Social Security, 2020 is in force from 21 Nov 2025; state rules are still being notified and existing schemes continue during the transition.

Sources (11 Nov 2026): Gazette of India, Extraordinary, Part II s.3(ii), S.O. 5109(E) dated 17 Sep 2026 — read in full at https://www.labour.gov.in/static/uploads/2026/09/2b0f1dbbd3769fc388416186ec145328.pdf ; EPFO, "Frequently Asked Questions: Revision of EPFO Statutory Wage Ceiling from Rs 15,000 to Rs 25,000" (epfindia.gov.in, via published FAQ summaries); EPF Scheme 1952 / EPS 1995 contribution split.