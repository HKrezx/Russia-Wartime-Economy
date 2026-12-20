"""Offline monthly replay for all registered equations covered by the attributed extracts."""
import argparse
import csv
from functools import lru_cache
import json
from math import fsum, isfinite, log, sqrt
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
critical = lru_cache(None)(runpy.run_path(str(ROOT / 'baseline/reproduce.py'))['critical'])
TOL = 1e-8


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as inp:
        return list(csv.DictReader(inp))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def calendar():
    table = read('models/inputs.csv')
    prices = read('baseline/inflation.csv')
    net = read('baseline/balances.csv')
    months = [f'{2022+i//12}-{1+i%12:02d}' for i in range(3, 48)]
    for data, dates in ((table, months), (prices, months), (net, months[:-1])):
        check([r['month'] for r in data] == dates, 'Month order or vintage')
    for i, row in enumerate(table):
        extra = row.pop('territory_net_dec2025')
        check(bool(extra) == (i == 44), 'Net balance extension')
        row['territory_net'] = extra if i == 44 else net[i]['net_km2']
        for field in ('territory_net', 'territory_gross', 'ucdp_final_event_count'):
            if row[field]:
                row[field] = float(row[field]) / (100 if field.startswith('ucdp') else 1000)
    return months, table, prices


def design(data, spec, geo):
    months, table, prices = data
    key = {'Russia': 'russia_pct', 'Moscow': 'moscow_city_pct'}[geo]

    def transform(token, i):
        variable, change, lag = token.split(':')
        t = i - int(lag[1:])

        def get(j):
            check(0 <= j < len(table), token)
            val = float(prices[j][key] if variable == 'cpi' else table[j][variable])
            check(isfinite(val), token)
            return val

        now = get(t)
        if change == 'native':
            return now
        if change == 'diff':
            return now - get(t - 1)
        if change == 'log':
            return 100 * log(now / get(t - 1))
        raise ValueError(token)

    start, stop = (months.index(spec[k][2:]) for k in ('first', 'last'))
    time = range(start, stop + 1)
    y = [transform(spec['outcome'], t + int(spec['horizon'])) for t in time]
    cols = [[1.] * len(y)] + [[transform(token, t) for t in time] for token in spec['terms'].split(';')]
    check((len(y), len(cols)) == (int(spec['n']), int(spec['p'])), spec['id'])
    return cols, y


def dot(x, y):
    return fsum(u * v for u, v in zip(x, y))


def fit(cols, y, term, cutoff):
    """Modified Gram-Schmidt with a second orthogonalization pass."""
    n, p = len(y), len(cols)
    q, r = [], [[0.] * p for _ in cols]
    for j, col in enumerate(cols):
        v = col[:]
        for _ in range(2):
            for i, u in enumerate(q):
                c = dot(v, u)
                r[i][j] += c
                v = [a - c*b for a, b in zip(v, u)]
        r[j][j] = sqrt(dot(v, v))
        check(r[j][j] > 1e-12, 'Rank deficiency')
        q.append([x/r[j][j] for x in v])
    # Solve R' u = contrast. Q u then gives the weights of y in the estimate.
    check(0 < term < p or (term == p == 5), 'Contrast index')
    u = []
    for j in range(p):
        z = int(j >= 2 if term == 5 else term == j)
        u.append((z - fsum(r[i][j]*u[i] for i in range(j))) / r[j][j])
    qty = [dot(v, y) for v in q]
    beta = dot(u, qty)
    leverage, hc = [], []
    for row, obs in zip(zip(*q), y):
        h = dot(row, row)
        leverage.append(h)
        hc.append(dot(row, u) * (obs - dot(row, qty)) / (1-h))
    # Contiguous calendar. The Bartlett kernel reaches zero at cutoff.
    variance = dot(hc, hc) + 2 * fsum((1-d/cutoff)*dot(hc[d:], hc[:-d])
                                     for d in range(1, cutoff))
    half = critical(n-p) * sqrt(variance)
    return dict(n=n, beta=beta, lo=beta-half, hi=beta+half, hmax=max(leverage),
                loo_min=beta-max(hc), loo_max=beta-min(hc))


def replay():
    data = calendar()
    specs = {r['id']: r for r in read('models/specs.csv')}
    result, errors = [], []
    for ref in read('results/estimates.csv'):
        k, geo, term = ref['id'], ref['geography'], int(ref['term'])
        if k not in specs:
            continue
        spec = specs[k]
        values = fit(*design(data, spec, geo), term, int(spec['bartlett_zero_at']))
        for field, value in values.items():
            error = abs(float(ref[field]) - value)
            check(error <= TOL, f'{geo} {k} {term} {field} differs by {error:.6g}')
            errors.append(error)
        result.append(dict(geography=geo, id=k, term=term, **values))
    check(len(specs) == 70 and len(result) == 144, 'Monthly coverage')
    return dict(estimates=result, comparisons=len(errors), max_error=max(errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Print every fitted contrast')
    output = replay()
    if parser.parse_args().json:
        print(json.dumps(output, indent=2, allow_nan=False))
    else:
        print(f"PASS | {len(output['estimates'])} monthly contrasts, {output['comparisons']} "
              f"comparisons, maximum absolute difference {output['max_error']:.3g}")
