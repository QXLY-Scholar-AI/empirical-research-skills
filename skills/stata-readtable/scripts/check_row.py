"""Check one untransformed coefficient with a symmetric two-sided Wald interval."""
import argparse
import json
import math
from scipy.stats import norm, t


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--b", type=float, required=True)
    parser.add_argument("--se", type=float, required=True)
    ref = parser.add_mutually_exclusive_group(required=True)
    ref.add_argument("--df", type=float, help="Actual denominator degrees of freedom")
    ref.add_argument("--z", action="store_true", help="Use normal reference")
    parser.add_argument("--level", type=float, default=95)
    parser.add_argument("--null", type=float, default=0)
    parser.add_argument("--change", type=float, default=1, help="Simple linear term only")
    a = parser.parse_args()
    if not all(math.isfinite(v) for v in vars(a).values() if v is not None):
        parser.error("Inputs must be finite.")
    if a.se <= 0 or (a.df is not None and a.df <= 0) or not 0 < a.level < 100:
        parser.error("Need SE > 0, df > 0 and level in (0, 100).")
    dist = norm if a.z else t(a.df)
    stat = (a.b - a.null) / a.se
    p = 2 * dist.sf(abs(stat))
    critical = dist.isf((100 - a.level) / 200)
    lo, hi = a.b - critical * a.se, a.b + critical * a.se
    bounds = sorted([a.change * lo, a.change * hi])
    numbers = [stat, p, critical, lo, hi, *bounds, a.change*a.b, abs(a.change)*a.se]
    if not all(math.isfinite(x) for x in numbers):
        parser.error("Outside numerical range.")
    print(json.dumps({"inputs": vars(a), ("z" if a.z else "t"): stat,
                      "p_two_sided": p if p else "below numerical precision",
                      "critical": critical, "coefficient_ci": [lo, hi],
                      "linear_difference": a.change * a.b,
                      "difference_se": abs(a.change) * a.se,
                      "difference_ci": bounds}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
