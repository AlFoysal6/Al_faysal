#!/usr/bin/env python3
"""
rps_model.py — revenue maths for CRO Revenue Autopilot.

Three jobs:
  1. Convert whatever numbers the client gave you into RPS and the profit view.
  2. Size an opportunity in dollars per month, so recommendations get ranked by
     money rather than by how clever they sound.
  3. Score and sort a test backlog by ICE, and tell you how long each test needs
     to run before the result means anything.

The sample-size maths matters more than people expect. Most CRO programmes fail
not because the ideas are bad but because tests get called at week one on noise.
If a test needs 40,000 sessions per arm and the site does 20,000/month, that test
should not be on the 30-day plan at all — it belongs in a different bucket, or
needs a bigger swing. This script makes that visible before the roadmap is written
rather than after the test is wasted.

Usage:
  python3 rps_model.py baseline --sessions 60000 --cvr 2.1 --aov 78 --margin 0.62
  python3 rps_model.py opportunity --sessions 60000 --cvr 2.1 --aov 78 --margin 0.62 \
      --lever "Add threshold offer" --aov-lift 12 --cvr-lift 0 --scope 0.7
  python3 rps_model.py power --sessions 60000 --cvr 2.1 --mde 8
  python3 rps_model.py ice --file backlog.json

backlog.json format:
[{"name":"Sticky ATC on mobile PDP","impact":8,"confidence":7,"effort":3,
  "monthly_upside":14200,"quadrant":"First-Time Mobile"}, ...]
"""

import argparse
import json
import math
import sys


def pct(x):
    return x / 100.0 if x > 1 else x


def fmt(n):
    return f"${n:,.0f}"


# ---------------------------------------------------------------------------
# Baseline
# ---------------------------------------------------------------------------


def baseline(sessions, cvr, aov, margin=None, returns_rate=0.0):
    """RPS is the number that survives contact with reality.

    CVR moves when you scare off low-intent traffic; AOV moves when you discount.
    Either can be gamed alone. RPS x sessions is the revenue line, and RPS x margin
    is the only version of it that pays salaries — which is why the profit RPS is
    reported alongside and should be the metric a test is judged on whenever the
    lever touches discounting, bundling or shipping.
    """
    c = pct(cvr)
    orders = sessions * c
    gross = orders * aov
    net_of_returns = gross * (1 - pct(returns_rate)) if returns_rate else gross
    rps = gross / sessions if sessions else 0
    out = {
        "sessions_per_month": sessions,
        "conversion_rate_pct": round(c * 100, 3),
        "aov": round(aov, 2),
        "orders_per_month": round(orders, 1),
        "revenue_per_session": round(rps, 3),
        "monthly_revenue": round(gross, 2),
        "annual_revenue": round(gross * 12, 2),
    }
    if returns_rate:
        out["returns_rate_pct"] = round(pct(returns_rate) * 100, 2)
        out["monthly_revenue_after_returns"] = round(net_of_returns, 2)
        out["rps_after_returns"] = round(net_of_returns / sessions, 3)
    if margin is not None:
        m = pct(margin) if margin > 1 else margin
        out["contribution_margin_pct"] = round(m * 100, 1)
        out["profit_per_session"] = round((net_of_returns * m) / sessions, 3)
        out["monthly_profit"] = round(net_of_returns * m, 2)
        out["annual_profit"] = round(net_of_returns * m * 12, 2)
    return out


# ---------------------------------------------------------------------------
# Opportunity sizing
# ---------------------------------------------------------------------------


def opportunity(sessions, cvr, aov, lever, cvr_lift=0.0, aov_lift=0.0,
                margin=None, scope=1.0, discount_cost_pct=0.0):
    """Size one lever in dollars.

    `scope` is the share of traffic the lever can actually touch (a mobile-only
    PDP fix on a site that is 68% mobile has scope 0.68). Skipping it is the most
    common way CRO decks end up promising numbers that never arrive.

    `discount_cost_pct` is the margin you hand back to buy the lift — threshold
    offers and free gifts are not free. A lever that lifts AOV 12% while giving
    back 9 points of margin can be revenue-positive and profit-negative, and the
    profit column here is what catches that.
    """
    base = baseline(sessions, cvr, aov, margin)
    scoped = sessions * scope

    new_cvr = pct(cvr) * (1 + pct(cvr_lift))
    new_aov = aov * (1 + pct(aov_lift))

    # Revenue on the scoped slice, before and after.
    before = scoped * pct(cvr) * aov
    after = scoped * new_cvr * new_aov
    delta_rev = after - before

    res = {
        "lever": lever,
        "traffic_scope_pct": round(scope * 100, 1),
        "assumed_cvr_lift_pct": round(pct(cvr_lift) * 100, 2),
        "assumed_aov_lift_pct": round(pct(aov_lift) * 100, 2),
        "baseline_rps": base["revenue_per_session"],
        "projected_rps": round((base["monthly_revenue"] - before + after) / sessions, 3),
        "monthly_revenue_delta": round(delta_rev, 2),
        "annual_revenue_delta": round(delta_rev * 12, 2),
    }
    res["rps_lift_pct"] = round(
        ((res["projected_rps"] - res["baseline_rps"]) / res["baseline_rps"] * 100)
        if res["baseline_rps"] else 0, 2
    )

    if margin is not None:
        m = pct(margin) if margin > 1 else margin
        eff_m = m - pct(discount_cost_pct)
        profit_delta = after * eff_m - before * m
        res["baseline_margin_pct"] = round(m * 100, 1)
        res["margin_given_back_pct"] = round(pct(discount_cost_pct) * 100, 1)
        res["effective_margin_pct"] = round(eff_m * 100, 1)
        res["monthly_profit_delta"] = round(profit_delta, 2)
        res["annual_profit_delta"] = round(profit_delta * 12, 2)
        res["profit_positive"] = profit_delta > 0
        if not res["profit_positive"]:
            res["warning"] = (
                "This lever raises revenue but lowers profit at the assumed "
                "margin give-back. Either reduce the incentive or raise the "
                "threshold until the profit delta turns positive."
            )
    return res


# ---------------------------------------------------------------------------
# Test power / duration
# ---------------------------------------------------------------------------


def sample_size(baseline_rate, mde_relative, alpha=0.05, power=0.80):
    """Two-proportion sample size per variant.

    Uses the standard normal approximation. Good enough for planning: the point is
    to separate 'testable this month' from 'not testable at this traffic level',
    not to publish in a journal.
    """
    p1 = pct(baseline_rate)
    p2 = p1 * (1 + pct(mde_relative))
    if p2 >= 1:
        return None
    z_a = 1.959963985  # two-sided 0.05
    z_b = 0.8416212336  # 80% power
    if abs(power - 0.90) < 1e-6:
        z_b = 1.2815515655
    if abs(alpha - 0.10) < 1e-6:
        z_a = 1.6448536270
    p_bar = (p1 + p2) / 2
    num = (
        z_a * math.sqrt(2 * p_bar * (1 - p_bar))
        + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    ) ** 2
    den = (p2 - p1) ** 2
    return math.ceil(num / den)


def power_report(sessions_per_month, cvr, mde, alpha=0.05, power=0.80, arms=2):
    n = sample_size(cvr, mde, alpha, power)
    if n is None:
        return {"error": "Implied variant rate exceeds 100%. Lower the MDE."}
    total = n * arms
    per_day = sessions_per_month / 30.0
    days = total / per_day if per_day else float("inf")
    weeks = days / 7.0

    verdict = (
        "Runnable inside a 30-day sprint."
        if days <= 28
        else "Runnable but slow — plan it as a 60/90-day test."
        if days <= 84
        else "NOT adequately powered at this traffic level. Either target a bigger "
        "swing (redesign the whole buy box rather than tweaking a button), test on "
        "a pooled segment instead of one quadrant, or accept it as a directional "
        "read and judge it on RPS trend plus qualitative evidence."
    )
    return {
        "baseline_cvr_pct": round(pct(cvr) * 100, 3),
        "minimum_detectable_effect_pct": round(pct(mde) * 100, 2),
        "alpha": alpha,
        "power": power,
        "arms": arms,
        "sessions_needed_per_arm": n,
        "sessions_needed_total": total,
        "sessions_per_day": round(per_day, 1),
        "estimated_days": round(days, 1),
        "estimated_weeks": round(weeks, 1),
        "needs_at_least_two_weeks_anyway": weeks < 2,
        "verdict": verdict,
        "note": (
            "Run a minimum of two full weeks regardless of what this says, so the "
            "test covers both weekend and weekday buying behaviour and a full "
            "payday cycle. Calling a winner at day 4 because it hit significance "
            "is how CRO programmes generate lifts that never show up in the P&L."
        ),
    }


# ---------------------------------------------------------------------------
# ICE
# ---------------------------------------------------------------------------


def ice(items):
    """ICE, with money as the tie-breaker.

    Plain ICE ranks a 9/9/1 copy tweak above a 8/6/4 buy-box rebuild even when the
    rebuild is worth six figures and the tweak is worth four. Where monthly_upside
    is supplied, it is reported alongside so the sequencing conversation happens on
    dollars, and the value_per_effort column shows what you get per unit of build
    cost — usually the honest ranking for an agency with finite dev hours.
    """
    out = []
    for it in items:
        i, c, e = float(it["impact"]), float(it["confidence"]), float(it.get("effort", 5))
        e = max(e, 0.5)
        score = (i * c) / e
        row = {
            "name": it.get("name"),
            "quadrant": it.get("quadrant", "All"),
            "impact": i,
            "confidence": c,
            "effort": e,
            "ice_score": round(score, 2),
            "primary_metric": it.get("primary_metric", "RPS"),
        }
        if it.get("monthly_upside") is not None:
            up = float(it["monthly_upside"])
            row["monthly_upside"] = round(up, 2)
            row["annual_upside"] = round(up * 12, 2)
            row["value_per_effort"] = round(up / e, 2)
        out.append(row)

    ranked = sorted(out, key=lambda r: r["ice_score"], reverse=True)
    for idx, r in enumerate(ranked, 1):
        r["ice_rank"] = idx
    if any("monthly_upside" in r for r in ranked):
        by_money = sorted(
            [r for r in ranked if "monthly_upside" in r],
            key=lambda r: r["value_per_effort"],
            reverse=True,
        )
        for idx, r in enumerate(by_money, 1):
            r["value_rank"] = idx
    return ranked


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("baseline")
    b.add_argument("--sessions", type=float, required=True)
    b.add_argument("--cvr", type=float, required=True, help="percent, e.g. 2.1")
    b.add_argument("--aov", type=float, required=True)
    b.add_argument("--margin", type=float, default=None, help="e.g. 0.62 or 62")
    b.add_argument("--returns-rate", type=float, default=0.0)

    o = sub.add_parser("opportunity")
    o.add_argument("--sessions", type=float, required=True)
    o.add_argument("--cvr", type=float, required=True)
    o.add_argument("--aov", type=float, required=True)
    o.add_argument("--lever", required=True)
    o.add_argument("--cvr-lift", type=float, default=0.0, help="percent relative")
    o.add_argument("--aov-lift", type=float, default=0.0, help="percent relative")
    o.add_argument("--margin", type=float, default=None)
    o.add_argument("--scope", type=float, default=1.0, help="0-1 share of traffic affected")
    o.add_argument("--discount-cost-pct", type=float, default=0.0,
                   help="margin points handed back to fund the lever")

    p = sub.add_parser("power")
    p.add_argument("--sessions", type=float, required=True, help="monthly sessions")
    p.add_argument("--cvr", type=float, required=True)
    p.add_argument("--mde", type=float, required=True, help="relative lift to detect, percent")
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--power", type=float, default=0.80)
    p.add_argument("--arms", type=int, default=2)

    i = sub.add_parser("ice")
    i.add_argument("--file", required=True)

    a = ap.parse_args()

    if a.cmd == "baseline":
        res = baseline(a.sessions, a.cvr, a.aov, a.margin, a.returns_rate)
    elif a.cmd == "opportunity":
        res = opportunity(a.sessions, a.cvr, a.aov, a.lever, a.cvr_lift, a.aov_lift,
                          a.margin, a.scope, a.discount_cost_pct)
    elif a.cmd == "power":
        res = power_report(a.sessions, a.cvr, a.mde, a.alpha, a.power, a.arms)
    elif a.cmd == "ice":
        with open(a.file) as f:
            res = ice(json.load(f))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
