"""RITA chart kit: data fetchers (World Bank WDI, Our World in Data) and charts in the RITA report style.

Style: IBM Plex Sans labels, IBM Plex Mono uppercase legend, direct value labels, no grid, light axis,
key countries in full regional colour and bold, the rest in pale tints of their region.
Every chart is saved as PDF (for LaTeX) and the data behind it as CSV next to it.

Usage from a paper folder:
    import sys; sys.path.insert(0, '../shared'); import ritachart as rc
    df = rc.wb('EG.ELC.ACCS.ZS', rc.AFRICA, mrnev=1)          # latest value per country
    rc.hbar(df, 'value', 'figs/access', highlight={'KEN','NGA'}, xmax=100, unit='%')
"""
import json, os, time, urllib.request, io
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import to_rgb

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '..', 'data', 'cache')
os.makedirs(CACHE, exist_ok=True)

# ---------- fonts and palette ----------
SANS = 'IBM Plex Sans'; MONO = 'IBM Plex Mono'
plt.rcParams.update({
    'font.family': SANS, 'font.size': 8.5, 'axes.edgecolor': '#9A978F', 'axes.linewidth': 0.6,
    'xtick.color': '#6B6963', 'ytick.color': '#111110', 'xtick.major.width': 0.6, 'ytick.major.size': 0,
    'axes.spines.top': False, 'axes.spines.right': False, 'pdf.fonttype': 42, 'svg.fonttype': 'none',
    'axes.titlesize': 9, 'legend.frameon': False,
})
INK = '#111110'; MUTE = '#6B6963'; LINE = '#DCDAD4'
REGION_COLOURS = {
    'East Africa': '#2F6B57', 'Southern Africa': '#D9A441', 'Central Africa': '#7FA33B',
    'West Africa': '#C2502A', 'North Africa': '#6B3F87', 'Asia': '#3E5BA9', 'Latin America': '#4A8C98',
    'Europe': '#111110', 'World': '#111110', 'Other': '#8A877F',
}
PROG = {'IND': '#1D6B55', 'MIN': '#C2502A', 'EN': '#E2A93B', 'INN': '#111110'}

def tint(hex_colour, f=0.62):
    """Pale version of a colour (mix with white by f)."""
    r, g, b = to_rgb(hex_colour)
    return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f)

# ---------- African regions (AU regional groupings, ISO3) ----------
REGIONS = {
    'East Africa': 'BDI COM DJI ERI ETH KEN MDG MUS RWA SYC SOM SSD SDN TZA UGA',
    'Southern Africa': 'AGO BWA SWZ LSO MWI MOZ NAM ZAF ZMB ZWE',
    'Central Africa': 'CMR CAF TCD COG COD GNQ GAB STP',
    'West Africa': 'BEN BFA CPV CIV GMB GHA GIN GNB LBR MLI MRT NER NGA SEN SLE TGO',
    'North Africa': 'DZA EGY LBY MAR TUN',
}
REGION_OF = {c: r for r, cs in REGIONS.items() for c in cs.split()}
AFRICA = sorted(REGION_OF)
COMPARATORS = {'CHN': 'Asia', 'IND': 'Asia', 'VNM': 'Asia', 'IDN': 'Asia', 'BGD': 'Asia', 'THA': 'Asia', 'MYS': 'Asia',
               'BRA': 'Latin America', 'MEX': 'Latin America', 'CHL': 'Latin America', 'EUU': 'Europe', 'WLD': 'World',
               'SSF': 'Other'}
def region(iso3): return REGION_OF.get(iso3, COMPARATORS.get(iso3, 'Other'))

SHORT = {'Congo, Dem. Rep.': 'DR Congo', 'Congo, Rep.': 'Congo', "Cote d'Ivoire": "Côte d'Ivoire", 'Egypt, Arab Rep.': 'Egypt',
         'Gambia, The': 'Gambia', 'Central African Republic': 'CAR', 'Sao Tome and Principe': 'São Tomé & Príncipe',
         'Sub-Saharan Africa': 'Sub-Saharan Africa', 'European Union': 'European Union', 'Eswatini': 'Eswatini',
         'Equatorial Guinea': 'Eq. Guinea', 'South Sudan': 'South Sudan', 'Viet Nam': 'Vietnam'}

# ---------- data ----------
def _get(url, cache_name):
    p = os.path.join(CACHE, cache_name)
    if os.path.exists(p): return open(p, 'rb').read()
    for i in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=90).read(); open(p, 'wb').write(data); return data
        except Exception as e:
            if i == 3: raise
            time.sleep(2 * (i + 1))

def wb(indicator, countries=None, start=None, end=None, mrnev=None):
    """World Bank WDI via api.worldbank.org. Returns DataFrame iso3, country, year, value, indicator, source.
    mrnev=1 gives the most recent non-empty value per country. countries: list of ISO3 (default: all Africa)."""
    countries = countries or AFRICA
    q = f'format=json&per_page=20000'
    if mrnev: q += f'&mrnev={mrnev}'
    if start: q += f'&date={start}:{end or start}'
    url = f'https://api.worldbank.org/v2/country/{";".join(countries)}/indicator/{indicator}?{q}'
    name = f'wb_{indicator}_{abs(hash(url)) % 10**10}.json'
    js = json.loads(_get(url, name))
    if len(js) < 2 or not js[1]: return pd.DataFrame(columns=['iso3', 'country', 'year', 'value'])
    rows = [{'iso3': r['countryiso3code'], 'country': SHORT.get(r['country']['value'], r['country']['value']), 'year': int(r['date']),
             'value': r['value'], 'indicator': r['indicator']['value']} for r in js[1] if r['value'] is not None]
    df = pd.DataFrame(rows)
    df['source'] = f'World Bank, World Development Indicators ({indicator}), accessed {time.strftime("%B %Y")}'
    df['url'] = f'https://data.worldbank.org/indicator/{indicator}'
    return df

def owid_energy():
    """Our World in Data energy dataset (country-year), from github.com/owid/energy-data."""
    raw = _get('https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv', 'owid-energy.csv')
    return pd.read_csv(io.BytesIO(raw))

def owid_co2():
    raw = _get('https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv', 'owid-co2.csv')
    return pd.read_csv(io.BytesIO(raw))

# ---------- charts ----------
W = 6.1  # inches, ≈ text width of the papers (156 mm)

def _legend(fig, regions, y=1.0):
    """Region legend as coloured squares with mono uppercase labels, above the plot."""
    handles = [plt.Line2D([0], [0], marker='s', ls='', ms=6, color=REGION_COLOURS[r]) for r in regions]
    leg = fig.legend(handles, [r.upper() for r in regions], loc='lower left', bbox_to_anchor=(0.0, y), ncol=min(len(regions), 6),
                     prop={'family': MONO, 'size': 6.6}, handletextpad=0.3, columnspacing=1.4, borderaxespad=0)
    for t in leg.get_texts(): t.set_color('#45433F')

def hbar(df, value, out, label='country', highlight=(), xmax=None, unit='', fmt='{:.0f}', regions=None,
         sort=True, height_per=0.165, note_marks=None, colour_by='region', single=None, ref=None):
    """Ranked horizontal bars. highlight: iso3 codes drawn in full colour and bold; others pale tints.
    single: a hex colour to use instead of region colours. ref: (value, label) for a dashed reference line."""
    d = df.dropna(subset=[value]).copy()
    if sort: d = d.sort_values(value, ascending=True)
    d['region'] = d['iso3'].map(region)
    n = len(d); fig_h = max(1.6, 0.55 + n * height_per)
    fig, ax = plt.subplots(figsize=(W, fig_h))
    hl = set(highlight)
    cols = []
    for _, r in d.iterrows():
        base = single or REGION_COLOURS[r['region']]
        cols.append(base if (not hl or r['iso3'] in hl) else tint(base))
    y = range(n)
    ax.barh(list(y), d[value], color=cols, height=0.72)
    labels = [f"{r[label]}{(' ' + note_marks.get(r['iso3'], '')) if note_marks else ''}" for _, r in d.iterrows()]
    ax.set_yticks(list(y)); ax.set_yticklabels(labels)
    for t, (_, r) in zip(ax.get_yticklabels(), d.iterrows()):
        if r['iso3'] in hl: t.set_fontweight('bold')
    xm = xmax or d[value].max() * 1.12
    for yi, v in zip(y, d[value]):
        ax.text(v + xm * 0.008, yi, fmt.format(v) + unit, va='center', ha='left', fontsize=7.4, color=INK)
    ax.set_xlim(0, xm); ax.set_ylim(-0.6, n - 0.4)
    ax.spines['left'].set_visible(False)
    if ref:
        ax.axvline(ref[0], color=MUTE, lw=0.7, ls=(0, (3, 2)))
        ax.text(ref[0], n - 0.2, ' ' + ref[1], fontsize=6.8, color=MUTE, va='bottom', family=MONO)
    if not single:
        _legend(fig, regions or [r for r in REGION_COLOURS if r in set(d['region'])], y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.985 if single else 0.965))
    save(fig, d, out)

def lines(df, x, y, group, out, highlight=(), ylabel='', unit='', fmt='{:.0f}', ylim=None, colours=None, label_end=True, annotate=None):
    """Line chart, one line per group; highlighted groups in colour with end labels, others light grey."""
    fig, ax = plt.subplots(figsize=(W, 2.9))
    hl = set(highlight)
    for g, s in df.dropna(subset=[y]).sort_values(x).groupby(group):
        on = not hl or g in hl
        c = (colours or {}).get(g) or (REGION_COLOURS.get(region(s['iso3'].iloc[0]), INK) if 'iso3' in s else INK)
        ax.plot(s[x], s[y], color=c if on else '#CFCCC5', lw=1.6 if on else 0.8, zorder=3 if on else 1)
        if on and label_end:
            ax.text(s[x].iloc[-1] + 0.3, s[y].iloc[-1], f"{g} {fmt.format(s[y].iloc[-1])}{unit}", fontsize=7.2, va='center', color=c)
    ax.set_ylabel(ylabel, color=MUTE, fontsize=7.5)
    if ylim: ax.set_ylim(*ylim)
    ax.grid(axis='y', color=LINE, lw=0.5); ax.set_axisbelow(True)
    if annotate:
        for xv, text in annotate: ax.axvline(xv, color=MUTE, lw=0.6, ls=(0, (3, 2))); ax.text(xv, ax.get_ylim()[1], ' ' + text, fontsize=6.6, color=MUTE, va='top', family=MONO)
    fig.tight_layout(); save(fig, df, out)

def scatter(df, x, y, out, label='country', highlight=(), xlabel='', ylabel='', logx=False, size=None, fit=False, label_all=False):
    """Scatter by region colour; highlighted points labelled."""
    d = df.dropna(subset=[x, y]).copy(); d['region'] = d['iso3'].map(region)
    fig, ax = plt.subplots(figsize=(W, 3.6)); hl = set(highlight)
    for reg, s in d.groupby('region'):
        ax.scatter(s[x], s[y], s=(s[size] if size else 22), color=REGION_COLOURS[reg], alpha=0.85, lw=0, label=reg.upper())
    for _, r in d.iterrows():
        if label_all or r['iso3'] in hl:
            ax.annotate(r[label], (r[x], r[y]), xytext=(4, 2), textcoords='offset points', fontsize=6.8, color=INK,
                        fontweight='bold' if r['iso3'] in hl else 'normal')
    if logx: ax.set_xscale('log')
    if fit:
        import numpy as np
        xs = np.log10(d[x]) if logx else d[x]; b = np.polyfit(xs, d[y], 1); xx = np.linspace(xs.min(), xs.max(), 50)
        ax.plot(10 ** xx if logx else xx, b[0] * xx + b[1], color=MUTE, lw=0.8, ls=(0, (3, 2)))
    ax.set_xlabel(xlabel, color=MUTE, fontsize=7.5); ax.set_ylabel(ylabel, color=MUTE, fontsize=7.5)
    ax.grid(color=LINE, lw=0.4); ax.set_axisbelow(True)
    _legend(fig, [r for r in REGION_COLOURS if r in set(d['region'])], y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); save(fig, d, out)

def save(fig, data, out):
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    fig.savefig(out + '.pdf'); fig.savefig(out + '.png', dpi=160); plt.close(fig)
    data.to_csv(out + '.csv', index=False)
