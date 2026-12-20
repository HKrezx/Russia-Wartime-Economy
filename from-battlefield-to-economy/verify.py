"""Verify paper 0.5 and replication package 0.5.0-rc.1 offline using Python 3.9+."""
import argparse
import csv
import os
import re
import xml.etree.ElementTree as ET
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from collections import Counter
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
FILES = set('''
.gitattributes
.github/workflows/replication.yml
.gitignore
ACCESS.csv
CITATION.cff
DATA_RIGHTS.md
LICENSES/CC-BY-4.0.txt
LICENSES/MIT.txt
README.md
RIGHTS.csv
RIGHTS.md
SHA256SUMS
baseline/README.md
baseline/balances.csv
baseline/inflation.csv
baseline/reference.json
baseline/reproduce.py
models/README.md
models/inputs.csv
models/replay.py
models/specs.csv
optional/imoex.py
optional/maps.py
paper/From_Battlefield_to_Economy.docx
paper/From_Battlefield_to_Economy.pdf
paper/LaTeX.zip
paper/README.md
paper/citation.bib
paper/tables.csv
replication/README.md
replication/check.py
replication/moments.json
research/README.md
research/analysis-source.zip
research/full_check.py
research/inputs.json
results/availability.csv
results/coverage.csv
results/estimates.csv
results/replication.csv
verify.py
'''.split())


def require(test, message):
    if not test:
        raise ValueError(message)


def table(name):
    with (ROOT / 'results' / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))



def inventory(strict):
    records = (ROOT / 'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    expected = {'SHA256SUMS'}
    for line in records:
        checksum, name = line.split('  ', 1)
        file = ROOT / name
        require(re.fullmatch(r'[0-9a-f]{64}', checksum) and name not in expected, 'Manifest entry')
        require(not file.is_symlink() and file.resolve() == file.absolute()
                and file.resolve().is_relative_to(ROOT) and file.is_file(), name)
        require(hashlib.sha256(file.read_bytes()).hexdigest() == checksum, name)
        expected.add(name)
    require(expected == FILES, 'Release inventory mismatch')
    if strict:
        seen = set()
        for folder, dirs, names in os.walk(ROOT):
            if Path(folder) == ROOT:
                dirs[:] = [d for d in dirs if d != '.git']
            for child in dirs + names:
                f = Path(folder) / child
                require(not f.is_symlink(), 'Unexpected symbolic link')
            for n in names:
                if Path(folder) == ROOT and n == '.git':
                    continue
                seen.add((Path(folder) / n).relative_to(ROOT).as_posix())
        require(seen == expected, 'Extra or missing files. Use a fresh release directory.')


def rights_inventory():
    expected = set(FILES)
    for archive in ('paper/LaTeX.zip', 'research/analysis-source.zip'):
        with ZipFile(ROOT / archive) as source:
            names = source.namelist()
            require(len(names) == len(set(names)), 'Duplicate archive member')
            expected.update(archive + '!' + n for n in names)
    with (ROOT / 'RIGHTS.csv').open(encoding='utf-8', newline='') as stream:
        entries = list(csv.DictReader(stream))
    mapping = {row['path']: row['scope'] for row in entries}
    require(len(entries) == len(expected) == 176 and set(mapping) == expected, 'Rights inventory')
    require(Counter(mapping.values()) == {
        'MIT': 140, 'CC-BY-4.0': 9, 'CC-BY-4.0-author-layers': 10, 'source-specific': 3,
        'results': 6, 'metadata': 4, 'see-members': 2, 'verbatim-terms': 2}, 'Licensing categories')
    for path in ('baseline/balances.csv', 'baseline/inflation.csv', 'models/inputs.csv'):
        require(mapping[path] == 'source-specific', 'Provider data misclassified')
    for path, code in mapping.items():
        if path.endswith(('.py', '.R', '.yml')):
            require(code == 'MIT', 'Code mapping')
        if path.endswith(('.pdf', '.docx', '.tex')):
            require(code == 'CC-BY-4.0-author-layers', 'Mixed document mapping')
    print('PASS | 41 release files and 135 archive members have scope entries.')


def word_tables():
    with ZipFile(ROOT / 'paper/From_Battlefield_to_Economy.docx') as z:
        doc = ET.fromstring(z.read('word/document.xml'))
        core = ET.fromstring(z.read('docProps/core.xml'))
        require(core.findtext('{*}creator') == 'Kirill Garkavtsev', 'Word author')
    return [[[normalize(''.join(n.text or '' for n in cell.findall('.//{*}t')))
              for cell in row.findall('{*}tc')] for row in t.findall('{*}tr')[1:]]
            for t in doc.findall('.//{*}tbl')]


def normalize(s):
    return ' '.join(s.replace('−', '-').split())


def tex_tables():
    with ZipFile(ROOT / 'paper/LaTeX.zip') as z:
        tex = z.read('main.tex').decode('utf-8')
    tables = []
    for body in re.findall(r'\\begin\{tabular\}.*?\\midrule(.*?)\\bottomrule', tex, re.S):
        rows = []
        for line in body.strip().splitlines():
            line = line.strip()
            require(line.endswith(r'\\'), 'Unexpected TeX table syntax')
            text = (line[:-2].replace(r'\ensuremath{{}^{2}}', '²')
                    .replace(r'\ensuremath{{}^{1}}', '¹').replace(r'\ensuremath{-}', '-')
                    .replace(r'\quad', '').replace('~', ' '))
            text = re.sub(r'\\textbf\{([^}]+)\}', r'\1', text)
            rows.append([normalize(cell) for cell in text.split('&')])
        tables.append(rows)
    return tables


def paper_check(effects, routes, fitted, baselines, verbose):
    word, tex = word_tables(), tex_tables()
    sizes = [2, 10, 7, 10, 9, 9, 7]
    require(list(map(len, word)) == list(map(len, tex)) == sizes, 'Table sizes')
    for t, rows in enumerate(word, 1):
        for i, cells in enumerate(rows, 1):
            require(cells == tex[t-1][i-1], f'Word and LaTeX disagree in Table {t}, row {i}')
    registry = {(r['geography'], r['id'], r['term']): r for r in effects}
    with (ROOT / 'paper/tables.csv').open(encoding='utf-8', newline='') as inp:
        links = list(csv.DictReader(inp))
    require([(int(r['table']), int(r['row'])) for r in links] ==
            [(t, i+1) for t in range(1, 6) for i in range(sizes[t-1])], 'Table links')
    counts = Counter()
    for r in links:
        t, i = int(r['table']), int(r['row'])
        key = r['geography'], r['id'], r['term']
        tag = f"Table {t}, row {i} ({key[0]}, {key[1]}, term {key[2]})"
        cells = word[t-1][i-1]
        require(key[0] == ('Russia' if t <= 3 else 'Moscow') and routes[key] == r['route'], tag)
        status = 'refitted' if key in fitted else 'registered'
        counts[status] += 1
        obs = fitted.get(key, registry[key])
        require(r['scale'] == ('iqr' if (t, i) == (1, 2) else 'registered'), tag)
        if t == 1:
            require(key == ('Russia', 'B01', '2'), tag)
            obs = baselines['Russia']['estimates']
            if i == 2:
                require(cells[0] == f"Interquartile span of {obs['iqr_km2']:.2f} km²", tag)
        else:
            require(str(obs['n']) == cells[1], tag + ' sample')
        digits = 3 if t == 2 else 4
        prefix = 'iqr_' if r['scale'] == 'iqr' else ''
        b, lo, hi = (format(float(obs[prefix+f]), f'+.{digits}f') for f in ('beta', 'lo', 'hi'))
        require(cells[-2:] == [b, f'[{lo}, {hi}]'], tag + ' printed slope or limits')
        if verbose:
            print(f'{tag}  {b} [{lo}, {hi}]  {status}')
    require(counts == {'refitted': 18, 'registered': 20}, 'Regression table coverage')
    print('PASS | 54 Word and LaTeX rows agree. Of 38 regression rows, 18 refitted, 20 checked against saved estimates.')
    print('Tables 6 and 7: 16 descriptive rows checked across formats only.')


def access_check(routes, effects):
    with (ROOT / 'ACCESS.csv').open(encoding='utf-8', newline='') as inp:
        rows = list(csv.DictReader(inp))
    needed = {k for k in routes if not routes[k].endswith('.py')}
    def key(r):
        return r['geography'], r['id'], r['term']
    sizes = {key(r): r['n'] for r in effects}
    require(len(rows) == len(needed) == 60 and set(map(key, rows)) == needed, 'Input guide coverage')
    for r in rows:
        k = key(r)
        require(r['route'] == routes[k] and r['n'] == sizes[k], 'Input guide ' + str(k))
        require(r['script'] in ('research/full_check.py', 'optional/maps.py', 'optional/imoex.py')
                and (ROOT / r['script']).is_file(), 'Input guide script')
        require(all(r[f].strip() for f in ('missing_inputs', 'provider', 'script', 'access_note')),
                'Incomplete access guide')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strict', action='store_true', help='Reject extra files in a clean checkout')
    parser.add_argument('--tables', action='store_true', help='Show the source for every regression row')
    args = parser.parse_args()
    inventory(args.strict)
    rights_inventory()
    for name in ('research/analysis-source.zip', 'paper/LaTeX.zip', 'paper/From_Battlefield_to_Economy.docx'):
        with ZipFile(ROOT / name) as archive:
            require(archive.testzip() is None, name)
    effects = table('estimates.csv')
    keys = {(r['geography'], r['id'], r['term']) for r in effects}
    require(len(keys) == len(effects) == 212, 'Row count or duplicate')
    models = {(geo, k) for geo, k, _ in keys}
    require(len(models) == 200, 'Model count')
    coverage = table('coverage.csv')
    require(len(coverage) == 112, 'Coverage table length')
    require({r['id'] for r in coverage} == {k for g,k in models if g == 'Russia'}, 'Russia coverage')
    require({r['id'] for r in coverage if r['moscow'] == 'estimated'} ==
            {k for g,k in models if g == 'Moscow'}, 'Moscow coverage')
    groups = table('replication.csv')
    require(sum(int(r['checks']) for r in groups) == 11204 and
            all(r['status'] == 'PASS' and float(r['max_abs']) <= 1e-8 for r in groups),
            'Recorded comparison summary')
    rep = ROOT / 'replication'
    reconstruct = runpy.run_path(str(rep / 'check.py'))['reconstruct']
    estimates = reconstruct(json.loads((rep / 'moments.json').read_text(encoding='utf-8')))
    require(set(estimates) == {'Russia', 'Moscow'}, 'Geographies')
    def execute(script):
        raw = subprocess.check_output([sys.executable, '-I', '-S', '-B', '-X', 'utf8',
                                       str(ROOT / script), '--json'], cwd=ROOT, encoding='utf-8')
        return json.loads(raw)

    routes = {(r['geography'], r['id'], r['term']): r['route']
              for r in table('availability.csv')}
    require(set(routes) == keys and len(table('availability.csv')) == 212, 'Access register')
    require(Counter(routes.values()) == {
        'models/replay.py': 144, 'optional/maps.py': 8, 'local IMOEX': 1,
        'local NZZ': 4, 'local War Mapper': 4, 'full archive': 51}, 'Access counts')
    for r in effects:
        k = r['geography'], r['id'], r['term']
        withheld = k[1] == 'K_imoex_month_return_candidate'
        require(withheld == (routes[k] == 'local IMOEX') ==
                (r['status'] == 'WITHHELD_MOEX_LOCAL_ONLY'), 'Market access')
        for f in ('beta', 'lo', 'hi', 'hmax', 'loo_min', 'loo_max'):
            require((r[f] == '') == withheld, k)

    baselines = execute('baseline/reproduce.py')
    for geo in estimates:
        require(len(baselines[geo]['influence']) == 44, 'Deletion count')
        row, = [r for r in effects if r['geography'] == geo and r['id'] == 'B01']
        for field in ('beta', 'lo', 'hi'):
            require(abs(float(row[field]) - estimates[geo][field]) < 1e-10, geo + ' ' + field)
            require(abs(baselines[geo]['estimates'][field] - estimates[geo][field]) < 1e-10,
                    geo + ' monthly versus moments ' + field)
        print(f"{geo} B01   {estimates[geo]['beta']:+.8f} pp per 1,000 km^2")
    offline = set()
    fitted = {}
    for script in ('models/replay.py', 'optional/maps.py'):
        outputs = execute(script)['estimates']
        seen = {(r['geography'], r['id'], str(r.get('term', 2))) for r in outputs}
        require(len(seen) == len(outputs) and seen == {k for k in keys if routes[k] == script},
                script + ' coverage')
        offline.update(seen)
        fitted.update({(r['geography'], r['id'], str(r.get('term', 2))): r for r in outputs})
    require(len({k[:2] for k in offline}) == 140, 'Offline equation count')
    access_check(routes, effects)
    paper_check(effects, routes, fitted, baselines, args.tables)
    print('PASS | 152/212 contrasts in 140/200 equations refitted offline, including both B01 fits')
    print('88 single-pair deletions checked. 9 contrasts need local files, 51 need the archive.')
    print('The 11,204 archived comparisons are a saved summary. Use research/full_check.py to rerun.')


if __name__ == '__main__':
    main()
