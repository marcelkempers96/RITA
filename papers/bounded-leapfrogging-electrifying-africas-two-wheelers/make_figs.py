"""Charts and data package for RITA Study No. 02, Bounded leapfrogging (Kempers & Ndubuisi).

Run from this folder:  python3 make_figs.py
Outputs: figs/<name>.pdf/.png/.csv (charts), data/bounded-leapfrogging-electrifying-africas-two-wheelers-data.xlsx,
and figs/numbers.txt (every number quoted in tiles, fact strips and key-number boxes, recomputed from the data).

Data sources (nothing estimated or interpolated):
  * World Bank, World Development Indicators (api.worldbank.org), via ../shared/ritachart.py
  * Our World in Data energy dataset (Ember and Energy Institute), via ../shared/ritachart.py
  * Kempers (2026), MSc thesis, TU Delft: Tables 5.2, 5.3, 5.5, 6.2, 7.1 and Sections 4.1, 4.4, 6.1, 6.3
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
import ritachart as rc
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('figs', exist_ok=True); os.makedirs('data', exist_ok=True)
SLUG = 'bounded-leapfrogging-electrifying-africas-two-wheelers'
FOCUS = ['KEN', 'UGA', 'RWA', 'TZA', 'ETH', 'NGA']
EAST_EV = {'KEN', 'UGA', 'RWA', 'TZA', 'ETH'}
ACCESS = time.strftime('%d %B %Y')
THESIS = 'Kempers (2026), MSc thesis, TU Delft, http://resolver.tudelft.nl/uuid:dfa4fc5c-81c4-43a2-a7a0-0c9ee494a7d1'
WDI = 'https://data.worldbank.org/indicator/'
OWID = 'https://github.com/owid/energy-data'
INK, MUTE, LINE = rc.INK, rc.MUTE, rc.LINE
GREEN, RED, SUN, BLUE, GREY = '#1D6B55', '#C2502A', '#E2A93B', '#4A6C8C', '#B9B6AE'
sources, sheets, numbers = [], {}, []

def src(fig, variable, unit, years, geo, source, url):
    sources.append(dict(figure=fig, variable=variable, unit=unit, years=years, geography=geo, source=source, url=url, accessed=ACCESS))

def num(text):
    numbers.append(text); print('  ', text)

def mono_legend(fig, handles, labels, ncol=None, y=1.0, x=0.0):
    leg = fig.legend(handles, [l.upper() for l in labels], loc='upper left', bbox_to_anchor=(x, y), ncol=ncol or len(labels),
                     prop={'family': rc.MONO, 'size': 6.6}, handletextpad=0.35, columnspacing=1.3, borderaxespad=0, frameon=False)
    for t in leg.get_texts(): t.set_color('#45433F')

def sq(c): return plt.Line2D([0], [0], marker='s', ls='', ms=6, color=c)

def dumbbell(df, a, b, out, a_name, b_name, a_col, b_col, xlabel, highlight=(), green_labels=(), xmax=108, refs=(), maxh=rc.MAXH):
    """Dumbbell like rc.dumbbell, but highlighted country labels are bold and East African EV markets green.
    refs: vertical reference lines (x, label, colour, linestyle, label_row); label_row 0, 1, 2 stacks labels above the rows."""
    d = df.dropna(subset=[a, b]).sort_values(b).reset_index(drop=True); n = len(d)
    top = n - 0.3 + (1.15 * (max(r[4] for r in refs) + 1) + 0.2 if refs else 0)
    fig, ax = plt.subplots(figsize=(rc.W, min(maxh, max(1.8, 0.7 + n * 0.17))))
    for x, lab, col, ls, row in refs:
        ax.plot([x, x], [-0.7, n - 0.5 + 1.15 * row + 0.55], color=col, lw=0.8, ls=ls, zorder=1.5)
        ax.text(x, n - 0.5 + 1.15 * row + 0.6, lab, fontsize=5.6, family=rc.MONO, color=col, ha='right' if x > 80 else 'left',
                va='center', bbox=dict(facecolor='white', edgecolor='none', pad=0.4))
    for i, r in d.iterrows():
        on = r['iso3'] in highlight
        ax.plot([r[a], r[b]], [i, i], color='#9A978F' if on else '#D6D3CC', lw=1.3 if on else 0.9, zorder=1)
        if on: ax.axhspan(i - 0.5, i + 0.5, color='#F1EFEA', zorder=0, lw=0)
    ax.scatter(d[a], range(n), color=a_col, s=13, zorder=2, label=a_name.upper())
    ax.scatter(d[b], range(n), color=b_col, s=13, zorder=3, label=b_name.upper())
    for i, r in d.iterrows():
        ax.text(max(r[a], r[b]) + 1.2, i, f'{r[b]:.0f}%', va='center', fontsize=6.5, color=INK, fontweight='bold' if r['iso3'] in highlight else 'normal',
                zorder=4, bbox=dict(facecolor='#F1EFEA' if r['iso3'] in highlight else 'white', edgecolor='none', pad=0.25) if refs else None)
    ax.set_yticks(range(n)); ax.set_yticklabels(d['country'], fontsize=6.6)
    for t, (_, r) in zip(ax.get_yticklabels(), d.iterrows()):
        if r['iso3'] in highlight: t.set_fontweight('bold')
        if r['iso3'] in green_labels: t.set_color(GREEN)
    ax.spines['left'].set_visible(False); ax.set_ylim(-0.7, top); ax.set_xlim(0, xmax)
    ax.set_xlabel(xlabel, color=MUTE, fontsize=7.5); ax.tick_params(axis='x', labelsize=7)
    mono_legend(fig, [plt.Line2D([0], [0], marker='o', ls='', ms=5, color=a_col), plt.Line2D([0], [0], marker='o', ls='', ms=5, color=b_col)], [a_name, b_name], ncol=2)
    fig.tight_layout(rect=(0, 0, 1, 0.975)); rc.save(fig, d, out)

# =====================================================================================
# 1. Electricity access, 2010 vs 2024, all 54 African countries (dumbbell)
# =====================================================================================
print('fig01 access')
acc = rc.wb('EG.ELC.ACCS.ZS', rc.AFRICA, mrnev=1)
a10 = rc.wb('EG.ELC.ACCS.ZS', rc.AFRICA, start=2010)
d1 = a10[['iso3', 'country', 'value']].rename(columns={'value': 'access_2010'}).merge(
    acc[['iso3', 'year', 'value']].rename(columns={'value': 'access_latest', 'year': 'latest_year'}), on='iso3')
d1['change_pp'] = d1['access_latest'] - d1['access_2010']
# Reference lines, 2024: Africa (population-weighted mean of the 54 countries, weights SP.POP.TOTL 2024), WDI aggregates SSF and WLD
pop24 = rc.wb('SP.POP.TOTL', rc.AFRICA, start=2024)[['iso3', 'value']].rename(columns={'value': 'population_2024'})
d1 = d1.merge(pop24, on='iso3', how='left')
afr_w = (d1.access_latest * d1.population_2024).sum() / d1.population_2024.sum(); afr_u = d1.access_latest.mean()
agg = rc.wb('EG.ELC.ACCS.ZS', ['SSF', 'WLD'], mrnev=1).set_index('iso3')
ssa24, wld24 = agg.loc['SSF', 'value'], agg.loc['WLD', 'value']
agg10 = rc.wb('EG.ELC.ACCS.ZS', ['SSF', 'WLD'], start=2010).set_index('iso3')
REF_DASH = (0, (3, 2))
dumbbell(d1, 'access_2010', 'access_latest', 'figs/fig-access-2010-2024', a_name='2010', b_name='2024',
         a_col=GREY, b_col=GREEN, highlight=set(FOCUS), green_labels=EAST_EV, xlabel='Share of population with access to electricity (%)',
         refs=[(ssa24, f'SUB-SAHARAN AFRICA {ssa24:.0f}%', BLUE, REF_DASH, 0), (afr_w, f'AFRICA {afr_w:.0f}% (POP.-WEIGHTED)', RED, REF_DASH, 1),
               (wld24, f'WORLD {wld24:.0f}%', INK, REF_DASH, 0)], maxh=6.4)
sheets['F-access 2010-2024'] = d1
src('Electricity access 2010 vs 2024', 'Access to electricity (EG.ELC.ACCS.ZS)', '% of population', '2010, 2024',
    f'{len(d1)} African countries', 'World Bank WDI (SDG 7.1.1 database)', WDI + 'EG.ELC.ACCS.ZS')
k = d1.set_index('iso3')
for i in FOCUS: num(f'access {i}: 2010 {k.loc[i, "access_2010"]:.1f} -> {int(k.loc[i, "latest_year"])} {k.loc[i, "access_latest"]:.1f} (+{k.loc[i, "change_pp"]:.1f} pp)')
num(f'access years: {sorted(d1.latest_year.unique())}; n={len(d1)}; rank of KEN in 2024: {int(d1.access_latest.rank(ascending=False)[d1.iso3=="KEN"].iloc[0])}')
num(f'countries above KEN 2024: {list(d1[d1.access_latest > k.loc["KEN", "access_latest"]].iso3)}')
num(f'KEN gain rank: {int(d1.change_pp.rank(ascending=False)[d1.iso3=="KEN"].iloc[0])}; biggest gains: {d1.nlargest(5, "change_pp")[["iso3", "change_pp"]].round(1).values.tolist()}')
num(f'countries below 50% in 2024: {(d1.access_latest < 50).sum()}')
ssa = rc.wb('EG.ELC.ACCS.ZS', ['SSF'], mrnev=1); num(f'SSA access {ssa.year.iloc[0]}: {ssa.value.iloc[0]:.1f}')
num(f'REF access 2024: Africa pop-weighted {afr_w:.1f} (unweighted mean {afr_u:.1f}; pop {d1.population_2024.sum()/1e6:.0f}m, n={d1.population_2024.notna().sum()}); SSF {ssa24:.1f}; WLD {wld24:.1f}; 2010 SSF {agg10.loc["SSF","value"]:.1f} WLD {agg10.loc["WLD","value"]:.1f}')
src('Electricity access 2010 vs 2024 (reference lines)', 'Access to electricity (EG.ELC.ACCS.ZS) for SSF and WLD; Africa = mean of 54 countries weighted by population (SP.POP.TOTL)',
    '% of population', '2024', 'Sub-Saharan Africa, World, Africa (54)', 'World Bank WDI', WDI + 'EG.ELC.ACCS.ZS')

# =====================================================================================
# 2. Urban vs rural electricity access, latest year (dumbbell)
# =====================================================================================
print('fig02 urban rural')
ur = rc.wb('EG.ELC.ACCS.UR.ZS', rc.AFRICA, mrnev=1)
ru = rc.wb('EG.ELC.ACCS.RU.ZS', rc.AFRICA, mrnev=1)
d2 = ur[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'urban', 'year': 'urban_year'}).merge(
    ru[['iso3', 'year', 'value']].rename(columns={'value': 'rural', 'year': 'rural_year'}), on='iso3')
d2 = d2[(d2.urban_year == 2024) & (d2.rural_year == 2024)].copy()
# Chad excluded: WDI reports rural access of 100% against urban 51% and national 13.4% in 2024, an evident data error
d2 = d2[d2.iso3 != 'TCD'].copy()
d2['gap_pp'] = d2['urban'] - d2['rural']
aur = rc.wb('EG.ELC.ACCS.UR.ZS', ['SSF', 'WLD'], mrnev=1).set_index('iso3'); aru = rc.wb('EG.ELC.ACCS.RU.ZS', ['SSF', 'WLD'], mrnev=1).set_index('iso3')
REFS2 = dict(ssa_urban=aur.loc['SSF', 'value'], wld_urban=aur.loc['WLD', 'value'], ssa_rural=aru.loc['SSF', 'value'], wld_rural=aru.loc['WLD', 'value'])
dumbbell(d2, 'rural', 'urban', 'figs/fig-urban-rural-access', a_name='Rural', b_name='Urban', a_col=SUN, b_col=GREEN,
         highlight=set(FOCUS), green_labels=EAST_EV, xlabel='Share of urban and rural population with access to electricity, 2024 (%)', xmax=112,
         refs=[(REFS2['ssa_rural'], f'SSA RURAL {REFS2["ssa_rural"]:.0f}%', '#B07F1C', (0, (3, 2)), 0),
               (REFS2['ssa_urban'], f'SSA URBAN {REFS2["ssa_urban"]:.0f}%', GREEN, (0, (3, 2)), 0),
               (REFS2['wld_rural'], f'WORLD RURAL {REFS2["wld_rural"]:.0f}%', '#B07F1C', (0, (1, 1.5)), 1),
               (REFS2['wld_urban'], f'WORLD URBAN {REFS2["wld_urban"]:.0f}%', GREEN, (0, (1, 1.5)), 2),
               (100, 'SDG 7.1 GOAL: 100% BY 2030', INK, '-', 3)], maxh=6.35)
sheets['F-urban rural access'] = d2
src('Urban vs rural electricity access', 'Access to electricity, urban / rural (EG.ELC.ACCS.UR.ZS, EG.ELC.ACCS.RU.ZS)',
    '% of urban / rural population', '2024', f'{len(d2)} African countries with both values for 2024', 'World Bank WDI', WDI + 'EG.ELC.ACCS.UR.ZS')
k2 = d2.set_index('iso3')
for i in FOCUS: num(f'urban/rural {i}: urban {k2.loc[i, "urban"]:.1f} rural {k2.loc[i, "rural"]:.1f} gap {k2.loc[i, "gap_pp"]:.1f}')
num('REF urban/rural 2024: ' + ', '.join(f'{k} {v:.1f}' for k, v in REFS2.items()))
src('Urban vs rural electricity access (reference lines)', 'EG.ELC.ACCS.UR.ZS and EG.ELC.ACCS.RU.ZS for SSF and WLD; SDG target 7.1 (universal access by 2030)',
    '% of urban / rural population', '2024', 'Sub-Saharan Africa, World', 'World Bank WDI; UN SDG target 7.1', WDI + 'EG.ELC.ACCS.UR.ZS')
num(f'urban-rural n={len(d2)}; median gap {d2.gap_pp.median():.1f}; urban>=90: {(d2.urban >= 90).sum()}; rural<50: {(d2.rural < 50).sum()}')

# =====================================================================================
# 3. GDP per capita vs electricity access (scatter)
# =====================================================================================
print('fig03 scatter')
gdp = rc.wb('NY.GDP.PCAP.KD', rc.AFRICA, mrnev=1)   # latest (2025), used only in the fact strips
gdp24 = rc.wb('NY.GDP.PCAP.KD', rc.AFRICA, start=2024)  # same year as access, for the scatter
d3 = acc[['iso3', 'country', 'value']].rename(columns={'value': 'access_2024'}).merge(
    gdp24[['iso3', 'year', 'value']].rename(columns={'value': 'gdp_pc_2015usd', 'year': 'gdp_year'}), on='iso3')
d3 = d3[d3.gdp_year == 2024].copy()
xs_ = np.log10(d3.gdp_pc_2015usd); bb = np.polyfit(xs_, d3.access_2024, 1)
fig, ax = plt.subplots(figsize=(rc.W, 3.5)); d3['region'] = d3.iso3.map(rc.region)
for reg, g in d3.groupby('region'):
    on = g.iso3.isin(FOCUS)
    ax.scatter(g.gdp_pc_2015usd[~on], g.access_2024[~on], s=20, color=rc.tint(rc.REGION_COLOURS[reg], 0.35), lw=0, zorder=2)
    ax.scatter(g.gdp_pc_2015usd[on], g.access_2024[on], s=34, color=rc.REGION_COLOURS[reg], lw=0.8, edgecolor=INK, zorder=3)
xx = np.linspace(xs_.min(), xs_.max(), 50); yy = bb[0] * xx + bb[1]; keep = yy <= 100
ax.plot(10 ** xx[keep], yy[keep], color=MUTE, lw=0.8, ls=(0, (3, 2)), zorder=1)
xe, ye = 10 ** xx[keep][-1], yy[keep][-1]
ax.annotate('EXPECTED ACCESS AT\nTHIS INCOME (TREND)', (xe, ye), xytext=(6, -2), textcoords='offset points',
            fontsize=5.8, family=rc.MONO, color=MUTE, ha='left', va='top')
OFF = {'KEN': (5, 3), 'RWA': (-8, 5), 'UGA': (-7, -11), 'ETH': (-40, 4), 'TZA': (6, -10), 'NGA': (5, -9), 'ZAF': (-58, 3), 'COD': (5, -3)}
for _, r in d3[d3.iso3.isin(OFF)].iterrows():
    ax.annotate(r.country, (r.gdp_pc_2015usd, r.access_2024), xytext=OFF[r.iso3], textcoords='offset points', fontsize=7,
                fontweight='bold' if r.iso3 in FOCUS else 'normal', color=INK, ha='right' if OFF[r.iso3][0] < 0 else 'left')
ax.set_xscale('log'); ticks = [250, 500, 1000, 2000, 5000, 10000, 20000]
ax.set_xticks(ticks); ax.set_xticklabels([f'${t:,}' for t in ticks], fontsize=7); ax.minorticks_off(); ax.tick_params(axis='y', labelsize=7)
ax.set_ylim(0, 106); ax.set_xlim(200, 25000)
ax.set_xlabel('GDP per capita, constant 2015 US$ (log scale), 2024', color=MUTE, fontsize=7.5)
ax.set_ylabel('Access to electricity, 2024 (% of population)', color=MUTE, fontsize=7.5)
ax.grid(color=LINE, lw=0.4); ax.set_axisbelow(True)
regs = [r for r in rc.REGION_COLOURS if r in set(d3.region)]
mono_legend(fig, [sq(rc.REGION_COLOURS[r]) for r in regs], regs)
fig.tight_layout(rect=(0, 0, 1, 0.94)); rc.save(fig, d3, 'figs/fig-gdp-access')
sheets['F-gdp vs access'] = d3
src('GDP per capita vs electricity access', 'GDP per capita (NY.GDP.PCAP.KD); access to electricity (EG.ELC.ACCS.ZS)',
    'constant 2015 US$; % of population', f'GDP {d3.gdp_year.min()}-{d3.gdp_year.max()}; access 2024', f'{len(d3)} African countries', 'World Bank WDI', WDI + 'NY.GDP.PCAP.KD')
xs = np.log10(d3.gdp_pc_2015usd); b = np.polyfit(xs, d3.access_2024, 1)
d3['fitted'] = b[0] * xs + b[1]; d3['above_fit_pp'] = d3.access_2024 - d3.fitted
k3 = d3.set_index('iso3')
for i in FOCUS: num(f'gdp {i}: {k3.loc[i, "gdp_pc_2015usd"]:.0f} ({k3.loc[i, "gdp_year"]}) access {k3.loc[i, "access_2024"]:.1f} above fit {k3.loc[i, "above_fit_pp"]:.1f}')
num(f'gdp years {sorted(d3.gdp_year.unique())}; n={len(d3)}; slope per 10x GDP {b[0]:.1f} pp; corr(log) {np.corrcoef(xs, d3.access_2024)[0,1]:.2f}')
num(f'furthest above: {d3.nlargest(3, "above_fit_pp")[["iso3", "gdp_pc_2015usd", "access_2024", "above_fit_pp"]].round(1).values.tolist()}; furthest below: {d3.nsmallest(3, "above_fit_pp")[["iso3", "gdp_pc_2015usd", "access_2024", "above_fit_pp"]].round(1).values.tolist()}')
num(f'gdp missing 2024: {sorted(set(acc.iso3) - set(d3.iso3))}')
num(f'countries poorer than KEN with higher access: {list(d3[(d3.gdp_pc_2015usd < k3.loc["KEN","gdp_pc_2015usd"]) & (d3.access_2024 > k3.loc["KEN","access_2024"])].iso3)}')

# =====================================================================================
# 3b. Choropleth maps of Africa: electricity access 2024 (WDI) and renewable share of generation 2024 (OWID)
#     Country polygons: Natural Earth 1:50m admin-0 countries (public domain), Lambert azimuthal equal-area projection
# =====================================================================================
print('fig03b maps')
import json, urllib.request
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Rectangle
NE_URL = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson'
NE = json.loads(rc._get(NE_URL, 'ne_50m_admin_0_countries.geojson'))
LON0, LAT0 = np.radians(18.0), np.radians(1.0)

def laea(lon, lat):
    lam, phi = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    k = np.sqrt(2 / (1 + np.sin(LAT0) * np.sin(phi) + np.cos(LAT0) * np.cos(phi) * np.cos(lam - LON0)))
    return k * np.cos(phi) * np.sin(lam - LON0), k * (np.cos(LAT0) * np.sin(phi) - np.sin(LAT0) * np.cos(phi) * np.cos(lam - LON0))

def feat_iso(p):
    if p['ADM0_A3'] == 'SOL': return 'SOM'   # Somaliland is shown with Somalia, as in the World Bank data
    return p['ISO_A3_EH']

def feat_path(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    verts, codes = [], []
    for poly in polys:
        for ring in poly:
            r = np.array(ring); x, y = laea(r[:, 0], r[:, 1])
            verts += list(zip(x, y)); codes += [MPath.MOVETO] + [MPath.LINETO] * (len(r) - 2) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)

def in_view(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    pts = np.vstack([np.array(p[0]) for p in polys])
    return ((pts[:, 0] > -40) & (pts[:, 0] < 75) & (pts[:, 1] > -45) & (pts[:, 1] < 48)).any()

ISLANDS = {'CPV', 'COM', 'MUS', 'SYC', 'STP'}
LABEL_AT = {'KEN': (50, 4.5), 'UGA': (27, 7.5), 'RWA': (23, -3.5), 'TZA': (49, -9.5), 'ETH': (50, 12.5), 'NGA': (1.0, -3.0)}

def africa_map(values, out, bins, colours, legend_title, value_fmt, note_missing):
    """values: dict iso3 -> value. Binned choropleth with legend; focus countries outlined and labelled."""
    gl, gt = np.meshgrid(np.linspace(-26, 61, 60), np.linspace(-36, 38, 60)); gx, gy = laea(gl, gt)
    X0, X1, Y0, Y1 = gx.min(), gx.max(), gy.min(), gy.max()
    fig, ax = plt.subplots(figsize=(rc.W, min(4.7, rc.W * (Y1 - Y0) / (X1 - X0))))
    ax.set_position([0, 0, 1, 1])
    ax.set_facecolor('#F3F6F7')
    def colour(v):
        if v is None or pd.isna(v): return None
        for lo, hi, c in zip(bins[:-1], bins[1:], colours):
            if v <= hi: return c
        return colours[-1]
    cents = {}
    for f in NE['features']:
        p, g = f['properties'], f['geometry']
        if g is None or not in_view(g): continue
        iso = feat_iso(p); path = feat_path(g)
        if iso in rc.AFRICA or p['ADM0_A3'] == 'SAH':
            c = colour(values.get(iso))
            if c is None:
                ax.add_patch(PathPatch(path, facecolor='#E4E2DC', edgecolor='white', lw=0.45, hatch='////', zorder=2))
            else:
                ax.add_patch(PathPatch(path, facecolor=c, edgecolor='white', lw=0.45, zorder=2))
            ax.add_patch(PathPatch(path, facecolor='none', edgecolor='#8D8A83', lw=0.25, zorder=2.5))
            if iso in FOCUS: ax.add_patch(PathPatch(path, facecolor='none', edgecolor=INK, lw=1.3, zorder=4))
            if p['ADM0_A3'] != 'SOL':
                lx, ly = laea(p['LABEL_X'], p['LABEL_Y']); cents[iso] = (lx, ly)
        else:
            ax.add_patch(PathPatch(path, facecolor='#E7E5E0', edgecolor='white', lw=0.4, zorder=1))
    for iso in ISLANDS:   # small island states: a marker so that their colour is visible
        c = colour(values.get(iso)); x, y = cents[iso]
        ax.scatter([x], [y], s=46, facecolor=c or '#E4E2DC', edgecolor=INK, lw=0.6, zorder=5, hatch=None if c else '////')
    for iso, (lon, lat) in LABEL_AT.items():
        tx, ty = laea(lon, lat); x, y = cents[iso]; v = values.get(iso)
        ax.annotate(f'{rc.SHORT.get(iso, d1.set_index("iso3").loc[iso, "country"])}  {value_fmt(v)}', (x, y), xytext=(tx, ty), textcoords='data',
                    fontsize=7.4, fontweight='bold', color=INK, ha='left' if lon > 30 else 'right', va='center', zorder=6,
                    bbox=dict(facecolor='white', edgecolor='none', pad=0.8, alpha=0.9),
                    arrowprops=dict(arrowstyle='-', color=INK, lw=0.6, shrinkA=0, shrinkB=1))
    ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='datalim'); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_visible(False)
    # legend: binned colour bar in the South Atlantic
    lax = ax.inset_axes([0.03, 0.06, 0.34, 0.05])
    for i, c in enumerate(colours): lax.add_patch(Rectangle((i, 0), 1, 1, facecolor=c, edgecolor='white', lw=0.6))
    lax.set_xlim(0, len(colours)); lax.set_ylim(0, 1); lax.set_yticks([])
    lax.set_xticks(range(len(bins))); lax.set_xticklabels([f'{b:g}' for b in bins], fontsize=6.6); lax.tick_params(length=2, pad=1.5)
    for s_ in lax.spines.values(): s_.set_visible(False)
    lax.set_title(legend_title, loc='left', family=rc.MONO, fontsize=6.2, color=MUTE, pad=3)
    nax = ax.inset_axes([0.03, 0.005, 0.34, 0.03]); nax.add_patch(Rectangle((0, 0), 0.07, 1, facecolor='#E4E2DC', hatch='////', edgecolor='white'))
    nax.text(0.1, 0.5, note_missing, fontsize=6.0, family=rc.MONO, color=MUTE, va='center'); nax.set_xlim(0, 1); nax.set_ylim(0, 1); nax.axis('off')
    data = pd.DataFrame([{'iso3': k, 'value': v} for k, v in values.items()])
    rc.save(fig, data, out)

ACC_BINS, ACC_COLS = [0, 25, 50, 75, 90, 100], ['#F1EBC9', '#C9DDA6', '#86BC8F', '#3E8E6E', '#1D5C4A']
africa_map(dict(zip(d1.iso3, d1.access_latest)), 'figs/fig-map-access', ACC_BINS, ACC_COLS,
           'ACCESS TO ELECTRICITY, 2024 (% OF POPULATION)', lambda v: f'{v:.0f}%', 'NO DATA (WESTERN SAHARA)')
sheets['F-map access 2024'] = d1[['iso3', 'country', 'access_latest', 'latest_year', 'population_2024']]
src('Map: electricity access 2024', 'Access to electricity (EG.ELC.ACCS.ZS); country polygons Natural Earth 1:50m admin-0', '% of population', '2024',
    '54 African countries (Somaliland drawn with Somalia; Western Sahara no data)', 'World Bank WDI; Natural Earth', WDI + 'EG.ELC.ACCS.ZS')
num(f'MAP access bins {ACC_BINS}: counts ' + str(pd.cut(d1.access_latest, ACC_BINS, include_lowest=True).value_counts().sort_index().tolist()))

e_map = rc.owid_energy()
ren = e_map[e_map.iso_code.isin(rc.AFRICA) & (e_map.year == 2024)].dropna(subset=['renewables_share_elec'])
REN_BINS, REN_COLS = [0, 10, 25, 50, 75, 90, 100], ['#EDE6D6', '#D3DEE6', '#A9C2D6', '#7099BB', '#3F6E98', '#1D4466']
africa_map(dict(zip(ren.iso_code, ren.renewables_share_elec)), 'figs/fig-map-renewables', REN_BINS, REN_COLS,
           'RENEWABLE SHARE OF ELECTRICITY GENERATION, 2024 (%)', lambda v: f'{v:.0f}%', 'NO 2024 DATA')
sheets['F-map renewables 2024'] = ren[['iso_code', 'country', 'renewables_share_elec']].rename(columns={'iso_code': 'iso3'})
src('Map: renewable share of electricity 2024', 'renewables_share_elec; country polygons Natural Earth 1:50m admin-0', '% of generation', '2024',
    f'{len(ren)} African countries with 2024 data', 'Our World in Data energy dataset (Ember; Energy Institute); Natural Earth', OWID)
num(f'MAP renewables bins {REN_BINS}: counts ' + str(pd.cut(ren.renewables_share_elec, REN_BINS, include_lowest=True).value_counts().sort_index().tolist()) + f'; missing {sorted(set(rc.AFRICA) - set(ren.iso_code))}')

# =====================================================================================
# 3c. Road network maps: Natural Earth 1:10m roads over electricity access (Africa) and rural access (East Africa)
#     Same road layer and styling on both; the layer underneath is the impact. Natural Earth roads are a generalised
#     network of main roads, not every road, and say nothing about road quality or density.
# =====================================================================================
print('fig03c road maps')
import ritamap as rm
R = rm.roads()   # continent == 'Africa'; in Africa the `type` field is only Major Highway / Road / Unknown, so classes use scalerank
road_main = [a for a, s_, t_ in R if s_ <= rm.ROAD_MAIN]; road_other = [a for a, s_, t_ in R if s_ > rm.ROAD_MAIN]
ROAD_LAYERS = [(road_other, '#8C877C', 0.3, 'OTHER ROADS (NE SCALE RANK 5-10)'), (road_main, '#2B2A27', 0.62, 'PRINCIPAL ROADS (NE SCALE RANK 3-4)')]
rk = rm.line_km_by_country([(a, 'principal' if s_ <= rm.ROAD_MAIN else 'other') for a, s_, t_ in R])
rk = rk.pivot_table(index='iso3', columns='key', values='km', fill_value=0).reset_index()
rk = rk.rename(columns={'principal': 'principal_roads_km_ne', 'other': 'other_roads_km_ne'})
num(f'ROADS NE10m Africa: {len(R)} line parts; types {pd.Series([t_ for _, _, t_ in R]).value_counts().to_dict()}; '
    f'principal (rank<=4) {rk.principal_roads_km_ne.sum():,.0f} km, other (5-10) {rk.other_roads_km_ne.sum():,.0f} km; outside any country outline '
    f'{rk.loc[rk.iso3 == "", ["principal_roads_km_ne", "other_roads_km_ne"]].sum().round(0).tolist()} km')
rk = rk[rk.iso3.isin(rc.AFRICA)]
# Map 1: roads over electricity access 2024 (same data, bins and palette as the access map, lightened)
d1r = d1[['iso3', 'country', 'access_latest']].rename(columns={'access_latest': 'access_2024'}).merge(rk, on='iso3', how='left').fillna({'principal_roads_km_ne': 0, 'other_roads_km_ne': 0})
d1r['below_50'] = d1r.access_2024 < 50
LAB_R = {i: f'{rc.SHORT.get(i, d1.set_index("iso3").loc[i, "country"])}  {d1.set_index("iso3").loc[i, "access_latest"]:.0f}%' for i in FOCUS}
rm.roads_choropleth_map(dict(zip(d1.iso3, d1.access_latest)), 'figs/fig-map-roads-access', ACC_BINS, ACC_COLS,
                        'ACCESS TO ELECTRICITY, 2024 (% OF POPULATION)', 'NO DATA (WESTERN SAHARA)', focus=FOCUS,
                        labels={i: (lo, la, 'left' if lo > 30 else 'right') for i, (lo, la) in LABEL_AT.items()}, label_text=LAB_R,
                        road_layers=ROAD_LAYERS, legend_box=(0.02, 0.02, 0.38, 0.22), data=d1r)
sheets['F-map roads and access'] = d1r
src('Map: road network over electricity access 2024', 'Natural Earth 1:10m roads (generalised main-road network; scalerank 3-4 principal, 5-10 other), '
    'length per country computed from the layer; access to electricity (EG.ELC.ACCS.ZS)', 'km in the Natural Earth layer; % of population', 'roads: Natural Earth 10m (current release); access 2024',
    '54 African countries', 'Natural Earth; World Bank WDI', 'https://www.naturalearthdata.com/downloads/10m-cultural-vectors/roads/')
lo50 = d1r[d1r.below_50]
num(f'ROADS x ACCESS: {len(lo50)} countries below 50% hold {lo50.principal_roads_km_ne.sum():,.0f} of {d1r.principal_roads_km_ne.sum():,.0f} km principal roads '
    f'({lo50.principal_roads_km_ne.sum() / d1r.principal_roads_km_ne.sum() * 100:.1f}%) and {lo50.other_roads_km_ne.sum():,.0f} of {d1r.other_roads_km_ne.sum():,.0f} km other roads '
    f'({lo50.other_roads_km_ne.sum() / d1r.other_roads_km_ne.sum() * 100:.1f}%); countries {sorted(lo50.iso3)}; focus below 50: {sorted(set(lo50.iso3) & set(FOCUS))}')
for r in d1r[d1r.iso3.isin(FOCUS)].itertuples(): num(f'ROADS {r.iso3}: principal {r.principal_roads_km_ne:,.0f} km, other {r.other_roads_km_ne:,.0f} km (NE layer); access {r.access_2024:.1f}')
# Map 2: East Africa zoom, roads over rural access 2024 (the Fig. urban-rural data), cities and seaports
EA_VIEW = (25.5, 52.5, -12.0, 15.0)
pp = rm.ne10('ne_10m_populated_places')
cities = pd.DataFrame([dict(name=f['properties']['NAME'], adm0=f['properties']['ADM0_A3'], capital=f['properties']['ADM0CAP'], pop=f['properties']['POP_MAX'],
                            lon=f['geometry']['coordinates'][0], lat=f['geometry']['coordinates'][1]) for f in pp['features']])
cities = cities[(cities.lon > EA_VIEW[0]) & (cities.lon < EA_VIEW[1]) & (cities.lat > EA_VIEW[2]) & (cities.lat < EA_VIEW[3])
                & (cities['pop'] >= 200000) & cities.adm0.isin(set(rc.AFRICA) | {'SOL'})].sort_values('pop', ascending=False).reset_index(drop=True)
ports = rm.points('ne_10m_ports', 5); ports = ports[ports.name.isin(['Mombasa', 'Dar es Salaam', 'Djibouti'])]
cl = cities.set_index('name')
def city_lab(n, dx, dy, ha):
    r_ = cl.loc[n]; return (n, r_.lon, r_.lat, r_.lon + dx, r_.lat + dy, ha)
CITY_LABELS = [city_lab('Djibouti', 0.8, 0.5, 'left'), city_lab('Addis Ababa', 0.6, 0.6, 'left'), city_lab('Nairobi', 1.0, 0.5, 'left'),
               city_lab('Mombasa', 1.2, -0.4, 'left'), city_lab('Dar es Salaam', -0.7, -0.9, 'right'), city_lab('Kampala', -0.6, 0.7, 'right'),
               city_lab('Kigali', -0.9, 0.2, 'right'), city_lab('Kisumu', -0.6, -0.9, 'right'), city_lab('Nakuru', 0.6, 1.0, 'left')]
EA = ['ETH', 'KEN', 'UGA', 'RWA', 'TZA']
k2e = d2.set_index('iso3')
LAB_EA = {'ETH': (44.6, 14.0, 'left'), 'KEN': (43.6, -3.6, 'left'), 'UGA': (26.3, 4.4, 'left'), 'RWA': (26.3, -4.6, 'left'), 'TZA': (26.3, -9.4, 'left')}
gx_, gy_ = rm.laea(*np.meshgrid(np.linspace(EA_VIEW[0], EA_VIEW[1], 60), np.linspace(EA_VIEW[2], EA_VIEW[3], 60)))
d2r = d2[['iso3', 'country', 'urban', 'rural', 'gap_pp']].merge(rk, on='iso3', how='left')
rm.roads_choropleth_map(dict(zip(d2.iso3, d2.rural)), 'figs/fig-map-roads-east-africa', ACC_BINS, ACC_COLS, 'RURAL ACCESS TO ELECTRICITY, 2024 (%)',
                        None, view=EA_VIEW, focus=EA, labels=LAB_EA,
                        label_text={i: f'{rc.SHORT.get(i, k2e.loc[i, "country"])}\nurban {k2e.loc[i, "urban"]:.0f}%, rural {k2e.loc[i, "rural"]:.0f}%' for i in EA},
                        road_layers=[(road_other, '#8C877C', 0.35, ROAD_LAYERS[0][3]), (road_main, '#2B2A27', 0.9, ROAD_LAYERS[1][3])],
                        cities=cities, city_labels=CITY_LABELS, ports=ports, legend_box=(0.625, 0.01, 0.37, 0.195),
                        size=(rc.W, rc.W * (gy_.max() - gy_.min()) / (gx_.max() - gx_.min())), data=d2r)
sheets['F-map roads East Africa'] = d2r
sheets['F-map East Africa cities'] = pd.concat([cities.assign(layer='populated place (POP_MAX >= 200,000)'),
                                               ports[['name', 'lon', 'lat', 'scalerank', 'iso3']].assign(layer='seaport (NE ports)')], ignore_index=True)
src('Map: East Africa road network over rural electricity access 2024', 'Natural Earth 1:10m roads (generalised), populated places (POP_MAX >= 200,000) and ports; '
    'rural access to electricity (EG.ELC.ACCS.RU.ZS), urban access (EG.ELC.ACCS.UR.ZS)', 'km in the Natural Earth layer; people; % of rural / urban population',
    'roads, places, ports: Natural Earth 10m (current release); access 2024', 'East Africa window 25.5-52.5E, 12S-15N', 'Natural Earth; World Bank WDI',
    'https://www.naturalearthdata.com/downloads/10m-cultural-vectors/')
for i in EA: num(f'EAST AFRICA {i}: urban {k2e.loc[i, "urban"]:.1f} rural {k2e.loc[i, "rural"]:.1f} gap {k2e.loc[i, "gap_pp"]:.1f}')
num(f'EAST AFRICA cities >=200k in window: {len(cities)}; largest {cities.head(8)[["name", "pop"]].values.tolist()}; ports {ports.name.tolist()}')

# =====================================================================================
# 4. Renewable share of electricity generation, 2024 (OWID), ranked bars
# =====================================================================================
print('fig04 renewables')
e = rc.owid_energy()
ea = e[e.iso_code.isin(rc.AFRICA) & (e.year == 2024)].dropna(subset=['renewables_share_elec'])
d4 = ea[['iso_code', 'country', 'renewables_share_elec', 'carbon_intensity_elec']].rename(columns={'iso_code': 'iso3'}).copy()
d4['country'] = d4['country'].replace({'Democratic Republic of Congo': 'DR Congo', 'Central African Republic': 'CAR', 'Equatorial Guinea': 'Eq. Guinea', 'Sao Tome and Principe': 'São Tomé & Príncipe', 'Cote d\'Ivoire': "Côte d'Ivoire"})
africa_ren = e[(e.country == 'Africa') & (e.year == 2024)]['renewables_share_elec'].iloc[0]
rc.hbar(d4, 'renewables_share_elec', 'figs/fig-renewable-electricity', highlight=set(FOCUS), xmax=112, unit='%',
        ref=(africa_ren, f'AFRICA {africa_ren:.0f}%'))
sheets['F-renewable electricity'] = d4
src('Renewable share of electricity', 'renewables_share_elec', '% of electricity generation', '2024',
    f'{len(d4)} African countries', 'Our World in Data energy dataset (Ember; Energy Institute)', OWID)
k4 = d4.set_index('iso3')
for i in FOCUS + ['ZAF']: num(f'renewables {i}: {k4.loc[i, "renewables_share_elec"]:.1f}% ; carbon intensity {k4.loc[i, "carbon_intensity_elec"]:.0f} g/kWh')
num(f'Africa renewables 2024 {africa_ren:.1f}; n={len(d4)}; countries >=90%: {list(d4[d4.renewables_share_elec >= 90].iso3)}')
num(f'KEN rank renewables: {int(d4.renewables_share_elec.rank(ascending=False)[d4.iso3=="KEN"].iloc[0])}')

# =====================================================================================
# 5. Electricity mix of focus countries, 2024 (stacked bars, carbon intensity at right)
# =====================================================================================
print('fig05 mix')
parts = [('hydro_share_elec', 'Hydro', '#3E7CA6'), ('other_renewables_share_elec_exc_biofuel', 'Geothermal and other', GREEN),
         ('wind_share_elec', 'Wind', '#7FA33B'), ('solar_share_elec', 'Solar', SUN), ('biofuel_share_elec', 'Bioenergy', '#A88B5C'),
         ('nuclear_share_elec', 'Nuclear', '#6B3F87'), ('fossil_share_elec', 'Fossil fuels', '#8A877F')]
order = ['ETH', 'UGA', 'KEN', 'RWA', 'TZA', 'NGA', 'ZAF']
m = e[(e.iso_code.isin(order)) & (e.year == 2024)].set_index('iso_code').loc[order]
mafr = e[(e.country == 'Africa') & (e.year == 2024)].iloc[0]
rows = []
for iso, r in list(m.iterrows()) + [('AFR', mafr)]:
    row = {'iso3': iso, 'country': 'Africa (all)' if iso == 'AFR' else r['country']}
    for c, _, _ in parts: row[c] = 0.0 if pd.isna(r[c]) else float(r[c])
    row['carbon_intensity_gco2_kwh'] = float(r['carbon_intensity_elec']); row['generation_twh'] = float(r['electricity_generation'])
    rows.append(row)
d5 = pd.DataFrame(rows)
fig, ax = plt.subplots(figsize=(rc.W, 3.0))
y = np.arange(len(d5))[::-1]
left = np.zeros(len(d5))
for c, lab, col in parts:
    ax.barh(y, d5[c], left=left, color=col, height=0.66)
    for yi, l, v in zip(y, left, d5[c]):
        if v >= 7: ax.text(l + v / 2, yi, f'{v:.0f}', ha='center', va='center', fontsize=6.6, color='white')
    left += d5[c].values
for yi, ci in zip(y, d5.carbon_intensity_gco2_kwh):
    ax.text(103, yi, f'{ci:.0f}', va='center', fontsize=7.2, color=INK, fontweight='bold')
ax.text(103, len(d5) - 0.35, 'gCO₂/kWh', fontsize=6.4, family=rc.MONO, color=MUTE, va='bottom')
ax.set_yticks(y); ax.set_yticklabels(d5.country, fontsize=7.6)
for t, iso in zip(ax.get_yticklabels(), d5.iso3):
    if iso in FOCUS: t.set_fontweight('bold')
ax.set_xlim(0, 115); ax.set_xticks([0, 25, 50, 75, 100]); ax.spines['left'].set_visible(False)
ax.set_xlabel('Share of electricity generation, 2024 (%)', color=MUTE, fontsize=7.5); ax.set_ylim(-0.6, len(d5) - 0.1)
mono_legend(fig, [sq(c) for _, _, c in parts], [l for _, l, _ in parts], ncol=4)
fig.tight_layout(rect=(0, 0, 1, 0.9)); rc.save(fig, d5, 'figs/fig-electricity-mix')
sheets['F-electricity mix'] = d5
src('Electricity mix of focus countries', 'hydro, other renewables excl. bioenergy, wind, solar, biofuel, nuclear, fossil shares of electricity; carbon_intensity_elec',
    '% of generation; gCO2 per kWh (life-cycle)', '2024', 'Ethiopia, Uganda, Kenya, Rwanda, Tanzania, Nigeria, South Africa, Africa', 'Our World in Data energy dataset (Ember; Energy Institute)', OWID)
for _, r in d5.iterrows():
    num(f'mix {r.iso3}: ' + ', '.join(f'{lab} {r[c]:.1f}' for c, lab, _ in parts) + f'; CI {r.carbon_intensity_gco2_kwh:.0f}; TWh {r.generation_twh:.1f}')

# =====================================================================================
# 6. Urban population growth, latest year, ranked bars
# =====================================================================================
print('fig06 urban growth')
ug = rc.wb('SP.URB.GROW', rc.AFRICA, mrnev=1)
us = rc.wb('SP.URB.TOTL.IN.ZS', rc.AFRICA, mrnev=1)
d6 = ug[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'urban_pop_growth'}).merge(
    us[['iso3', 'value']].rename(columns={'value': 'urban_share'}), on='iso3')
u00 = rc.wb('SP.URB.TOTL.IN.ZS', rc.AFRICA, start=2000)[['iso3', 'value']].rename(columns={'value': 'urban_share_2000'})
d6 = d6.merge(u00, on='iso3', how='left')
d6['growth_rank_of_54'] = d6.urban_pop_growth.rank(ascending=False, method='min').astype(int)
med = d6.urban_pop_growth.median()
fo = d6.set_index('iso3').loc[['RWA', 'TZA', 'UGA', 'ETH', 'NGA', 'KEN']].reset_index()
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(rc.W, 2.7), gridspec_kw={'width_ratios': [1.35, 1], 'wspace': 0.32})
x = np.arange(len(fo)); wdt = 0.36
ax.bar(x - wdt / 2, fo.urban_share_2000, wdt * 0.92, color=GREY)
ax.bar(x + wdt / 2, fo.urban_share, wdt * 0.92, color=[rc.REGION_COLOURS[rc.region(i)] for i in fo.iso3])
for xi, a, b in zip(x, fo.urban_share_2000, fo.urban_share):
    ax.text(xi - wdt / 2, a + 1, f'{a:.0f}', ha='center', va='bottom', fontsize=6.6, color=MUTE)
    ax.text(xi + wdt / 2, b + 1, f'{b:.0f}', ha='center', va='bottom', fontsize=6.8, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(fo.country, fontsize=7.2); ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_ylim(0, 72)
ax.set_title('URBAN SHARE OF POPULATION (%), 2000 AND 2025', loc='left', family=rc.MONO, fontsize=6.6, color=MUTE)
y = np.arange(len(fo))[::-1]
ax2.barh(y, fo.urban_pop_growth, color=[rc.REGION_COLOURS[rc.region(i)] for i in fo.iso3], height=0.62)
for yi, v, rk in zip(y, fo.urban_pop_growth, fo.growth_rank_of_54): ax2.text(v + 0.08, yi, f'{v:.1f}%  (#{rk})', va='center', fontsize=6.8, zorder=3, bbox=dict(facecolor='white', edgecolor='none', pad=0.6))
ax2.axvline(med, color=MUTE, lw=0.7, ls=(0, (3, 2)), zorder=1); ax2.text(med, len(fo) - 0.45, f'AFRICA MEDIAN {med:.1f}%', fontsize=6.0, family=rc.MONO, color=MUTE, ha='center', va='bottom')
ax2.set_yticks(y); ax2.set_yticklabels(fo.country, fontsize=7.2); ax2.set_xlim(0, 7.6); ax2.set_xticks([]); ax2.set_ylim(-0.6, len(fo) + 0.1)
ax2.spines['left'].set_visible(False); ax2.spines['bottom'].set_visible(False)
ax2.set_title('URBAN GROWTH 2025, % A YEAR (RANK/54)', loc='left', family=rc.MONO, fontsize=6.6, color=MUTE)
fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.12, wspace=0.32); rc.save(fig, d6, 'figs/fig-urban-growth')
sheets['F-urban growth'] = d6
src('Urban population growth', 'Urban population growth (SP.URB.GROW); urban population (SP.URB.TOTL.IN.ZS)',
    'annual %; % of total population', str(sorted(d6.year.unique())), f'{len(d6)} African countries', 'World Bank WDI (UN World Urbanization Prospects)', WDI + 'SP.URB.GROW')
k6 = d6.set_index('iso3')
for i in FOCUS: num(f'urban {i}: growth {k6.loc[i, "urban_pop_growth"]:.2f} share {k6.loc[i, "urban_share"]:.1f} (year {k6.loc[i, "year"]})')
num(f'urban growth n={len(d6)} year={sorted(d6.year.unique())}; median {d6.urban_pop_growth.median():.2f}; ranks: ' +
    str({i: int(d6.urban_pop_growth.rank(ascending=False)[d6.iso3 == i].iloc[0]) for i in FOCUS}))

# =====================================================================================
# 7. Kenya: new electric motorcycle registrations and their share (thesis data)
# =====================================================================================
print('fig07 Kenya registrations')
d7 = pd.DataFrame([
    dict(year=2021, electric=np.nan, total=285203, share_reported=0.5, source='KNBS Economic Survey 2025, via Kempers (2026) s.4.1.2, 4.4.1, App. table'),
    dict(year=2022, electric=366, total=np.nan, share_reported=2.8, source='KNBS / KRA, via Kempers (2026) s.4.3.2, 4.4.1, App. table'),
    dict(year=2023, electric=2557, total=np.nan, share_reported=3.6, source='KNBS / KRA, via Kempers (2026) s.4.3.2, 4.4.1, App. table'),
    dict(year=2024, electric=4862, total=68804, share_reported=7.1, source='KNBS Economic Survey 2025, via Kempers (2026) s.4.4.1'),
    dict(year=2025, electric=25277, total=168286, share_reported=15.3, source='CleanTechnica (2026), via Kempers (2026) s.4.4.1'),
])
d7['share_computed'] = (d7.electric / d7.total * 100).round(2)
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(rc.W, 2.6), gridspec_kw={'width_ratios': [1, 1], 'wspace': 0.35})
dd = d7.dropna(subset=['electric'])
ax.bar(dd.year.astype(str), dd.electric, color=[GREEN if y == 2025 else rc.tint(GREEN, 0.45) for y in dd.year], width=0.62)
for xi, v in zip(dd.year.astype(str), dd.electric): ax.text(xi, v + 500, f'{v:,.0f}', ha='center', va='bottom', fontsize=7.2, fontweight='bold' if v > 20000 else 'normal')
ax.set_title('NEW ELECTRIC MOTORCYCLES REGISTERED', loc='left', family=rc.MONO, fontsize=6.8, color=MUTE)
ax.set_ylim(0, 29000); ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.tick_params(axis='x', labelsize=7.4)
ax2.bar(d7.year.astype(str), d7.share_reported, color=[GREEN if y == 2025 else rc.tint(GREEN, 0.45) for y in d7.year], width=0.62)
for xi, v in zip(d7.year.astype(str), d7.share_reported): ax2.text(xi, v + 0.3, f'{v:.1f}%', ha='center', va='bottom', fontsize=7.2, fontweight='bold' if v > 10 else 'normal')
ax2.set_title('ELECTRIC SHARE OF NEW REGISTRATIONS (%)', loc='left', family=rc.MONO, fontsize=6.8, color=MUTE)
ax2.set_ylim(0, 17.5); ax2.set_yticks([]); ax2.spines['left'].set_visible(False); ax2.tick_params(axis='x', labelsize=7.4)
fig.tight_layout(); rc.save(fig, d7, 'figs/fig-kenya-registrations')
sheets['F-Kenya registrations'] = d7
src('Kenya electric motorcycle registrations', 'New electric motorcycle registrations; total new motorcycle registrations; electric share',
    'units; %', '2021-2025', 'Kenya', 'KNBS Economic Survey 2025, KRA and CleanTechnica (2026), as reported in Kempers (2026), Sections 4.1.2, 4.3.2, 4.4.1 and Appendix document table', THESIS)
num(f'Kenya: 2024 share computed {4862/68804*100:.2f}%; 2025 computed {25277/168286*100:.2f}% vs reported 15.3; growth 2024->2025 x{25277/4862:.1f}; 2022->2025 x{25277/366:.0f}')

# =====================================================================================
# 8. Rider economics in Nairobi: purchase price and energy cost (thesis data)
# =====================================================================================
print('fig08 rider economics')
d8a = pd.DataFrame([dict(item='Used petrol motorcycle', low=40000, high=70000), dict(item='New petrol motorcycle', low=143000, high=143000),
                    dict(item='New electric motorcycle with batteries', low=390000, high=390000)])
d8b = pd.DataFrame([dict(item='Petrol (3 litres at KES 175)', kes=525), dict(item='Electric (one battery charge)', kes=80)])
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(rc.W, 2.3), gridspec_kw={'width_ratios': [1.25, 1], 'wspace': 0.55})
ya = np.arange(3)[::-1]; cols = [rc.tint(RED, 0.45), RED, GREEN]
for yi, (_, r), c in zip(ya, d8a.iterrows(), cols):
    if r.low == r.high: ax.barh(yi, r.high, color=c, height=0.6); lab = f'{r.high/1000:,.0f}k'
    else:
        ax.barh(yi, r.low, color=c, height=0.6); ax.barh(yi, r.high - r.low, left=r.low, color=rc.tint(RED, 0.75), height=0.6); lab = f'{r.low/1000:.0f}–{r.high/1000:.0f}k'
    ax.text(r.high + 6000, yi, lab, va='center', fontsize=7.4, fontweight='bold' if c == GREEN else 'normal')
ax.set_yticks(ya); ax.set_yticklabels(['Used petrol', 'New petrol', 'New electric'], fontsize=7.6)
ax.set_xlim(0, 470000); ax.set_xticks([]); ax.spines['left'].set_visible(False); ax.spines['bottom'].set_visible(False)
ax.set_title('PURCHASE PRICE, KES', loc='left', family=rc.MONO, fontsize=6.8, color=MUTE)
yb = np.arange(2)[::-1]
ax2.barh(yb, d8b.kes, color=[RED, GREEN], height=0.6)
for yi, v in zip(yb, d8b.kes): ax2.text(v + 10, yi, f'KES {v}', va='center', fontsize=7.4, fontweight='bold')
ax2.set_yticks(yb); ax2.set_yticklabels(['Petrol', 'Electric'], fontsize=7.6)
ax2.set_xlim(0, 680); ax2.set_xticks([]); ax2.spines['left'].set_visible(False); ax2.spines['bottom'].set_visible(False)
ax2.set_title('ENERGY COST FOR 80–100 KM, KES', loc='left', family=rc.MONO, fontsize=6.8, color=MUTE)
fig.tight_layout(); rc.save(fig, pd.concat([d8a.assign(panel='purchase price KES'), d8b.assign(panel='energy cost for 80-100 km, KES')]), 'figs/fig-rider-economics')
sheets['F-rider economics'] = pd.concat([d8a.assign(panel='purchase price KES'), d8b.assign(panel='energy cost for 80-100 km, KES')])
src('Rider economics (purchase price, energy cost)', 'Motorcycle prices; energy cost for 80-100 km', 'KES', '2025-2026',
    'Nairobi, Kenya', 'Kempers (2026), Sections 5.2.2.1 and 6.1.3 (case-firm rider data citing EPRA pump price of KES 175/litre; interview evidence)', THESIS)
num(f'price ratio electric/new petrol {390000/143000:.2f}; energy ratio petrol/electric {525/80:.2f}; saving per 80-100 km KES {525-80}; electric share of petrol cost {80/525*100:.0f}%')

# =====================================================================================
# 9. Coded extracts by domain and stakeholder (thesis Table 5.2), stacked bars
# =====================================================================================
print('fig09 extracts')
d9 = pd.DataFrame({'domain': ['Technological', 'Economic', 'Social', 'Individual', 'Institutional', 'Epistemic'],
                   'Electric riders': [38, 32, 18, 16, 14, 12], 'Petrol riders': [24, 19, 12, 14, 8, 9], 'Mechanics': [18, 8, 2, 4, 1, 3],
                   'Financier': [2, 6, 1, 1, 3, 1], 'Firm staff': [12, 14, 6, 2, 8, 4], 'Policy expert': [4, 3, 2, 1, 6, 2]})
grp = ['Electric riders', 'Petrol riders', 'Mechanics', 'Financier', 'Firm staff', 'Policy expert']
gcol = [GREEN, rc.tint(GREEN, 0.5), RED, SUN, BLUE, '#8A877F']
d9['total'] = d9[grp].sum(axis=1)
assert d9.total.tolist() == [98, 82, 41, 38, 40, 31] and d9.total.sum() == 330
fig, ax = plt.subplots(figsize=(rc.W, 2.7)); y = np.arange(6)[::-1]; left = np.zeros(6)
for g, c in zip(grp, gcol):
    ax.barh(y, d9[g], left=left, color=c, height=0.64)
    for yi, l, v in zip(y, left, d9[g]):
        if v >= 6: ax.text(l + v / 2, yi, str(v), ha='center', va='center', fontsize=6.6, color='white' if c not in (rc.tint(GREEN, 0.5), SUN) else INK)
    left += d9[g].values
for yi, t in zip(y, d9.total): ax.text(t + 1.2, yi, str(t), va='center', fontsize=7.6, fontweight='bold')
ax.set_yticks(y); ax.set_yticklabels(d9.domain, fontsize=7.8); ax.set_xlim(0, 108); ax.spines['left'].set_visible(False)
ax.set_xlabel('Number of coded extracts (primary domain)', color=MUTE, fontsize=7.5)
mono_legend(fig, [sq(c) for c in gcol], grp, ncol=6)
fig.tight_layout(rect=(0, 0, 1, 0.92)); rc.save(fig, d9, 'figs/fig-extracts')
sheets['F-coded extracts'] = d9
src('Coded extracts by domain and stakeholder', 'Interview extracts by primary lock-in domain', 'count', 'Jan-Mar 2026', 'Nairobi, 23 interviews',
    'Kempers (2026), Table 5.2', THESIS)

# =====================================================================================
# 10. Barrier salience with its four components (thesis Table 5.3)
# =====================================================================================
print('fig10 salience')
B = [  # rank, barrier, domain, freq, breadth, intensity, corroboration, total
 (1, 'Charging scarcity and battery availability', 'Technological', 3, 2.5, 2.5, 2, 10),
 (2, 'Upfront cost and deposits', 'Economic', 2.43, 2.08, 2.5, 2, 9),
 (3, 'Geographic operating limits', 'Technological', 1.85, 1.67, 2, 2, 7.5),
 (4, 'Mechanic expertise concentrated in petrol', 'Epistemic', 1.53, 1.67, 2, 2, 7.2),
 (5, 'Petrol supply chains and cost structures', 'Economic', 1.4, 1.67, 2, 2, 7.1),
 (6, 'Misinformation and myths about electric', 'Epistemic', 1.15, 1.67, 2, 2, 6.8),
 (7, 'SACCO membership as gatekeeping', 'Institutional', 1.34, 1.67, 1.5, 2, 6.5),
 (8, 'Higher repair costs for electrical parts', 'Economic', 1.02, 1.25, 2, 2, 6.3),
 (9, 'Weather vulnerability', 'Technological', 0.89, 1.25, 1.5, 2, 5.6),
 (10, 'Stage networks centred on petrol', 'Social', 1.21, 1.25, 1, 2, 5.5),
 (11, 'Ubiquity benchmark of petrol stations', 'Technological', 1.02, 1.25, 1, 2, 5.3),
 (12, 'Embodied riding and fuelling routines', 'Individual', 0.96, 1.25, 1, 2, 5.2),
 (13, 'Variable SACCO quality', 'Institutional', 0.77, 1.25, 1, 2, 5),
 (14, 'Electric as "epistemically thin" technology', 'Epistemic', 0.7, 1.25, 1, 2, 5),
 (15, 'Policy gaps and neglect of the sector', 'Institutional', 0.7, 1.25, 1, 2, 5),
 (16, 'Informal fuel credit as switching cost', 'Economic', 0.51, 1.25, 1, 2, 4.8),
 (17, 'Insurance not adapted to electric', 'Institutional', 0.57, 1.25, 1, 2, 4.8),
 (18, 'Friction between rider groups', 'Social', 0.51, 0.83, 1, 1.33, 3.7),
 (19, 'Sensory attachment to petrol', 'Individual', 0.45, 0.83, 1, 1.33, 3.6),
 (20, 'Status quo bias and brand loyalty', 'Individual', 0.38, 0.83, 1, 1.33, 3.5),
 (21, 'Family occupational identity', 'Social', 0.38, 0.83, 0.5, 1.33, 3)]
d10 = pd.DataFrame(B, columns=['rank', 'barrier', 'domain', 'frequency_30', 'breadth_25', 'intensity_25', 'corroboration_20', 'total'])
d10['sum_of_components'] = d10[['frequency_30', 'breadth_25', 'intensity_25', 'corroboration_20']].sum(axis=1).round(2)
assert (abs(d10.sum_of_components - d10.total) < 0.1).all()
DOMC = {'Technological': GREEN, 'Economic': RED, 'Epistemic': BLUE, 'Institutional': SUN, 'Social': '#7FA33B', 'Individual': '#6B3F87'}
ABB = {'Technological': 'T', 'Economic': 'E', 'Epistemic': 'Ep', 'Institutional': 'In', 'Social': 'S', 'Individual': 'Ind'}
comps = [('frequency_30', 'Frequency (30%)', 1.0), ('breadth_25', 'Breadth (25%)', 0.3), ('intensity_25', 'Intensity (25%)', 0.55), ('corroboration_20', 'Corroboration (20%)', 0.78)]
fig, ax = plt.subplots(figsize=(rc.W, 5.0)); y = np.arange(21)[::-1]; left = np.zeros(21)
for c, lab, f in comps:
    colors = [DOMC[dm] if f == 1.0 else rc.tint(DOMC[dm], f) for dm in d10.domain]
    ax.barh(y, d10[c], left=left, color=colors, height=0.7, edgecolor='white', linewidth=0.5); left += d10[c].values
for yi, t in zip(y, d10.total): ax.text(t + 0.12, yi, f'{t:.1f}', va='center', fontsize=7.2, fontweight='bold')
ax.set_yticks(y); ax.set_yticklabels([f'{r.rank}. {r.barrier} ({ABB[r.domain]})' for r in d10.itertuples()], fontsize=7.0)
ax.set_xlim(0, 10.9); ax.spines['left'].set_visible(False); ax.set_xlabel('Weighted salience score (maximum 10)', color=MUTE, fontsize=7.5)
mono_legend(fig, [sq(c) for c in DOMC.values()], list(DOMC), ncol=6)
fig.tight_layout(rect=(0, 0, 1, 0.965)); rc.save(fig, d10, 'figs/fig-salience')
sheets['F-barrier salience'] = d10
src('Salience of 21 barriers', 'Weighted salience: frequency 30%, breadth 25%, intensity 25%, corroboration 20%', 'score (max 10)', 'Jan-Mar 2026', 'Nairobi',
    'Kempers (2026), Table 5.3', THESIS)
dm = d10.groupby('domain').total.mean().round(2); num(f'domain mean salience: {dm.to_dict()}')

# =====================================================================================
# 11. Cross-domain coupling strength matrix (thesis Table 5.5), heatmap
# =====================================================================================
print('fig11 coupling')
DOM = ['Technological', 'Economic', 'Social', 'Individual', 'Institutional', 'Epistemic']
M = np.array([[0, 3, 2, 2, 2, 3], [3, 0, 2, 3, 2, 2], [1, 2, 0, 3, 3, 3], [2, 2, 3, 0, 1, 2], [2, 2, 3, 2, 0, 3], [3, 2, 3, 3, 2, 0]])
d11 = pd.DataFrame(M, index=DOM, columns=DOM); d11.index.name = 'from \\ to'
fig, ax = plt.subplots(figsize=(rc.W, 3.0))
cmap = {0: '#FFFFFF', 1: rc.tint(GREEN, 0.8), 2: rc.tint(GREEN, 0.45), 3: GREEN}
for i in range(6):
    for j in range(6):
        v = M[i, j]
        ax.add_patch(plt.Rectangle((j, 5 - i), 0.94, 0.9, color=cmap[v] if i != j else '#F1EFEA', lw=0))
        ax.text(j + 0.47, 5 - i + 0.45, '–' if i == j else '●' * v, ha='center', va='center', fontsize=7.4 if i != j else 7, color='white' if v == 3 else (INK if i != j else MUTE), family='DejaVu Sans')
ax.set_xlim(-0.02, 6); ax.set_ylim(-0.05, 6)
ax.set_xticks(np.arange(6) + 0.47); ax.set_xticklabels(DOM, fontsize=7.2); ax.xaxis.tick_top()
ax.set_yticks(np.arange(6)[::-1] + 0.45); ax.set_yticklabels(DOM, fontsize=7.4)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
ax.text(-0.05, 6.55, 'FROM ↓  TO →', family=rc.MONO, fontsize=6.4, color=MUTE, ha='right', va='bottom', transform=ax.transData)
mono_legend(fig, [sq(cmap[1]), sq(cmap[2]), sq(cmap[3])], ['1 weak', '2 moderate', '3 strong (dots = strength)'], ncol=3, y=0.07, x=0.17)
fig.subplots_adjust(left=0.17, right=0.99, top=0.86, bottom=0.12); rc.save(fig, d11.reset_index(), 'figs/fig-coupling')
sheets['F-coupling matrix'] = d11.reset_index()
src('Cross-domain coupling strength', 'Interdependency strength (1 weak, 2 moderate, 3 strong)', 'ordinal', 'Jan-Mar 2026', 'Nairobi', 'Kempers (2026), Table 5.5', THESIS)
num(f'coupling: strong cells {int((M == 3).sum())}, moderate {int((M == 2).sum())}, weak {int((M == 1).sum())}; outgoing strong per domain {dict(zip(DOM, (M == 3).sum(axis=1)))}; incoming strong {dict(zip(DOM, (M == 3).sum(axis=0)))}')

# =====================================================================================
# 12. The case firm's 16 strategies: move by effectiveness rating (thesis Tables 6.2, 7.1)
# =====================================================================================
print('fig12 strategies')
S = [(1, 'Bypass', 'Partial'), (2, 'Bypass', 'Potentially strong'), (3, 'Bypass', 'Strong'), (4, 'Bypass', 'Partial'), (5, 'Bypass', 'Strong'), (6, 'Bypass', 'Strong'),
     (7, 'Repurpose', 'Partial'), (8, 'Repurpose', 'Partial'), (9, 'Repurpose', 'Strong'), (10, 'Repurpose', 'Limited'), (11, 'Repurpose', 'Partial'),
     (12, 'Weaken', 'Strong'), (13, 'Weaken', 'Strong'), (14, 'Weaken', 'Partial'), (15, 'Weaken', 'Partial'), (16, 'Weaken', 'Strong')]
ds = pd.DataFrame(S, columns=['strategy', 'move', 'rating'])
RAT = [('Strong', GREEN), ('Potentially strong', rc.tint(GREEN, 0.5)), ('Partial', SUN), ('Limited', RED)]
d12 = ds.groupby(['move', 'rating']).size().unstack(fill_value=0).reindex(['Bypass', 'Repurpose', 'Weaken'])[[r for r, _ in RAT]]
fig, ax = plt.subplots(figsize=(rc.W, 1.75)); y = np.arange(3)[::-1]; left = np.zeros(3)
for r, c in RAT:
    ax.barh(y, d12[r], left=left, color=c, height=0.62, edgecolor='white', linewidth=1.2)
    for yi, l, v in zip(y, left, d12[r]):
        if v: ax.text(l + v / 2, yi, str(v), ha='center', va='center', fontsize=7.4, color='white' if c in (GREEN, RED) else INK, fontweight='bold')
    left += d12[r].values
for yi, (mv, t) in zip(y, d12.sum(axis=1).items()):
    nums = ', '.join(str(s) for s in ds[ds.move == mv].strategy)
    ax.text(t + 0.15, yi, f'{t} strategies (nos. {nums})', va='center', fontsize=6.8, color=MUTE)
ax.set_yticks(y); ax.set_yticklabels(d12.index, fontsize=8, fontweight='bold'); ax.set_xlim(0, 10.5); ax.set_xticks([])
ax.spines['left'].set_visible(False); ax.spines['bottom'].set_visible(False)
mono_legend(fig, [sq(c) for _, c in RAT], [r for r, _ in RAT], ncol=4)
fig.tight_layout(rect=(0, 0, 1, 0.84)); rc.save(fig, d12.reset_index(), 'figs/fig-strategy-ratings')
sheets['F-strategy ratings'] = ds.merge(d12.reset_index().melt(id_vars='move', var_name='rating', value_name='count_in_move'), on=['move', 'rating'])
src('Case-firm strategies by move and effectiveness', 'Strategy classification and three-level effectiveness rating', 'count', '2026', 'case firm, Kenya', 'Kempers (2026), Tables 6.2 and 7.1', THESIS)
num(f'strategy ratings: {d12.to_dict(orient="index")}')

# =====================================================================================
# Fact strips: focus countries (WDI + OWID), latest year
# =====================================================================================
print('facts')
pop = rc.wb('SP.POP.TOTL', FOCUS, mrnev=1)
facts = pd.DataFrame({'iso3': FOCUS})
facts = facts.merge(pop[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'population', 'year': 'pop_year'}), on='iso3')
facts = facts.merge(us[['iso3', 'value', 'year']].rename(columns={'value': 'urban_share', 'year': 'urban_year'}), on='iso3')
facts = facts.merge(acc[['iso3', 'value']].rename(columns={'value': 'access_2024'}), on='iso3')
facts = facts.merge(ur[['iso3', 'value']].rename(columns={'value': 'urban_access_2024'}), on='iso3')
facts = facts.merge(d4[['iso3', 'renewables_share_elec']].rename(columns={'renewables_share_elec': 'renewable_elec_2024'}), on='iso3')
facts = facts.merge(gdp[['iso3', 'value', 'year']].rename(columns={'value': 'gdp_pc_2015usd', 'year': 'gdp_year'}), on='iso3')
sheets['Fact strips'] = facts
src('Country fact strips', 'Population (SP.POP.TOTL); urban share (SP.URB.TOTL.IN.ZS); access (EG.ELC.ACCS.ZS, EG.ELC.ACCS.UR.ZS); renewables share of electricity (OWID); GDP per capita (NY.GDP.PCAP.KD)',
    'people; %; %; %; constant 2015 US$', 'latest available (population and GDP 2025 unless stated; access 2024; renewables 2024)', 'Kenya, Uganda, Rwanda, Tanzania, Ethiopia, Nigeria', 'World Bank WDI; Our World in Data', WDI)
for r in facts.itertuples():
    num(f'FACT {r.iso3} {r.country}: pop {r.population/1e6:.1f}m ({r.pop_year}); urban {r.urban_share:.0f}% ({r.urban_year}); access {r.access_2024:.0f}%; urban access {r.urban_access_2024:.0f}%; renewables {r.renewable_elec_2024:.0f}%; GDPpc ${r.gdp_pc_2015usd:,.0f} ({r.gdp_year})')

# Thesis numbers used in tiles and boxes
for s in ['Kenya: about 2.5 million registered motorcycles; about 1.8 million riders; KES 700 billion a year, about 3.4% of GDP (KNBS 2025 via thesis s.4.1.2)',
          'Riders lose 9-12 operational hours a week waiting for batteries; KES 1,000-2,000 lost per long wait; peak waits 3-4 hours (thesis summary, s.7.1)',
          'PAYG daily payment about KES 300-500 (thesis s.6.3.2), KES 530 quoted by G.Elec; daily fuel savings KES 300-750 (thesis s.6.3.2)',
          'Tariffs: fast-charger about KES 40/kWh day, KES 25/kWh night; home e-mobility off-peak about KES 19/kWh (thesis s.6.3.1)',
          '4,934 retail fuel stations in Kenya (thesis); e-mobility electricity use 1.26 GWh FY2024 -> 5.04 GWh FY2025 (EPRA via thesis s.4.4.1)']:
    num('THESIS ' + s)
src('Stat tiles and key-number boxes (thesis figures)', 'Sector size, waiting hours, instalments, tariffs, fuel stations', 'various', '2024-2026', 'Kenya',
    'Kempers (2026), Sections 4.1.2, 4.4.1, 5.2, 6.1.3, 6.3.1, 6.3.2 and 7.1 (citing KNBS, EPRA, firm documents and interview evidence)', THESIS)

# =====================================================================================
# Data package
# =====================================================================================
readme = pd.DataFrame({'About this data package': [
    'RITA Study No. 02: Bounded leapfrogging: what it takes to electrify Africa\'s two-wheeler workhorses (Kempers & Ndubuisi, 2026).',
    'One sheet per chart (prefix F-) plus the country fact strips. Sheet Sources lists the variable, unit, years, geography, source and URL behind each.',
    'Public data: World Bank World Development Indicators (api.worldbank.org) and the Our World in Data energy dataset (github.com/owid/energy-data), accessed ' + ACCESS + '.',
    'Kenya case data: Kempers (2026), MSc thesis, Delft University of Technology, uuid:dfa4fc5c-81c4-43a2-a7a0-0c9ee494a7d1, which reports national statistics (KNBS, KRA, EPRA) and its own interview coding.',
    'Latest available year is used throughout and stated per sheet. Countries without data for the year shown are left out, never estimated.',
    'Kenya 2025 electric share: 15.3% as reported (CleanTechnica via thesis); 25,277 / 168,286 gives 15.0%; the thesis figure caption also gives 26,077 units. Both are shown.',
    'Rebuild all charts and this file with: python3 make_figs.py']})
path = f'data/{SLUG}-data.xlsx'
with pd.ExcelWriter(path, engine='openpyxl') as xw:
    readme.to_excel(xw, sheet_name='README', index=False)
    pd.DataFrame(sources).to_excel(xw, sheet_name='Sources', index=False)
    for name, df in sheets.items(): df.to_excel(xw, sheet_name=name[:31], index=False)
    for ws in xw.book.worksheets:
        for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = min(70, max(10, max(len(str(c.value or '')) for c in col) + 2))
open('figs/numbers.txt', 'w').write('\n'.join(numbers) + '\n')
print('wrote', path)
