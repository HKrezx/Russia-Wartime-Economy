"""H18, K_imoex_month_return_candidate. Python 3.9+, offline, local data only.

Run: python3 -I -S -B optional/imoex.py /outside/repository/imoex_data.json
Supply an authorized, byte-identical Forecast Economy daily IMOEX export.
The version is identified by its SHA-256 digest below. A fresh export can
contain revisions or additional dates and will deliberately fail validation.
The script does not fetch, write or print index values or return series.
Use outputs in accordance with applicable permissions. See:
https://forecasteconomy.com/russia/indicator/imoex
https://www.moex.com/a7118
"""
import argparse
import csv
from datetime import date
import hashlib
import io
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "f0e2097b5a3c00b2030d576e513a922ee7c71a487fde99187b9e638eda3f8ce1"
BALANCES = "449964114ddb11b41b4d09d0d53ce40f69179fa22e09072f825e24e784184a86"
MONTHS = [f"{yr}-{mo:02d}" for yr in range(2022, 2026) for mo in range(1, 13)][3:]
# Student t, 97.5th percentile with 43 - 3 residual degrees of freedom.
T975_DF40 = 2.0210753903062733


def require(ok, message):
    if not ok:
        raise ValueError(message)


def closes(path):
    local = Path(path).resolve(strict=True)
    require(not local.is_relative_to(ROOT), "Keep licensed inputs outside the repository")
    require(local.is_file() and local.stat().st_size == 274359, "Expected the frozen Forecast Economy JSON")
    raw = local.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SNAPSHOT, "IMOEX snapshot mismatch")
    src = json.loads(raw)
    require(src["indicator"] == "imoex" and src["count"] == len(src["data"]), "Incorrect series")
    prices = {}
    seen = set()
    for entry in src["data"]:
        day = date.fromisoformat(entry["date"])
        month = day.isoformat()[:7]
        if month not in MONTHS:
            continue
        require(day not in seen, "Duplicate observation date")
        seen.add(day)
        value = float(entry["value"])
        require(math.isfinite(value) and value > 0, "Invalid index level")
        # Last observed date, without extrapolating to non-trading calendar days.
        if month not in prices or day > prices[month][0]:
            prices[month] = day, value
    require(sorted(prices) == MONTHS, "Incomplete April 2022 to December 2025 calendar")
    return [prices[m][1] for m in MONTHS]


def balances():
    raw = (ROOT / "baseline" / "balances.csv").read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(raw).hexdigest() == BALANCES, "Territorial input mismatch")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8")))
    require(reader.fieldnames == ["month", "net_km2"], "Unexpected territorial fields")
    rows = list(reader)
    require([r["month"] for r in rows] == MONTHS[:-1], "Incorrect balance calendar")
    x = [float(r["net_km2"]) for r in rows]
    require(all(map(math.isfinite, x)), "Nonfinite balance")
    return x


def fit(levels, area):
    # For June 2022 ... December 2025, regress the current log return on
    # a constant, the previous log return and the previous first difference
    # in monthly territorial balances, measured in thousands of km².
    returns = [100 * math.log(b / a) for a, b in zip(levels, levels[1:])]
    x = [(b - a) / 1000 for a, b in zip(area, area[1:])]
    y, z = returns[1:], returns[:-1]
    n = len(y)
    require(n == len(x) == len(z) == 43, "Unexpected sample size")

    def dot(u, v):
        return math.fsum(a * b for a, b in zip(u, v))

    def center(v):
        mean = math.fsum(v) / n
        return [val - mean for val in v]

    z = center(z)
    zz = dot(z, z)
    require(zz > 0, "Lag has no variation")

    def partial(v):
        v = center(v)
        gamma = dot(z, v) / zz
        return [v0 - gamma * z0 for v0, z0 in zip(v, z)]

    # Frisch-Waugh-Lovell projection. The three orthogonal columns are
    # the constant, the centered lag and the residualized balance change.
    u, v = partial(x), partial(y)
    ss = dot(u, u)
    require(ss > 0, "Area has no independent variation")
    beta = dot(u, v) / ss
    h = [1 / n + a * a / zz + b * b / ss for a, b in zip(z, u)]
    require(all(0 <= j < 1 for j in h) and max(h) >= 0.8, "Unexpected leverage")
    hc3 = [b * (c - beta * b) / (ss * (1 - j)) for b, c, j in zip(u, v, h)]
    # Consecutive calendar months. Bartlett weights vanish at lag 4.
    variance = dot(hc3, hc3) + 2 * math.fsum(
        (1 - k / 4) * dot(hc3[k:], hc3[:-k]) for k in (1, 2, 3))
    half = T975_DF40 * math.sqrt(variance)
    require(math.isfinite(beta) and math.isfinite(half), "Invalid fit")
    return beta, beta - half, beta + half


def main():
    parser = argparse.ArgumentParser(description="Local H18 check. No network or data export.")
    parser.add_argument("json", type=Path, help="Authorized frozen IMOEX JSON outside the repository")
    args = parser.parse_args()
    try:
        beta, lo, hi = fit(closes(args.json), balances())
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(f"K_imoex_month_return_candidate | beta {beta:+.12f} | diagnostic 95% interval "
          f"[{lo:+.12f}, {hi:+.12f}] | log points per 1,000 km² | descriptive only")


if __name__ == "__main__":
    main()
