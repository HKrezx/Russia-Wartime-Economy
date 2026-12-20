"""Format the primary rows of Table 6 as a standalone, offline SVG."""
from pathlib import Path
import json


def render(stats):
    starts = dict(stats['starts'])
    names = ('Seasonal mean', 'Seasonal median', 'Ridge', 'Huber')
    panels = [('Prices, 2006', 'Consumer prices', 'December 2025', '#00736a'),
              ('GDP, 1999', 'Real GDP', 'Annual 2025', '#345692')]
    items = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="340" viewBox="0 0 1000 340" role="img" aria-labelledby="title description">',
        '<title id="title">Observed levels relative to four projections in 2025</title>',
        '<desc id="description">Percentage difference from forecast with 2021 set to 100. Prices exceeded all four projections. Output exceeded both seasonal projections and fell below both regression projections.</desc>',
        '<rect width="1000" height="340" fill="#f7f9fb" rx="12"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#192d41">',
    ]

    def label(x, y, value, size=18, bold=400, color='#192d41', align='start'):
        items.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{bold}" fill="{color}">{value}</text>')

    label(26, 39, 'Gap from forecast', 19, 700)
    label(26, 65, '2021 = 100', 16, 400, '#506179')
    for i, name in enumerate(names):
        label(26, 132 + 50 * i, name, 18)
    for j, (key, title, period, color) in enumerate(panels):
        left = 205 + 398 * j
        zero = left + 100
        label(left, 39, title, 21, 700, color)
        label(left, 65, period, 16, 400, '#506179')
        for tick in (-10, 0, 10, 20):
            x = zero + tick * 10
            stroke = '#728296' if tick == 0 else '#d6dfe8'
            items.append(f'<line x1="{x}" y1="97" x2="{x}" y2="298" stroke="{stroke}" stroke-width="1.25"/>')
            label(x, 322, f'{tick}%'.replace('-', '−'), 15, 400, '#425873', 'middle')
        for i, ratio in enumerate(starts[key]):
            value = (ratio - 1) * 100
            x, y = zero + value * 10, 126 + 50 * i
            assert -10 <= value <= 20
            items.append(f'<line x1="{zero}" y1="{y}" x2="{x:.2f}" y2="{y}" stroke="{color}" stroke-width="5"/>')
            items.append(f'<circle cx="{x:.2f}" cy="{y}" r="6" fill="{color}"/>')
            label(left + 375, y + 6, f'{value:+.2f}%'.replace('-', '−'), 17, 700, color, 'end')
    return '\n'.join(items + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    source = Path(__file__).resolve().parents[1] / 'results/statistics.json'
    print(render(json.loads(source.read_bytes())), end='')
