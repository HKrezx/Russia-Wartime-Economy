"""Reconstruct B01 from aggregate moments using the Python standard library."""

import json
import math
from pathlib import Path


def symmetric(values):
    """Expand a three-by-three symmetric matrix stored by lower rows."""
    a, b, c, d, e, f = values
    return [[a, b, d], [b, c, e], [d, e, f]]


def dot(x, y):
    return math.fsum(a * b for a, b in zip(x, y))


def solve(a, b):
    """Cholesky solve for a positive definite Gram matrix."""
    n = len(b)
    l = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            v = a[i][j] - dot(l[i][:j], l[j][:j])
            l[i][j] = math.sqrt(v) if i == j else v / l[j][j]
    z = [0.0] * n
    for i in range(n):
        z[i] = (b[i] - dot(l[i], z)) / l[i][i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (z[i] - sum(l[j][i] * x[j] for j in range(i + 1, n))) / l[i][i]
    return x


def critical(df):
    """Central 95% Student cut-off by integrating cos(theta)**(df-1).

    Under t = sqrt(df) tan(theta), the density is proportional to this power.
    Integration by parts gives a recurrence in steps of two.
    """
    def integral(angle):
        s, c = math.sin(angle), math.cos(angle)
        lower, upper = angle, s
        for k in range(2, df):
            lower, upper = upper, (s * c ** (k - 1) + (k - 1) * lower) / k
        return upper

    left, right = 0.0, math.pi / 2
    target = 0.95 * integral(right)
    for _ in range(60):
        angle = (left + right) / 2
        if integral(angle) < target:
            left = angle
        else:
            right = angle
    return math.sqrt(df) * math.tan((left + right) / 2)


def near(value, expected, label):
    if not math.isclose(value, expected, abs_tol=1e-10, rel_tol=1e-10):
        raise ValueError(f"{label} mismatch: {value} vs {expected}")


def reconstruct(data):
    n = data["n"]
    if n != 44 or data["specification"] != "B01.HC3.Bartlett3.v1":
        raise ValueError("Unexpected calendar or specification")
    df = n - 3
    t = critical(df)
    near(t, 2.019540970441376, "t quantile")
    results = {}
    for geography in ("Russia", "Moscow"):
        group = data[geography]
        gram = symmetric(group["gram"])
        near(gram[0][0], n, "intercept")
        beta = solve(gram, group["cross"])[2]
        direction = solve(gram, [0.0, 0.0, 1.0])
        score = [symmetric(v) for v in group["hc3"]]
        if len(score) != 4:
            raise ValueError("Four score matrices required")
        variance = math.fsum(
            (1 - lag / 4) * dot(direction, [dot(row, direction) for row in a])
            for lag, a in enumerate(score)
        )
        se = math.sqrt(variance)
        lo, hi = beta - t * se, beta + t * se
        span = data["iqr_km2"] / 1000
        values = dict(beta=beta, se=se, lo=lo, hi=hi, t=t, df=df,
                      iqr_beta=span * beta, iqr_lo=span * lo, iqr_hi=span * hi,
                      press=score[0][0][0])
        for key in ("beta", "lo", "hi", "iqr_beta", "iqr_lo", "iqr_hi", "press"):
            near(values[key], group["reference"][key], geography + " " + key)
        results[geography] = values
    return results


def main():
    data = json.loads(Path(__file__).with_name("moments.json").read_text(encoding="utf-8"))
    results = reconstruct(data)
    print("B01 | 44 pairs | df = 41 | 95% diagnostic intervals | pp per 1,000 km²")
    for geography, r in results.items():
        print(f"{geography:8s}  beta {r['beta']:+.8f}  SE {r['se']:.8f}  "
              f"[{r['lo']:+.8f}, {r['hi']:+.8f}]  t {r['t']:.8f}")
        print(f"          IQR {r['iqr_beta']:+.8f}  "
              f"[{r['iqr_lo']:+.8f}, {r['iqr_hi']:+.8f}]  PRESS {r['press']:.8f}")
    print("PASS | aggregate reconstruction only")


if __name__ == "__main__":
    main()
