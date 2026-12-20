"""Reproduce B01 from calendar observations, offline, using Python 3.9+."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
MONTHS = [f"{yr}-{mo:02}" for yr in range(2022, 2026) for mo in range(1, 13)][3:]
AREAS = ("Russia", "Moscow")
SPEC = "B01.OLS.HC3.Bartlett3.v1"


def check(ok, error):
    if not ok:
        raise ValueError(error)


def near(actual, expected, label):
    check(math.isclose(actual, expected, abs_tol=1e-10, rel_tol=1e-10),
          f"{label}: got {actual}, expected {expected}")


def load_csv(path, columns, months, fingerprint):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    reader = csv.reader(io.StringIO(raw.decode("utf-8")))
    check(next(reader, []) == columns, f"Unexpected columns in {path.name}")
    rows = list(reader)
    check(len(rows) == len(months), f"Wrong row count in {path.name}")
    values = []
    for row, month in zip(rows, months):
        check(len(row) == len(columns), f"Wrong field count for {month}")
        check(row[0] == month, f"Expected month {month} in {path.name}")
        nums = list(map(float, row[1:]))
        check(all(map(math.isfinite, nums)), f"Nonfinite value for {month}")
        values.append(nums)
    check(hashlib.sha256(raw).hexdigest() == fingerprint, f"Input vintage mismatch in {path.name}")
    return values


def inputs(folder, digest):
    balances = load_csv(folder / "balances.csv", ["month", "net_km2"], MONTHS[:-1],
                        digest["balances.csv"])
    prices = load_csv(folder / "inflation.csv", ["month", "russia_pct", "moscow_city_pct"],
                      MONTHS, digest["inflation.csv"])
    # Construct once, before deleting any pair. No lag ever bridges a deletion.
    return {geo: [(a[0] / 1000, prices[t][j], prices[t+1][j])
                  for t, a in enumerate(balances)] for j, geo in enumerate(AREAS)}


def dot(a, b):
    return math.fsum(x*y for x, y in zip(a, b))


def critical(df):
    """Two-sided 95% Student cut-off via t = sqrt(df) tan(theta)."""
    def mass(angle):
        s, c = math.sin(angle), math.cos(angle)
        lower, upper = angle, s
        for k in range(2, df):
            lower, upper = upper, (s*c**(k-1) + (k-1)*lower) / k
        return upper

    left, right = 0.0, math.pi / 2
    target = .95 * mass(right)
    for _ in range(60):
        angle = (left+right) / 2
        if mass(angle) < target:
            left = angle
        else:
            right = angle
    return math.sqrt(df) * math.tan((left+right) / 2)


def ols(rows):
    """Orthogonal projection on constant, centred lag and residualised area."""
    n = len(rows)
    x, lag, y = zip(*rows)
    mx, ml, my = (math.fsum(col)/n for col in (x, lag, y))
    z = [v-ml for v in lag]
    zz = dot(z, z)
    check(zz > 0, "Constant inflation lag")
    slope = dot(z, x)/zz
    u = [v-mx-slope*w for v, w in zip(x, z)]
    ss = dot(u, u)
    check(ss > 0, "Area has no independent variation")
    beta = dot(u, y)/ss
    rho = dot(z, y)/zz - beta*slope
    alpha = my - beta*mx - rho*ml
    leverage = [1/n + w*w/zz + q*q/ss for w, q in zip(z, u)]
    near(math.fsum(leverage), 3, "projection trace")
    check(all(0 <= h < 1 for h in leverage), "Undefined HC3 adjustment")
    residual = [y-alpha-beta*x-rho*l for x, l, y in rows]
    for v in ([1.0]*n, z, u):
        near(dot(residual, v), 0.0, "normal equations")
    return (alpha, rho, beta), residual, leverage, u, ss


def fit(rows):
    coef, error, h, u, ss = ols(rows)
    alpha, rho, beta = coef
    scores = [q*e/(ss*(1-v)) for q, e, v in zip(u, error, h)]
    # Observations are contiguous. One observation lag equals one calendar month.
    def se(order):
        var = dot(scores, scores) + 2*math.fsum(
            (1-k/(order+1))*dot(scores[k:], scores[:-k]) for k in range(1, order+1))
        return math.sqrt(var)
    df = len(rows)-3
    radius = critical(df)*se(3)
    estimates = dict(n=len(rows), df=df, alpha=alpha, rho=rho, beta=beta,
                     se=se(3), se1=se(1), se6=se(6), lo=beta-radius, hi=beta+radius)
    return estimates, error, h, [q*q/ss for q in u], ss


def quantile(values, p):
    x = sorted(values)
    i = p*(len(x)-1)
    j = math.floor(i)
    return x[j] + (i-j)*(x[j+1]-x[j])


def estimate(rows):
    r, residual, h, shares, ss = fit(rows)
    near(math.fsum(shares), 1, "partial sum-of-squares shares")
    peak = shares.index(max(shares))
    check(peak == h.index(max(h)) == 0, "Unexpected leverage or variation peak")
    deleted, influence, errors = [], [], []
    for j, (x, lag, y) in enumerate(rows):
        (a, rho, b), _, _, _, _ = ols(rows[:j] + rows[j+1:])
        pred_error = y - a - rho*lag - b*x
        near(pred_error, residual[j]/(1-h[j]), "deleted prediction error")
        deleted.append(b)
        errors.append(pred_error)
        influence.append(dict(area_month=MONTHS[j], inflation_month=MONTHS[j+1],
                              leverage=h[j], partial_share=shares[j], residual=residual[j],
                              omitted_beta=b))
    flips = [j for j, b in enumerate(deleted) if b*r["beta"] < 0]
    check(flips == [0] and r["beta"] > 0, "Unexpected sign sensitivity")
    check(max(h) >= .8 and r["lo"] < 0 < r["hi"], "Check interpretation against study plan")
    x = [v[0]*1000 for v in rows]
    q25, q75 = quantile(x, .25), quantile(x, .75)
    span = q75-q25
    r.update(hmax=max(h), share=max(shares), loo_min=min(deleted), loo_max=max(deleted),
             flips=len(flips), drop_first=deleted[0], press=dot(errors, errors),
             q25_km2=q25, q75_km2=q75, iqr_km2=span)
    for key in ("beta", "lo", "hi"):
        r["iqr_"+key] = r[key]*span/1000
    for name, section in (("early", rows[:35]), ("late", rows[-35:])):
        subset, _, _, _, subset_ss = fit(section)
        r[name+"_ss_ratio"] = subset_ss/ss
        r[name+"_beta"] = subset["beta"]
        if name == "late":
            r["late_width_ratio"] = (subset["hi"]-subset["lo"])/(r["hi"]-r["lo"])
    return dict(estimates=r, influence=influence)


def reproduce(folder=HERE):
    target = json.loads((folder/"reference.json").read_text(encoding="utf-8"))
    check(target["spec"] == SPEC, "Unexpected specification")
    data = inputs(folder, target["sha256_lf"])
    results = {geo: estimate(data[geo]) for geo in AREAS}
    for geo in AREAS:
        found = results[geo]["estimates"]
        expected = target["estimates"][geo]
        check(found.keys() == expected.keys(), f"Reference fields differ for {geo}")
        for key in found:
            near(found[key], expected[key], geo+" "+key)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print estimates and all 88 influence rows")
    args = parser.parse_args()
    results = reproduce()
    if args.json:
        print(json.dumps(results, sort_keys=True, indent=2, allow_nan=False))
        return
    print("B01 | OLS, 44 monthly pairs | percentage points per 1,000 km^2")
    for geo in AREAS:
        m = results[geo]["estimates"]
        print(f"{geo}: beta {m['beta']:+.8f}  SE {m['se']:.8f}  "
              f"95% diagnostic limits [{m['lo']:+.8f}, {m['hi']:+.8f}]")
        print(f"  April-May 2022: leverage {m['hmax']:.6f}, partial SS share {m['share']:.2%}, "
              f"slope without pair {m['drop_first']:+.8f}")
        print(f"  Interquartile span {m['iqr_km2']:.4f} km^2: {m['iqr_beta']:+.8f} pp "
              f"[{m['iqr_lo']:+.8f}, {m['iqr_hi']:+.8f}]")
        print(f"  Relative partial SS in two 35-pair windows: {m['early_ss_ratio']:.4%}, "
              f"{m['late_ss_ratio']:.4%}")
    print("PASS | both row-level baselines and deletion diagnostics | descriptive only")


if __name__ == "__main__":
    main()
