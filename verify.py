"""Verify the entire checkout before and after each paper's offline checks."""
import argparse
import csv
import hashlib
import json
import os
import posixpath
from pathlib import Path
import re
import runpy
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
A, B = 'from-battlefield-to-economy', 'better-russia'
PINS = {A: '6fb8215a28494b19ba7c3b1dbf54c71cacc54fd4c95e49f88a580ee097e92b5f',
        B: '6da8fd181152d146fdf1403024f5090e07595b3be4ca13b940830f110c6a8361'}
CORE = {
    '.gitattributes',
    '.github/workflows/replication.yml',
    '.gitignore',
    'CITATION.cff',
    'README.md',
    'RIGHTS.md',
    'SHA256SUMS',
    'docs/models.md',
    'docs/papers.bib',
    'docs/replication.md',
    'docs/ru.md',
    'verify.py',
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def inventory(folder):
    expected = {'SHA256SUMS'}
    for line in (folder / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h, name = line.split('  ', 1)
        require(re.fullmatch(r'[0-9a-f]{64}', h), 'Malformed digest')
        require(name not in expected and '\\' not in name
                and all(part not in ('', '.', '..', '.git') for part in name.split('/')),
                'Unsafe or repeated manifest entry')
        f = folder / name
        require(f.resolve() == f and f.is_file() and f.is_relative_to(folder)
                and digest(f) == h, 'Checksum mismatch: ' + name)
        expected.add(name)
    return expected


def failed(e):
    raise e


def verify():
    expected = set(CORE)
    for project, pin in PINS.items():
        d = ROOT / project
        require(d.resolve() == d and not (d / 'SHA256SUMS').is_symlink()
                and digest(d / 'SHA256SUMS') == pin, 'Unexpected component: ' + project)
        expected.update(project + '/' + name for name in inventory(d))
    seen = set()
    for path, dirs, names in os.walk(ROOT, onerror=failed):
        base = Path(path)
        for name in list(dirs) + names:
            f = base / name
            require(not f.is_symlink(), 'Unexpected symlink: ' + name)
            if base == ROOT and name == '.git':
                if name in dirs:
                    dirs.remove(name)
                continue
            if name in names:
                require(f.is_file(), 'Nonregular file: ' + name)
                seen.add(f.relative_to(ROOT).as_posix())
    require(seen == expected, 'Missing or unexpected file: ' + str(sorted(seen ^ expected)))
    require(inventory(ROOT) == expected, 'Root inventory mismatch')
    return len(expected)


def check_links():
    """Resolve local Markdown destinations against the inventory, including case."""
    files = inventory(ROOT)
    targets = files | {p.as_posix() for name in files for p in Path(name).parents}
    count = 0
    for name in sorted(files):
        if not name.endswith('.md'):
            continue
        page = (ROOT / name).read_text(encoding='utf-8')
        for raw in re.findall(r'\]\(([^)]+)\)', page):
            parsed = urlsplit(raw)
            if parsed.scheme in ('http', 'https') or not parsed.path:
                continue
            path = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(parsed.path)))
            require(not parsed.scheme and not parsed.netloc and path in targets,
                    f'Broken local link in {name}: {raw}')
            count += 1
    print(f'PASS | {count} local Markdown links resolved.', flush=True)


def summary():
    """Only called after both studies have passed and their files have been rechecked."""
    # reproduce.py compares every reference field to a fit from individual rows.
    fits = json.loads((ROOT / A / 'baseline/reference.json').read_bytes())['estimates']
    with (ROOT / A / 'results/availability.csv').open(encoding='utf-8', newline='') as f:
        routes = list(csv.DictReader(f))
    count = sum(row['route'].endswith('.py') for row in routes)

    # Use the same column order and transformation as Table 6. No forecast is fitted here.
    table = runpy.run_path(str(ROOT / B / 'code/tables.py'))
    starts = dict(json.loads((ROOT / B / 'results/statistics.json').read_bytes())['starts'])
    column = table['M'].index('huber')
    early, late = (table['diff'](starts[f'GDP, {year}'][column]) for year in (1999, 2014))
    prices = [table['diff'](v) for v in starts['Prices, 2006']]

    print('\nREPLICATION SUMMARY')
    print(f'01  From Battlefield to Economy | {count}/{len(routes)} contrasts refitted offline')
    print('    B01: next-month inflation in percentage points per 1,000 km^2 of net gain')
    for geo in ('Russia', 'Moscow'):
        fit = fits[geo]
        print(f"    {geo:<6}  {fit['beta']:+.4f} (all {fit['n']} pairs)   "
              f"{fit['drop_first']:+.4f} (omit April-May 2022 for diagnosis only)")
    print('02  Better Russia | 7 tables, 32 rows from saved statistics | no model refit')
    print('    Observed levels relative to forecasts, each indexed to 100 in 2021')
    print(f'    December 2025 prices: {min(prices):+.2f}% to {max(prices):+.2f}% across four forecasts')
    print(f'    Annual 2025 real GDP vs Huber: {early:+.2f}% (1999 start), {late:+.2f}% (2014 start)')
    print('These comparisons do not identify causal effects. See docs/replication.md.')


def main():
    parser = argparse.ArgumentParser(description='Verify both studies offline, including all tables and inventories.')
    parser.add_argument('--strict', action='store_true', help='Reject unexpected files (always enabled)')
    parser.add_argument('--tables', action='store_true',
                        help='Show both logs and all regression rows from the first paper. Checks are identical.')
    args = parser.parse_args()
    require(sys.version_info >= (3, 11), 'Use Python 3.11 or later.')
    require(__debug__, 'Enable assertions.')
    n = verify()
    check_links()
    for paper, flags in ((A, ['--strict']), (B, [])):
        if paper == A and args.tables:
            flags.append('--tables')
        print('Checking', paper, flush=True)
        run = subprocess.run([sys.executable, '-I', '-S', '-B', '-X', 'utf8', 'verify.py', *flags],
                             cwd=ROOT / paper, stdout=subprocess.PIPE, encoding='utf-8')
        if args.tables or run.returncode:
            print(run.stdout, end='', flush=True)
        run.check_returncode()
        require(verify() == n, 'Inventory changed')
    summary()
    print('PASS | Both studies verified within their documented scope.', n, 'files.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError) as error:
        sys.exit(f'FAIL | {error}\nSee docs/replication.md for clean checkout instructions.')
