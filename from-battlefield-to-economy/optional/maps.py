"""H20 monthly map checks, Python 3.9+. Run with no options for Visua on both
matched calendars. Supply one or both local CSVs for the alternative maps.
Keep input files outside the repository. This script makes no network requests.

NZZ / Liveuamap via Conflict Investigations and Russian Losses Dashboard
https://github.com/conflict-investigations/nzz-maps
https://russianlosses.pages.dev/data/v1/territory/daily.csv
https://russianlosses.pages.dev/data/v1/manifest.json

War Mapper (https://www.warmapper.org/)
https://www.warmapper.org/data/ukraine-monthly.csv
Source terms apply. No permission to redistribute inputs is implied here.
"""
import argparse
import calendar
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
import math
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "baseline"
ENGINE = runpy.run_path(str(BASELINE / "reproduce.py"))
MONTHS = ENGINE["MONTHS"]
CHECK = ENGINE["check"]
# Source bytes, then a single digest of the *whole* required monthly
# balance vector. Later files may append dates without revising our sample.
MAPS = {
    "nzz": ("nzz_net_km2_exact", 44,
            "ade0fc5eb33016b09e3dd55887961a19ea174e5a7050e82c4d6e04fe5d47fe02",
            "01736c3574fb6df84ab83a37a786ca705a0f5ef461bc254ce47c396e744f0e84"),
    "war_mapper": ("war_mapper_net_km2", 35,
                   "14017cf92376aba94e77f902e8c13b036f0565dffddff0de63e6b2c88b4058e7",
                   "3ac8ef0d7628ee6eee7aa272ef27a0315de3f93389e7ea3f83317a1cae9983f1")
}
NAMES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def source_key(provider, month):
    year, m = map(int, month.split("-"))
    if provider == "nzz":
        return f"{month}-{calendar.monthrange(year, m)[1]:02d}"
    return f"{NAMES[m-1]} {year}"


def read_external(provider, path):
    _, count, expected_bytes, expected_series = MAPS[provider]
    CHECK(ROOT not in path.resolve().parents, "Keep private inputs outside this checkout")
    raw = path.read_bytes()
    table = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    field = "occupied_km2" if provider == "nzz" else "post_war_km2"
    columns = table.fieldnames or []
    CHECK(columns.count("date") == columns.count(field) == 1, f"Expected date and {field}")
    months = MONTHS[:count]
    dates = [source_key(provider, m) for m in ["2022-03"] + months]
    wanted = set(dates)
    levels = {}
    for row in table:
        day = row["date"]
        if day not in wanted:
            continue
        CHECK(day not in levels, f"{provider}: duplicate input date {day}")
        value = Decimal(row[field] or "")
        CHECK(value.is_finite() and abs(value) < 1_000_000 and value.as_tuple().exponent >= -15,
              f"{provider}: invalid source level for {day}")
        levels[day] = value
    missing = wanted - levels.keys()
    CHECK(not missing, f"{provider}: missing required dates {sorted(missing)}")
    changes = [levels[b] - levels[a] for a, b in zip(dates, dates[1:])]
    # M27 froze War Mapper *changes* at 0.01 km². Two source changes have
    # three decimal places. Preserve the precision of the original design.
    if provider == "war_mapper":
        changes = [round(v, 2) for v in changes]
    canonical = "".join(m + "," + format(v.normalize(), "f") + "\n"
                        for m, v in zip(months, changes))
    CHECK(hashlib.sha256(canonical.encode()).hexdigest() == expected_series,
          f"{provider}: revised monthly balances. Exact H20 replication is unavailable with this file.")
    exact = hashlib.sha256(raw).hexdigest() == expected_bytes
    return changes, ("exact_file" if exact else "matched_balances_only")


def estimate(series, prices, difference):
    # Net balance in month t predicts inflation in t+1 conditional on inflation in t.
    # A first difference of balances starts one month later. No gap filling.
    rows = [(float((series[t]-series[t-1] if difference else series[t])/1000),
             prices[t], prices[t+1]) for t in range(int(difference), len(series))]
    result, _, leverage, _, _ = ENGINE["fit"](rows)
    deleted = [ENGINE["ols"](rows[:j]+rows[j+1:])[0][2] for j in range(len(rows))]
    return dict(n=len(rows), beta=result["beta"], lo=result["lo"], hi=result["hi"],
                hmax=max(leverage), loo_min=min(deleted), loo_max=max(deleted))


def reproduce(nzz=None, war_mapper=None):
    spec = json.loads((BASELINE / "reference.json").read_text(encoding="utf-8"))
    CHECK(spec["spec"] == ENGINE["SPEC"], "Unexpected CPI input version")
    data = ENGINE["inputs"](BASELINE, spec["sha256_lf"])
    with (ROOT / "results" / "estimates.csv").open(newline="", encoding="utf-8") as f:
        h20 = [r for r in csv.DictReader(f) if r["question"] == "H20" and r["id"].startswith("PR_")]
    register = {(r["geography"], r["id"]): r for r in h20}
    CHECK(len(h20) == len(register) == 16, "Expected 16 H20 map comparison rows")
    output = {"inputs": {}, "estimates": []}
    for provider, file in [("nzz", nzz), ("war_mapper", war_mapper)]:
        token, size = MAPS[provider][:2]
        sources = ["a"]
        if file is not None:
            external, status = read_external(provider, file)
            output["inputs"][provider] = status
            sources.append("b")
        else:
            output["inputs"][provider] = "not_supplied"
        for region, paired in data.items():
            prices = [v[1] for v in paired] + [paired[-1][2]]
            for side in sources:
                balances = ([Decimal(str(v[0]))*1000 for v in paired[:size]]
                            if side == "a" else external)
                for mode in ("native", "diff"):
                    code = f"PR_{token}_provider_{side}_{mode}"
                    expected = register[region, code]
                    CHECK(expected["unit_x"] == "1000_km2" and expected["unit_y"] == "pct_mom"
                          and expected["term"] == "2", f"{code} unexpected units or term")
                    row = estimate(balances, prices, mode == "diff")
                    for key, value in row.items():
                        CHECK(math.isclose(float(expected[key]), value, rel_tol=0, abs_tol=1e-8),
                              f"{region} {code}: {key} differs from the original estimate")
                    output["estimates"].append(dict(geography=region, id=code, **row))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--nzz", type=Path, help="Local NZZ daily.csv")
    parser.add_argument("--war-mapper", type=Path, help="Local War Mapper ukraine-monthly.csv")
    parser.add_argument("--json", action="store_true", help="Return diagnostics, without map inputs")
    args = parser.parse_args()
    try:
        result = reproduce(args.nzz, args.war_mapper)
    except (ValueError, KeyError, OSError, InvalidOperation, csv.Error) as e:
        parser.error(str(e))
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
        return
    print("H20 | monthly inflation in pp per 1,000 km^2 | descriptive only")
    for provider, status in result["inputs"].items():
        print(f"  {provider} (provider_b): {status}")
    print("provider_a = Visua. Shared calendars can repeat B01 and other estimates.")
    for r in result["estimates"]:
        print(f"{r['geography']:6s} {r['id']:44s} n={r['n']}  "
              f"{r['beta']:+.8f}  [{r['lo']:+.8f}, {r['hi']:+.8f}]")
    print(f"PASS | {len(result['estimates'])}/16 H20 map rows checked. Counts include repeated estimates.")


if __name__ == "__main__":
    main()
