#!/usr/bin/env python3
"""PF (EPF/EPS/EDLI) Calculator — MY_apps #105.

Rules (verified 11 Nov 2026; see README for sources):
- Wage ceiling: Rs 25,000/month from 17 Sep 2026 (Gazette S.O. 5109(E),
  Ministry of Labour & Employment, under s.2(89) Code on Social Security
  2020, Ch. III). It was Rs 15,000/month from 1 Sep 2014 to 16 Sep 2026.
- Employee 12% of PF wages (basic + DA); employer 12% of PF wages,
  split 8.33% to EPS (pension, on wages up to the ceiling — max
  Rs 2,082.50/month at the Rs 25,000 ceiling) + 3.67% to EPF.
- Employer also pays EDLI 0.5% + admin charges 0.5% (min Rs 500/month
  per establishment — a per-establishment floor, NOT applied here).
- Mandatory coverage: establishments with 20+ employees; employees
  with PF wages up to the ceiling must be enrolled.
- Interest rate is user-editable (default 8.25% p.a., the EPFO-declared
  rate for FY 2025-26); future years are not yet declared.
- "Full wages (voluntary)" mode: contributions on full PF wages where
  the employer agrees; EPS stays capped at the ceiling, EDLI/admin
  stay on ceiling wages (verify with EPFO for voluntary cases).
- September 2026 is a split month (1-16 Sep on Rs 15,000, 17-30 Sep on
  Rs 25,000, single ECR) — this calculator uses the current ceiling
  and does NOT compute the split month.

Inputs are the user's own figures only; output is an estimate,
not legal or payroll advice — verify on epfindia.gov.in.
"""

CEILING = 25000.0
OLD_CEILING = 15000.0
EMPLOYEE_RATE = 0.12
EMPLOYER_RATE = 0.12
EPS_RATE = 0.0833
EPF_EMPLOYER_RATE = 0.0367
EDLI_RATE = 0.005
ADMIN_RATE = 0.005
DEFAULT_INTEREST = 8.25


def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n


def _int(value, field, minimum=None, maximum=None):
    n = _num(value, field, minimum=minimum, maximum=maximum)
    if n != int(n):
        raise ValueError("%s must be a whole number" % field)
    return int(n)


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    wages = _num(payload.get("basic_da"), "basic_da", minimum=0,
                 maximum=10000000)
    months = _int(payload.get("months", 12), "months", minimum=1,
                  maximum=600)
    rate = _num(payload.get("interest_rate", DEFAULT_INTEREST),
                "interest_rate", minimum=0, maximum=20)
    mode = str(payload.get("ceiling_mode", "statutory")).strip().lower()
    if mode not in ("statutory", "full"):
        raise ValueError("ceiling_mode must be 'statutory' or 'full'")
    return {"basic_da": wages, "months": months, "interest_rate": rate,
            "ceiling_mode": mode}


def build(inp):
    wages = inp["basic_da"]
    months = inp["months"]
    rate = inp["interest_rate"]
    full = inp["ceiling_mode"] == "full"
    capped = min(wages, CEILING)
    base = wages if full else capped
    employee = round(base * EMPLOYEE_RATE, 2)
    eps = round(capped * EPS_RATE, 2)
    employer_epf = round(base * EMPLOYER_RATE - eps, 2)
    edli = round(capped * EDLI_RATE, 2)
    admin = round(capped * ADMIN_RATE, 2)
    employer_total = round(employer_epf + eps + edli + admin, 2)
    epf_credit = round(employee + employer_epf, 2)  # what lands in EPF a/c
    monthly_total = round(employee + employer_total, 2)
    # Corpus projection: monthly EPF credit, interest on monthly running
    # balance at rate/12 per month (EPFO method, simplified: credit then
    # interest each month).
    balance = 0.0
    mrate = rate / 100.0 / 12.0
    for _ in range(months):
        balance = (balance + epf_credit) * (1.0 + mrate)
    projected = round(balance, 2)
    contributions_only = round(epf_credit * months, 2)
    interest_earned = round(projected - contributions_only, 2)
    mandatory = wages <= CEILING
    return {
        "title": "PF break-up — Rs %s PF wages/month (%s)"
                 % (_inr(wages),
                    "full wages, voluntary" if full else "statutory ceiling"),
        "inputs": {
            "basic_da": wages,
            "months": months,
            "interest_rate": rate,
            "ceiling_mode": inp["ceiling_mode"],
        },
        "wage_ceiling": CEILING,
        "capped_wages": capped,
        "mandatory_coverage": mandatory,
        "coverage_note": (
            "PF wages up to Rs 25,000/month: enrolment in EPF, EPS and "
            "EDLI is mandatory."
            if mandatory else
            "PF wages above the Rs 25,000 ceiling: mandatory only if the "
            "employee is already a PF member; otherwise enrolment on full "
            "wages is voluntary (employer + employee agreement). EPS stays "
            "capped at the ceiling in all cases."),
        "monthly": {
            "employee_epf_12pct": employee,
            "employer_epf_3_67pct": employer_epf,
            "employer_eps_8_33pct": eps,
            "employer_edli_0_5pct": edli,
            "employer_admin_0_5pct": admin,
            "employer_total": employer_total,
            "epf_account_credit": epf_credit,
            "total_monthly_cost": monthly_total,
        },
        "annual": {
            "months": months,
            "employee_epf": round(employee * months, 2),
            "employer_epf": round(employer_epf * months, 2),
            "employer_eps": round(eps * months, 2),
            "employer_edli": round(edli * months, 2),
            "employer_admin": round(admin * months, 2),
            "employer_total": round(employer_total * months, 2),
            "epf_account_credit": contributions_only,
            "total_cost": round(monthly_total * months, 2),
        },
        "projection": {
            "months": months,
            "interest_rate_pa": rate,
            "contributions_only": contributions_only,
            "interest_earned": interest_earned,
            "projected_corpus": projected,
            "method": "Monthly EPF credit added each month; interest at "
                      "%s%% p.a. on the monthly running balance "
                      "(EPFO method, simplified)." % _fmt_rate(rate),
        },
        "breakdown": [
            "Employee EPF (12%% of Rs %s): Rs %s/month"
            % (_inr(base), _inr(employee)),
            "Employer EPF (3.67%%): Rs %s/month" % _inr(employer_epf),
            "Employer EPS pension (8.33%% of capped Rs %s): Rs %s/month"
            % (_inr(capped), _inr(eps)),
            "Employer EDLI (0.5%%) + admin (0.5%%): Rs %s + Rs %s/month"
            % (_inr(edli), _inr(admin)),
            "EPF account credit: Rs %s/month; %d-month total Rs %s"
            % (_inr(epf_credit), months, _inr(contributions_only)),
            "Projected EPF corpus after %d months at %s%% p.a.: Rs %s"
            % (months, _fmt_rate(rate), _inr(projected)),
        ],
        "footnotes": [
            "Wage ceiling Rs 25,000/month from 17 Sep 2026 (S.O. 5109(E)); "
            "Rs 15,000 before that. Verify on epfindia.gov.in.",
            "Admin charges have a minimum of Rs 500/month per "
            "establishment — not applied to this per-employee figure.",
            "September 2026 is a split month (1–16 Sep on Rs 15,000, "
            "17–30 Sep on Rs 25,000) — this calculator uses the current "
            "ceiling and does not compute the split month.",
            "Interest rate is editable: the 8.25% default is the "
            "EPFO-declared rate for FY 2025-26 only; later years are not "
            "yet declared. Projection is an estimate, not a guarantee.",
            "Estimate only — not legal or payroll advice.",
        ],
    }


def _fmt_rate(rate):
    return ("%g" % rate)


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    m = result["monthly"]
    a = result["annual"]
    p = result["projection"]
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Wage ceiling:** Rs %s/month (from 17 Sep 2026)"
                     % _inr(result["wage_ceiling"]))
        lines.append("**Employee EPF (12%%):** Rs %s/month"
                     % _inr(m["employee_epf_12pct"]))
        lines.append("**Employer EPF (3.67%%):** Rs %s/month"
                     % _inr(m["employer_epf_3_67pct"]))
        lines.append("**Employer EPS (8.33%%):** Rs %s/month"
                     % _inr(m["employer_eps_8_33pct"]))
        lines.append("**Employer EDLI + admin:** Rs %s + Rs %s/month"
                     % (_inr(m["employer_edli_0_5pct"]),
                        _inr(m["employer_admin_0_5pct"])))
        lines.append("**EPF account credit:** Rs %s/month"
                     % _inr(m["epf_account_credit"]))
        lines.append("**%d-month EPF credit:** Rs %s"
                     % (a["months"], _inr(a["epf_account_credit"])))
        lines.append("**Projected corpus (%d months, %s%% p.a.):** Rs %s"
                     % (p["months"], _fmt_rate(p["interest_rate_pa"]),
                        _inr(p["projected_corpus"])))
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Wage ceiling: Rs %s/month"
                     % _inr(result["wage_ceiling"]))
        lines.append("Employee EPF (12%%): Rs %s/month"
                     % _inr(m["employee_epf_12pct"]))
        lines.append("Employer EPF (3.67%%): Rs %s/month"
                     % _inr(m["employer_epf_3_67pct"]))
        lines.append("Employer EPS (8.33%%): Rs %s/month"
                     % _inr(m["employer_eps_8_33pct"]))
        lines.append("Employer EDLI + admin: Rs %s + Rs %s/month"
                     % (_inr(m["employer_edli_0_5pct"]),
                        _inr(m["employer_admin_0_5pct"])))
        lines.append("EPF account credit: Rs %s/month"
                     % _inr(m["epf_account_credit"]))
        lines.append("%d-month EPF credit: Rs %s"
                     % (a["months"], _inr(a["epf_account_credit"])))
        lines.append("Projected corpus: Rs %s"
                     % _inr(p["projected_corpus"]))
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
