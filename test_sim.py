#!/usr/bin/env python3
"""Sim tests for pf-calculator (no server, no LLM).

Run: python3 test_sim.py
"""
import sys

import pf_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    # (a) Rs 10,000 PF wages, statutory ceiling
    r = pf_engine.build(pf_engine.parse_inputs(
        {"basic_da": 10000, "months": 12}))
    m = r["monthly"]
    check("a: employee 1200", m["employee_epf_12pct"] == 1200, str(m))
    check("a: employer EPF 367", m["employer_epf_3_67pct"] == 367, str(m))
    check("a: EPS 833", m["employer_eps_8_33pct"] == 833, str(m))
    check("a: EDLI 50", m["employer_edli_0_5pct"] == 50, str(m))
    check("a: admin 50", m["employer_admin_0_5pct"] == 50, str(m))
    check("a: EPF credit 1567", m["epf_account_credit"] == 1567, str(m))
    check("a: annual employee 14400",
          r["annual"]["employee_epf"] == 14400, str(r["annual"]))
    check("a: mandatory", r["mandatory_coverage"] is True)
    check("a: ceiling 25000", r["wage_ceiling"] == 25000)
    # (b) Rs 25,000 — at the ceiling: EPS max 2082.50
    r = pf_engine.build(pf_engine.parse_inputs(
        {"basic_da": 25000, "months": 12}))
    m = r["monthly"]
    check("b: employee 3000", m["employee_epf_12pct"] == 3000, str(m))
    check("b: EPS 2082.50", m["employer_eps_8_33pct"] == 2082.5, str(m))
    check("b: employer EPF 917.50", m["employer_epf_3_67pct"] == 917.5,
          str(m))
    check("b: EDLI 125", m["employer_edli_0_5pct"] == 125, str(m))
    check("b: credit 3917.50", m["epf_account_credit"] == 3917.5, str(m))
    # (c) Rs 40,000 statutory -> capped at 25,000, same as (b)
    r = pf_engine.build(pf_engine.parse_inputs(
        {"basic_da": 40000, "months": 12}))
    check("c: capped == 25000 case",
          r["monthly"]["employee_epf_12pct"] == 3000, str(r["monthly"]))
    check("c: not mandatory", r["mandatory_coverage"] is False)
    # (d) Rs 40,000 full (voluntary) -> 12% of full, EPS still capped
    r = pf_engine.build(pf_engine.parse_inputs(
        {"basic_da": 40000, "months": 12, "ceiling_mode": "full"}))
    m = r["monthly"]
    check("d: employee 4800", m["employee_epf_12pct"] == 4800, str(m))
    check("d: EPS still 2082.50", m["employer_eps_8_33pct"] == 2082.5,
          str(m))
    check("d: employer EPF 2717.50",
          m["employer_epf_3_67pct"] == 2717.5, str(m))
    check("d: credit 7517.50", m["epf_account_credit"] == 7517.5, str(m))
    # (e) 1-month projection at 8.25%: 1567 * (1 + 0.0825/12)
    r = pf_engine.build(pf_engine.parse_inputs(
        {"basic_da": 10000, "months": 1}))
    check("e: 1-mo projection 1577.77",
          abs(r["projection"]["projected_corpus"] - 1577.77) < 0.01,
          str(r["projection"]))
    check("e: contributions 1567",
          r["projection"]["contributions_only"] == 1567)
    # (f) 12-month projection exceeds contributions
    r = pf_engine.build(pf_engine.parse_inputs(
        {"basic_da": 10000, "months": 12}))
    check("f: projection > contributions",
          r["projection"]["projected_corpus"]
          > r["projection"]["contributions_only"])
    check("f: interest earned > 0",
          r["projection"]["interest_earned"] > 0)
    # validation
    for bad, why in [
            ({"basic_da": -5}, "negative wages"),
            ({"basic_da": 10000, "months": 0}, "months 0"),
            ({"basic_da": 10000, "interest_rate": 25}, "rate 25%"),
            ({"basic_da": 10000, "ceiling_mode": "none"},
             "bad mode"),
            ("not a dict", "non-dict payload"),
    ]:
        try:
            pf_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders
    r = pf_engine.build(pf_engine.parse_inputs(
        {"basic_da": 25000, "months": 12}))
    md = pf_engine.export_text(r, "md")
    check("export md has 2,082.50", "2,082.50" in md, md[:300])
    check("export md has ceiling note", "S.O. 5109(E)" in md)
    txt = pf_engine.export_text(r, "txt")
    check("export txt has 3,000.00", "3,000.00" in txt)

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
