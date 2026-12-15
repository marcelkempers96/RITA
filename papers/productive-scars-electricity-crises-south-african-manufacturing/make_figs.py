"""Charts and data package for RITA Study No. 01, Productive scars (Avenyo & Ndubuisi).

Run from the paper folder:  python3 make_figs.py
Outputs: figs/<name>.pdf|png|csv for each chart, data/productive-scars-data.xlsx (data package).
Data: World Bank WDI and Enterprise Surveys (api.worldbank.org), Our World in Data energy dataset
(raw.githubusercontent.com/owid/energy-data), and estimates reported in the RITA studies cited in the paper.
Nothing is estimated or interpolated here; countries without data are left out and counted in the notes.
"""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
import ritachart as rc
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('figs', exist_ok=True); os.makedirs('data', exist_ok=True)
FOCUS = ['ZAF', 'NGA', 'GHA', 'KEN', 'ZMB', 'ZWE']
ACCESS = time.strftime('%d %B %Y')
INK, MUTE, LINE = rc.INK, rc.MUTE, rc.LINE
SAND = '#D9A441'  # Southern Africa colour
WAVES = [(2007, 2008, ''), (2014, 2015, ''), (2018, 2022, ''), (2022, 2023, 'dark')]  # shaded load-shedding waves
SOURCES = []   # rows for the data package's Sources sheet
SHEETS = {}    # sheet name -> DataFrame


def src(fig, variable, unit, years, geography, source, url):
    SOURCES.append(dict(figure=fig, variable=variable, unit=unit, years=years, geography=geography, source=source, url=url, accessed=ACCESS))


def es(indicator):
    """World Bank Enterprise Surveys indicator (API source 13), all survey years, African countries."""
    url = f'https://api.worldbank.org/v2/country/all/indicator/{indicator}?format=json&per_page=20000&source=13'
    js = json.loads(rc._get(url, f'es13_{indicator}.json'))
    rows = [{'iso3': r['countryiso3code'], 'country': rc.SHORT.get(r['country']['value'], r['country']['value']),
             'year': int(r['date']), 'value': r['value']} for r in js[1]
            if r['value'] is not None and r['countryiso3code'] in rc.AFRICA]
    return pd.DataFrame(rows)


def wdi_panel(indicator, start=2000, end=2025):
    return rc.wb(indicator, rc.AFRICA + ['WLD'], start=start, end=end)


def latest(df):
    return df.sort_values('year').groupby('iso3').last().reset_index()


def shade_waves(ax, label=True):
    for a, b, kind in WAVES:
        ax.axvspan(a, b, color=rc.tint('#C2502A', 0.55 if kind == 'dark' else 0.82), lw=0, zorder=0)


# ======================================================================
# 1. Firms experiencing electrical outages, latest Enterprise Survey (WDI IC.ELC.OUTG.ZS)
# ======================================================================
out = wdi_panel('IC.ELC.OUTG.ZS', 2000, 2025)
o_last = latest(out)
o_last['label'] = o_last['country'] + ' (' + o_last['year'].astype(str) + ')'
rc.hbar(o_last, 'value', 'figs/fig-01-firms-outages', label='label', highlight=set(FOCUS), xmax=108, unit='%', height_per=0.112)
SHEETS['F1 firms outages'] = o_last[['iso3', 'country', 'year', 'value']]
n_af = o_last.iso3.isin(rc.AFRICA).sum()
src('Figure 1', 'Firms experiencing electrical outages (IC.ELC.OUTG.ZS)', '% of firms', f"latest survey {o_last.year.min()}-{o_last.year.max()}",
    f'{n_af} African countries plus the World Bank world aggregate', 'World Bank, World Development Indicators (Enterprise Surveys)', 'https://data.worldbank.org/indicator/IC.ELC.OUTG.ZS')
print('F1', n_af, 'African of', len(o_last), (o_last[o_last.iso3.isin(rc.AFRICA)].value > 50).sum(), o_last.year.min(), o_last.year.max(), (o_last.value > 50).sum(), o_last.sort_values('value').tail(6)[['iso3', 'year', 'value']].values.tolist())

# ======================================================================
# 1b. Map: firms experiencing electrical outages, latest survey (same data as Figure 1)
# ======================================================================
import ritamap as rm
om = o_last[o_last.iso3.isin(rc.AFRICA)][['iso3', 'country', 'year', 'value']].copy()
MAP_BINS = [0, 50, 60, 70, 80, 90, 100]
oyr = dict(zip(om.iso3, om.year))
rm.africa_map(dict(zip(om.iso3, om.value)), 'figs/fig-map-firms-outages', MAP_BINS, ['#FCE3D9', '#F9C0A8', '#F39878', '#E66A4D', '#C83A2B', '#8E1616'],
              'FIRMS WITH OUTAGES, LATEST SURVEY (% OF FIRMS)', lambda v: f'{v:.0f}%', 'NO SURVEY DATA', focus=FOCUS,
              labels={'GHA': (-12, 2), 'NGA': (2, -3, 'right'), 'KEN': (50, 3), 'ZMB': (8, -13, 'right'), 'ZWE': (8, -20, 'right'), 'ZAF': (40, -33)},
              names={'ZAF': 'South Africa'}, suffix={i: f' ({oyr[i]})' for i in FOCUS}, data=om)
SHEETS['F1b map firms outages'] = om
src('Map (Figure 1b)', 'Firms experiencing electrical outages (IC.ELC.OUTG.ZS); country polygons Natural Earth 1:50m admin-0', '% of firms',
    f"latest survey {om.year.min()}-{om.year.max()}", f'{len(om)} African countries (Somaliland drawn with Somalia; Western Sahara no data)',
    'World Bank, World Development Indicators (Enterprise Surveys); Natural Earth', 'https://data.worldbank.org/indicator/IC.ELC.OUTG.ZS')
NB = ['NAM', 'BWA', 'ZWE', 'MOZ', 'LSO', 'SWZ']; SAHEL = ['MRT', 'MLI', 'BFA', 'NER', 'TCD', 'SDN', 'SEN']
print('MAP n', len(om), 'years', om.year.value_counts().sort_index().to_dict(), 'bins', MAP_BINS, rm.bin_counts(dict(zip(om.iso3, om.value)), MAP_BINS),
      'missing', sorted(set(rc.AFRICA) - set(om.iso3)))
print('MAP neighbours', om[om.iso3.isin(NB + ['ZAF'])][['iso3', 'year', 'value']].round(1).values.tolist())
print('MAP sahel', om[om.iso3.isin(SAHEL)][['iso3', 'year', 'value']].round(1).values.tolist())
print('MAP focus', om[om.iso3.isin(FOCUS)][['iso3', 'year', 'value']].round(1).values.tolist())

# ======================================================================
# 2. First vs latest survey: change in share of firms with outages
# ======================================================================
g = out.sort_values('year').groupby('iso3')
first = g.first().reset_index()[['iso3', 'country', 'year', 'value']].rename(columns={'year': 'y0', 'value': 'first'})
last = g.last().reset_index()[['iso3', 'year', 'value']].rename(columns={'year': 'y1', 'value': 'latest'})
d2 = first.merge(last, on='iso3'); d2 = d2[(d2.y0 != d2.y1) & d2.iso3.isin(rc.AFRICA)].copy(); d2['change'] = d2['latest'] - d2['first']
d2['label'] = d2['country'] + ' (' + d2['y0'].astype(str) + '–' + (d2['y1'] % 100).astype(str).str.zfill(2) + ')'
d2 = d2.sort_values('change')


def dumbbell_change(d, out_name):
    n = len(d); fig, ax = plt.subplots(figsize=(rc.W, 6.2))
    hl = set(FOCUS)
    for i, (_, r) in enumerate(d.iterrows()):
        up = r['change'] > 0
        ax.plot([r['first'], r['latest']], [i, i], color=('#C2502A' if up else '#2F6B57') if r['iso3'] in hl else '#CFCCC5', lw=1.2, zorder=1)
    ax.scatter(d['first'], range(n), color='#8A877F', s=13, zorder=2, label='FIRST SURVEY')
    ax.scatter(d['latest'], range(n), color=['#C2502A' if c > 0 else '#2F6B57' for c in d['change']], s=15, zorder=3)
    for i, (_, r) in enumerate(d.iterrows()):
        ax.text(max(r['first'], r['latest']) + 1.5, i, f"{r['change']:+.0f} pts", va='center', fontsize=6.4,
                color=INK, fontweight='bold' if r['iso3'] in hl else 'normal')
    ax.set_yticks(range(n)); ax.set_yticklabels(d['label'], fontsize=6.6)
    for t, (_, r) in zip(ax.get_yticklabels(), d.iterrows()):
        if r['iso3'] in hl: t.set_fontweight('bold')
    ax.spines['left'].set_visible(False); ax.set_ylim(-0.7, n - 0.3); ax.set_xlim(0, 112)
    ax.set_xlabel('Firms experiencing electrical outages (% of firms)', color=MUTE, fontsize=7.5)
    h = [plt.Line2D([0], [0], marker='o', ls='', ms=4.5, color=c) for c in ['#8A877F', '#C2502A', '#2F6B57']]
    fig.legend(h, ['FIRST SURVEY', 'LATEST SURVEY, HIGHER', 'LATEST SURVEY, LOWER'], loc='upper left', bbox_to_anchor=(0, 1.0), ncol=3,
               prop={'family': rc.MONO, 'size': 6.6}, handletextpad=0.3, borderaxespad=0, columnspacing=1.4)
    fig.tight_layout(rect=(0, 0, 1, 0.975)); rc.save(fig, d, out_name)


dumbbell_change(d2, 'figs/fig-02-outages-change')
SHEETS['F2 outages change'] = d2[['iso3', 'country', 'y0', 'first', 'y1', 'latest', 'change']]
src('Figure 2', 'Firms experiencing electrical outages, first and latest survey (IC.ELC.OUTG.ZS)', '% of firms; change in percentage points',
    f'first survey {d2.y0.min()}-{d2.y0.max()}, latest {d2.y1.min()}-{d2.y1.max()}', f'{len(d2)} African countries with two or more surveys',
    'World Bank, World Development Indicators (Enterprise Surveys)', 'https://data.worldbank.org/indicator/IC.ELC.OUTG.ZS')
print('F2', len(d2), (d2.change > 0).sum(), d2.tail(4)[['iso3', 'y0', 'first', 'y1', 'latest', 'change']].round(1).values.tolist())

# ======================================================================
# 3. Outages in a typical month and 4. generator ownership (Enterprise Surveys, source 13)
# ======================================================================
for num, ind, name, unit, fmt, xmax, sheet, var in [
        (3, 'IC.FRM.INFRA.IN2', 'fig-03-outages-month', '', '{:.1f}', 36, 'F3 outages per month', 'Number of electrical outages in a typical month'),
        (4, 'IC.FRM.INFRA.IN9', 'fig-04-generators', '%', '{:.0f}', 92, 'F4 generators', 'Percent of firms owning or sharing a generator')]:
    e = latest(es(ind)); e['label'] = e['country'] + ' (' + e['year'].astype(str) + ')'
    if num == 3:  # used only in the country fact strips and text (no chart in the paper)
        SHEETS[sheet] = e[['iso3', 'country', 'year', 'value']]
        src('Country fact strips, Section 4 text', f'{var} ({ind})', 'number', f'latest survey {e.year.min()}-{e.year.max()}', f'{len(e)} African countries',
            'World Bank, Enterprise Surveys indicators (data portal, API source 13, last updated March 2022)', 'https://www.enterprisesurveys.org/en/data')
        print('IN2', len(e), e.value.median()); continue
    rc.hbar(e, 'value', f'figs/{name}', label='label', highlight=set(FOCUS), xmax=xmax, unit=unit, fmt=fmt, height_per=0.12)
    SHEETS[sheet] = e[['iso3', 'country', 'year', 'value']]
    src(f'Figure {num}', f'{var} ({ind})', 'number' if not unit else '% of firms', f'latest survey {e.year.min()}-{e.year.max()}',
        f'{len(e)} African countries', 'World Bank, Enterprise Surveys indicators (data portal, API source 13, last updated March 2022)',
        'https://www.enterprisesurveys.org/en/data')
    print(f'F{num}', len(e), e.year.min(), e.year.max(), e.value.median(), e[e.iso3.isin(FOCUS)][['iso3', 'year', 'value']].values.tolist())

# ======================================================================
# 5. South Africa's electricity generation by source, 1990-2025 (OWID)
# ======================================================================
en = rc.owid_energy()
za = en[(en.iso_code == 'ZAF') & (en.year >= 1990)].copy()
parts = [('coal_electricity', 'Coal', '#3B3A36'), ('nuclear_electricity', 'Nuclear', '#6B3F87'),
         ('oil_electricity', 'Oil and diesel', '#8A877F'), ('gas_electricity', 'Gas', '#B9B6AE'),
         ('hydro_electricity', 'Hydro', '#4A8C98'), ('wind_electricity', 'Wind', '#2F6B57'),
         ('solar_electricity', 'Solar', '#E2A93B'), ('other_renewable_electricity', 'Other renewables', '#7FA33B')]
z5 = za[['year', 'electricity_generation', 'coal_share_elec', 'per_capita_electricity'] + [p[0] for p in parts]].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(rc.W, 3.1))
shade_waves(ax)
ax.stackplot(z5['year'], *[z5[p[0]].fillna(0) for p in parts], colors=[p[2] for p in parts], lw=0, zorder=2)
ax.set_xlim(1990, 2025.4); ax.set_ylim(0, 300)
ax.set_ylabel('Electricity generation (TWh)', color=MUTE, fontsize=7.5)
ax.grid(axis='y', color=LINE, lw=0.5); ax.set_axisbelow(True)
pk = z5.loc[z5.electricity_generation.idxmax()]; lt = z5.iloc[-1]
ax.annotate(f"Peak {pk.year:.0f}: {pk.electricity_generation:.0f} TWh", (pk.year, pk.electricity_generation), xytext=(-70, 14), textcoords='offset points',
            fontsize=6.8, color=INK, arrowprops=dict(arrowstyle='-', color=MUTE, lw=0.6))
ax.annotate(f"{lt.year:.0f}: {lt.electricity_generation:.0f} TWh", (lt.year, lt.electricity_generation), xytext=(-48, 18), textcoords='offset points',
            fontsize=6.8, color=INK, arrowprops=dict(arrowstyle='-', color=MUTE, lw=0.6))
h = [Patch(color=p[2]) for p in parts] + [Patch(color=rc.tint('#C2502A', 0.82)), Patch(color=rc.tint('#C2502A', 0.55))]
fig.legend(h, [p[1].upper() for p in parts] + ['LOAD-SHEDDING WAVE', '2022–23 RECORD'], loc='upper left', bbox_to_anchor=(0, 1.0), ncol=5,
           prop={'family': rc.MONO, 'size': 6.4}, handlelength=1.0, handletextpad=0.4, borderaxespad=0, columnspacing=1.2)
fig.tight_layout(rect=(0, 0, 1, 0.9)); rc.save(fig, z5, 'figs/fig-05-sa-generation-mix')
SHEETS['F5 SA generation'] = z5
src('Figure 5', 'Electricity generation by source; coal share; generation per capita', 'TWh; %; kWh per person', '1990-2025', 'South Africa',
    'Our World in Data, energy dataset (Ember and Energy Institute Statistical Review of World Energy)', 'https://github.com/owid/energy-data')
print('F5 peak', pk.year, pk.electricity_generation, 'last', lt.year, lt.electricity_generation, (lt.electricity_generation / pk.electricity_generation - 1) * 100,
      'pc', za.set_index('year').per_capita_electricity.loc[[2007, 2025]].tolist())

# ======================================================================
# 6. Generation mix 2007 vs 2025: two donuts
# ======================================================================
groups = [('Coal', ['coal_electricity'], '#3B3A36'), ('Nuclear', ['nuclear_electricity'], '#6B3F87'),
          ('Wind and solar', ['wind_electricity', 'solar_electricity'], '#E2A93B'),
          ('Hydro and other renewables', ['hydro_electricity', 'other_renewable_electricity'], '#4A8C98'),
          ('Oil, diesel and gas', ['oil_electricity', 'gas_electricity'], '#B9B6AE')]
rows6 = []
fig, axes = plt.subplots(1, 2, figsize=(rc.W, 2.15))
for ax, yr in zip(axes, [2007, 2025]):
    r = z5[z5.year == yr].iloc[0]; tot = sum(r[c] for _, cs, _ in groups for c in cs)
    vals = [sum(r[c] for c in cs) for _, cs, _ in groups]
    for (nm, _, _), v in zip(groups, vals): rows6.append({'year': yr, 'source': nm, 'TWh': v, 'share_pct': 100 * v / tot})
    ax.pie(vals, colors=[g_[2] for g_ in groups], startangle=90, counterclock=False, wedgeprops=dict(width=0.3, linewidth=0))
    ax.text(0, 0.1, f"{100 * vals[0] / tot:.0f}%", ha='center', va='center', fontsize=15, fontweight='bold', color=INK)
    ax.text(0, -0.2, f'COAL, {yr}', ha='center', va='center', fontsize=6.4, family=rc.MONO, color=MUTE)
    ax.set_title(f'{yr}: {tot:.0f} TWh', fontsize=8, color=INK, fontweight='bold'); ax.set_aspect('equal')
d6 = pd.DataFrame(rows6)
lab = []
for nm, _, _ in groups:
    a = d6[(d6.year == 2007) & (d6.source == nm)].share_pct.iloc[0]; b = d6[(d6.year == 2025) & (d6.source == nm)].share_pct.iloc[0]
    lab.append(f'{nm}: {a:.1f}% → {b:.1f}%')
fig.legend([Patch(color=g_[2]) for g_ in groups], lab, loc='center right', bbox_to_anchor=(1.0, 0.5), prop={'size': 7.2}, handlelength=1.0)
fig.subplots_adjust(left=0.0, right=0.6, wspace=0.05, top=0.9, bottom=0.02); rc.save(fig, d6, 'figs/fig-06-sa-mix-donuts')
SHEETS['F6 SA mix 2007 2025'] = d6
src('Figure 6', 'Electricity generation by source, shares', '% of generation', '2007 and 2025', 'South Africa',
    'Our World in Data, energy dataset (Ember and Energy Institute)', 'https://github.com/owid/energy-data')
print('F6', d6.round(2).values.tolist())

# ======================================================================
# 7. Generation indexed to 2007 = 100: South Africa vs comparator economies (OWID)
# ======================================================================
PEERS = {'ZAF': 'South Africa', 'EGY': 'Egypt', 'MAR': 'Morocco', 'BRA': 'Brazil', 'MEX': 'Mexico', 'IND': 'India',
         'IDN': 'Indonesia', 'VNM': 'Vietnam', 'THA': 'Thailand', 'TUR': 'Türkiye', 'MYS': 'Malaysia', 'CHL': 'Chile'}
p7 = en[en.iso_code.isin(PEERS) & (en.year >= 2000) & (en.year <= 2024)][['iso_code', 'year', 'electricity_generation']].copy()
base = p7[p7.year == 2007].set_index('iso_code').electricity_generation
p7['index_2007'] = 100 * p7.electricity_generation / p7.iso_code.map(base)
p7['iso3'] = p7.iso_code; p7['country'] = p7.iso_code.map(PEERS)
fig, ax = plt.subplots(figsize=(rc.W, 3.3)); shade_waves(ax)
ends = []
for iso, s in p7.sort_values('year').groupby('iso3'):
    on = iso == 'ZAF'
    c = SAND if on else ('#C9C6BE' if iso not in ('EGY', 'MAR') else rc.tint('#6B3F87', 0.35))
    ax.plot(s.year, s.index_2007, color=c, lw=2.0 if on else 1.0, zorder=4 if on else 2)
    ends.append((s.index_2007.iloc[-1], PEERS[iso], c, on))
ends.sort()
ypos = []
for v, nm, c, on in ends:  # simple label de-overlap
    y = v
    if ypos and y - ypos[-1] < 17: y = ypos[-1] + 17
    ypos.append(y)
    ax.text(2024.4, y, f'{nm} {v:.0f}', fontsize=6.6, va='center', color=INK if on else MUTE, fontweight='bold' if on else 'normal')
ax.axhline(100, color=MUTE, lw=0.6, ls=(0, (3, 2)))
ax.set_xlim(2000, 2028.8); ax.set_ylim(40, max(ypos) + 8)
ax.set_ylabel('Electricity generation, 2007 = 100', color=MUTE, fontsize=7.5)
ax.grid(axis='y', color=LINE, lw=0.5); ax.set_axisbelow(True); ax.set_xticks(range(2000, 2025, 4))
fig.tight_layout(); rc.save(fig, p7[['iso3', 'country', 'year', 'electricity_generation', 'index_2007']], 'figs/fig-07-generation-index')
SHEETS['F7 generation index'] = p7[['iso3', 'country', 'year', 'electricity_generation', 'index_2007']]
src('Figure 7', 'Electricity generation, index 2007 = 100', 'index (TWh in 2007 = 100)', '2000-2024', 'South Africa and 11 comparator economies',
    'Our World in Data, energy dataset (Ember and Energy Institute)', 'https://github.com/owid/energy-data')
print('F7', sorted([(round(v, 1), n) for v, n, _, _ in ends]))

# ======================================================================
# 8. Change in electricity consumption per person, 2007-2024 (WDI EG.USE.ELEC.KH.PC)
# ======================================================================
cpc = rc.wb('EG.USE.ELEC.KH.PC', rc.AFRICA, start=1995, end=2025)
pv = cpc.pivot_table(index=['iso3', 'country'], columns='year', values='value').reset_index()
d8 = pv[['iso3', 'country', 2007, 2024]].rename(columns={2007: 'kwh_2007', 2024: 'kwh_2024'}).dropna()
d8 = d8[d8.kwh_2007 > 0].copy(); d8['change_pct'] = 100 * (d8.kwh_2024 / d8.kwh_2007 - 1)
d8 = d8.sort_values('change_pct')
fig, ax = plt.subplots(figsize=(rc.W, 0.6 + len(d8) * 0.13)); hl = set(FOCUS)
cols = [(rc.REGION_COLOURS[rc.region(i)] if i in hl else rc.tint(rc.REGION_COLOURS[rc.region(i)])) for i in d8.iso3]
y = np.arange(len(d8)); ax.barh(y, d8.change_pct, color=cols, height=0.72)
for yi, (_, r) in zip(y, d8.iterrows()):
    v = r.change_pct
    ax.text(v + (6 if v >= 0 else -6), yi, f'{v:+.0f}%', va='center', ha='left' if v >= 0 else 'right', fontsize=6.6,
            color=INK, fontweight='bold' if r.iso3 in hl else 'normal')
ax.set_yticks(y); ax.set_yticklabels(d8.country, fontsize=7.0)
for t, i in zip(ax.get_yticklabels(), d8.iso3):
    if i in hl: t.set_fontweight('bold')
ax.axvline(0, color=INK, lw=0.6); ax.spines['left'].set_visible(False); ax.set_ylim(-0.6, len(d8) - 0.4)
ax.set_xlim(-75, d8.change_pct.max() * 1.12)
ax.set_xlabel('Change in electric power consumption per person, 2007 to 2024 (%)', color=MUTE, fontsize=7.5)
rc._legend(fig, [r for r in rc.REGION_COLOURS if r in set(d8.iso3.map(rc.region))])
fig.tight_layout(rect=(0, 0, 1, 1 - 0.32 / (0.6 + len(d8) * 0.13))); rc.save(fig, d8, 'figs/fig-08-consumption-change')
SHEETS['F8 consumption change'] = d8
src('Figure 8', 'Electric power consumption per capita (EG.USE.ELEC.KH.PC)', 'kWh per person; % change', '2007 and 2024',
    f'{len(d8)} African countries with data for both years', 'World Bank, World Development Indicators (IEA-based)', 'https://data.worldbank.org/indicator/EG.USE.ELEC.KH.PC')
print('F8', len(d8), d8.head(6)[['iso3', 'kwh_2007', 'kwh_2024', 'change_pct']].round(1).values.tolist(), (d8.change_pct < 0).sum())

# ======================================================================
# 9. Transmission and distribution losses (WDI EG.ELC.LOSS.ZS), latest year
# ======================================================================
loss = rc.wb('EG.ELC.LOSS.ZS', rc.AFRICA, mrnev=1)
rc.hbar(loss, 'value', 'figs/fig-09-td-losses', highlight=set(FOCUS), height_per=0.13, xmax=max(loss.value) * 1.12, unit='%', ref=(loss.value.median(), f'MEDIAN {loss.value.median():.0f}%'))
SHEETS['F9 T&D losses'] = loss[['iso3', 'country', 'year', 'value']]
src('Figure 9', 'Electric power transmission and distribution losses (EG.ELC.LOSS.ZS)', '% of output', f'latest year {loss.year.min()}-{loss.year.max()}',
    f'{len(loss)} African countries', 'World Bank, World Development Indicators (IEA-based)', 'https://data.worldbank.org/indicator/EG.ELC.LOSS.ZS')
print('F9', len(loss), loss.year.unique(), loss.value.median(), loss.sort_values('value')[['iso3', 'value']].round(1).values.tolist()[:8])

# ======================================================================
# 10. South Africa: manufacturing value added and industrial employment over time (WDI)
# ======================================================================
mva = rc.wb('NV.IND.MANF.ZS', ['ZAF'], start=1995, end=2025)[['year', 'value']].sort_values('year')
emp = rc.wb('SL.IND.EMPL.ZS', ['ZAF'], start=1991, end=2025)[['year', 'value']].sort_values('year')
fig, axes = plt.subplots(1, 2, figsize=(rc.W, 2.7))
for ax, s, ttl, c in [(axes[0], mva, 'MANUFACTURING VALUE ADDED, % OF GDP', '#C2502A'), (axes[1], emp, 'EMPLOYMENT IN INDUSTRY, % OF TOTAL', '#4A6C8C')]:
    shade_waves(ax); ax.plot(s.year, s.value, color=c, lw=1.8, zorder=3)
    for yr in [s.year.min(), 2007, s.year.max()]:
        v = s[s.year == yr].value.iloc[0]; ax.scatter([yr], [v], color=c, s=14, zorder=4)
        ax.annotate(f'{v:.1f}', (yr, v), xytext=(0, 6), textcoords='offset points', ha='center', fontsize=6.8, color=INK, fontweight='bold')
    ax.set_title(ttl, fontsize=6.6, family=rc.MONO, color=MUTE, loc='left')
    ax.set_ylim(0, max(s.value) * 1.2); ax.grid(axis='y', color=LINE, lw=0.5); ax.set_axisbelow(True)
    ax.set_xlim(s.year.min() - 1, 2026)
fig.tight_layout(w_pad=2.0)
d10 = mva.rename(columns={'value': 'mva_pct_gdp'}).merge(emp.rename(columns={'value': 'industry_emp_pct'}), on='year', how='outer').sort_values('year')
rc.save(fig, d10, 'figs/fig-10-sa-manufacturing')
SHEETS['F10 SA manufacturing'] = d10
src('Figure 10', 'Manufacturing, value added (NV.IND.MANF.ZS); employment in industry (SL.IND.EMPL.ZS, modelled ILO estimate)',
    '% of GDP; % of total employment', f'{mva.year.min()}-{mva.year.max()}; {emp.year.min()}-{emp.year.max()}', 'South Africa',
    'World Bank, World Development Indicators', 'https://data.worldbank.org/indicator/NV.IND.MANF.ZS')
print('F10', mva.set_index('year').value.loc[[1995, 2007, mva.year.max()]].round(1).to_dict(), emp.set_index('year').value.loc[[emp.year.min(), 2007, emp.year.max()]].round(1).to_dict())

# ======================================================================
# 11. Wind and solar share of electricity, 2015 vs 2024: African producers >= 3 TWh and comparators (OWID)
# ======================================================================
ws = en[en.year.isin([2015, 2024])].copy()
ws['ws'] = ws.wind_share_elec + ws.solar_share_elec
ws.loc[ws.country == 'World', 'iso_code'] = 'WLD'; ws.loc[ws.country == 'European Union (27)', 'iso_code'] = 'EUU'
big = set(ws[(ws.year == 2024) & ws.iso_code.isin(rc.AFRICA) & (ws.electricity_generation >= 3)].iso_code)
keep = big | {'CHN', 'IND', 'VNM', 'BRA', 'MEX', 'CHL', 'WLD', 'EUU'}
p11 = ws[ws.iso_code.isin(keep)].pivot_table(index=['iso_code'], columns='year', values='ws').dropna().reset_index()
p11.columns = ['iso3', 's2015', 's2024']
names = en.drop_duplicates('iso_code').set_index('iso_code').country.to_dict(); names.update({'WLD': 'World', 'EUU': 'European Union'})
p11['country'] = p11.iso3.map(lambda i: rc.SHORT.get(names.get(i, i), names.get(i, i)))
p11['country'] = p11.country.replace({'Democratic Republic of Congo': 'DR Congo', 'Cote d\'Ivoire': "Côte d'Ivoire", 'Congo': 'Congo'})
p11['country'] = [f'{c} *' if i not in rc.AFRICA else c for c, i in zip(p11.country, p11.iso3)]
rc.dumbbell(p11, 's2015', 's2024', 'figs/fig-11-wind-solar', a_name='2015', b_name='2024', unit='%', fmt='{:.1f}',
            highlight=set(FOCUS) | {'WLD'}, xlabel='Wind and solar, % of electricity generation', a_col='#B9B6AE', b_col='#2F6B57')
SHEETS['F11 wind solar share'] = p11
src('Figure 11', 'Wind and solar share of electricity generation (wind_share_elec + solar_share_elec)', '% of generation', '2015 and 2024',
    f'{len(p11)} economies: {len(big)} African countries generating at least 3 TWh in 2024, plus comparators', 'Our World in Data, energy dataset (Ember and Energy Institute)',
    'https://github.com/owid/energy-data')
print('F11', len(p11), p11.sort_values('s2024')[['iso3', 's2015', 's2024']].round(1).values.tolist())

# ======================================================================
# Restyled charts from the RITA studies (numbers as published)
# ======================================================================
EV = [('Household appliances', 0.017), ('Other electrical equipment', 0.018), ('Motor vehicles', 0.018), ('Beverages', 0.023),
      ('Parts and accessories', 0.033), ('Radio, TV and communication apparatus', 0.047), ('Professional equipment', 0.052),
      ('Electric motors and distribution apparatus', 0.060), ('Wearing apparel', 0.062), ('Tobacco', 0.067), ('Textiles', 0.082),
      ('Insulated wire and cables', 0.092), ('Footwear', 0.096), ('Paper and paper products', 0.097), ('Office and computing machinery', 0.101),
      ('Non-metallic mineral products', 0.104), ('General purpose machinery', 0.110), ('Other chemical products', 0.112),
      ('Meat, fish, fruit etc.', 0.114), ('Grain mill products', 0.123), ('Sawmilling and planing of wood', 0.131),
      ('Special purpose machinery', 0.132), ('Dairy products', 0.137), ('Other food products', 0.143), ('Furniture', 0.154),
      ('Leather and fur products', 0.167), ('Other textile products', 0.183), ('Rubber products', 0.208), ('Other manufacturing', 0.264),
      ('Structural metal products', 0.264), ('Plastic products', 0.279), ('Other transport equipment', 0.288), ('Products of wood', 0.310),
      ('Basic chemicals', 0.316), ('Other fabricated metal products', 0.349), ('Printing and recorded media', 0.410),
      ('Glass and glass products', 0.449), ('Basic iron and steel', 0.467), ('Non-ferrous metal products', 0.514),
      ('Knitted and crocheted articles', 0.601), ('Coke, petroleum and nuclear fuel', 0.606)]
ev = pd.DataFrame(EV, columns=['country', 'ev']); ev['iso3'] = ev.country
rc.hbar(ev, 'ev', 'figs/fig-12-vulnerability', highlight=set(ev[ev.ev > 0.19].country), xmax=0.7, fmt='{:.3f}', single='#4A6C8C',
        ref=(0.19, 'MEAN 0.19'), height_per=0.13)
SHEETS['F12 vulnerability'] = ev[['country', 'ev']].rename(columns={'country': 'sub_sector', 'ev': 'energy_vulnerability_median_2008_2021'})
src('Figure 12', 'Energy vulnerability index, sector medians 2008-2021', 'index 0-1', '2008-2021', '41 South African manufacturing sub-sectors',
    'Ndubuisi and Avenyo (2026a), Table 1, based on the index of Ndubuisi et al. (2025) and Quantec input-output data', 'https://doi.org/10.1016/j.eneco.2026.109234')
print('F12 above mean', (ev.ev > 0.19).sum(), ev.ev.max() / ev.ev.min())

mag = pd.DataFrame({'sector': ['Household appliances\n(EV 0.017)', 'Average sector\n(EV 0.19)', 'Coke and petroleum\n(EV 0.606)'],
                    'employment': [0.08, 1.0, 3.2], 'investment': [0.02, 0.23, 0.8]})
rc.columns(mag, 'sector', ['employment', 'investment'], 'figs/fig-13-magnitudes', names=['Employment', 'Capital investment'],
           colours=['#4A6C8C', '#B9B6AE'], unit='%', fmt='{:g}', ylabel='Reduction (per cent)')
SHEETS['F13 magnitudes'] = mag.assign(sector=mag.sector.str.replace('\n', ' '))
src('Figure 13', 'Effect of a one standard deviation increase in crisis intensity on employment and investment', 'per cent reduction',
    '2008-2021 panel', 'South African manufacturing firms', 'Ndubuisi and Avenyo (2026a), Section 4.1', 'https://doi.org/10.1016/j.eneco.2026.109234')

coef = pd.DataFrame({'group': ['All firms', 'Domestic', 'Foreign-owned', 'Constrained', 'Unconstrained', 'Younger', 'Older'],
                     'jobs': [-1.700, -2.040, -3.333, -1.985, -0.771, -1.497, -2.286], 'jobs_ci': [1.201, 1.186, 5.878, 1.258, 2.807, 2.115, 1.580],
                     'inv': [-0.402, -0.432, 0.586, -0.432, -0.331, -0.428, -0.517], 'inv_ci': [0.333, 0.349, 1.245, 0.404, 0.523, 0.561, 0.443]})
sig_j = {'All firms', 'Domestic', 'Constrained', 'Older'}; sig_i = {'All firms', 'Domestic', 'Constrained', 'Older'}
fig, axes = plt.subplots(1, 2, figsize=(rc.W, 2.9), sharey=True)
yy = np.arange(len(coef))[::-1]
for ax, col, ci, ttl, sig, xl in [(axes[0], 'jobs', 'jobs_ci', 'JOBS (LOG EMPLOYMENT)', sig_j, (-10, 4.5)), (axes[1], 'inv', 'inv_ci', 'INVESTMENT (CAPEX / ASSETS)', sig_i, (-1.2, 2.0))]:
    ax.axvline(0, color=MUTE, lw=0.7, ls=(0, (3, 2)))
    for yv, (_, r) in zip(yy, coef.iterrows()):
        c = '#4A6C8C' if r.group in sig else '#B9B6AE'
        ax.plot([r[col] - r[ci], r[col] + r[ci]], [yv, yv], color=c, lw=1.6, solid_capstyle='butt')
        ax.scatter([r[col]], [yv], color=c, s=22, zorder=3)
        ax.text(r[col], yv + 0.22, f'{r[col]:.2f}', ha='center', va='bottom', fontsize=6.4, color=INK)
    ax.set_xlim(*xl); ax.set_title(ttl, fontsize=6.6, family=rc.MONO, color=MUTE, loc='left')
    ax.grid(axis='x', color=LINE, lw=0.5); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
axes[0].set_yticks(yy); axes[0].set_yticklabels(coef.group, fontsize=7.4)
fig.legend([plt.Line2D([0], [0], color='#4A6C8C', lw=2), plt.Line2D([0], [0], color='#B9B6AE', lw=2)],
           ['SIGNIFICANT AT 5% OR BETTER', 'NOT SIGNIFICANT'], loc='upper left', bbox_to_anchor=(0, 1.0), ncol=2,
           prop={'family': rc.MONO, 'size': 6.6}, borderaxespad=0)
fig.tight_layout(rect=(0, 0, 1, 0.93)); rc.save(fig, coef, 'figs/fig-14-coefficients')
SHEETS['F14 coefficients'] = coef.rename(columns={'jobs_ci': 'jobs_1.96se', 'inv_ci': 'inv_1.96se'})
src('Figure 14', 'Crisis x vulnerability interaction coefficients and 95% confidence half-widths by firm type', 'coefficient', '2008-2021 panel',
    'South African manufacturing firms', 'Ndubuisi and Avenyo (2026a), Tables 4, 5, 7-9', 'https://doi.org/10.1016/j.eneco.2026.109234')

# ======================================================================
# Facts for the focus-country strips and stat tiles (printed, saved to the package)
# ======================================================================
acc = rc.wb('EG.ELC.ACCS.ZS', rc.AFRICA, mrnev=1)
facts = pd.DataFrame({'iso3': FOCUS})
for nm, df_ in [('firms_outages', o_last), ('outages_month', latest(es('IC.FRM.INFRA.IN2'))), ('generator', latest(es('IC.FRM.INFRA.IN9'))),
                ('access', acc), ('loss', loss)]:
    facts = facts.merge(df_[['iso3', 'year', 'value']].rename(columns={'year': nm + '_year', 'value': nm}), on='iso3', how='left')
facts = facts.merge(d8[['iso3', 'kwh_2024', 'change_pct']], on='iso3', how='left')
SHEETS['Country facts'] = facts
src('Country fact strips', 'Firms with outages; outages per month; generator ownership; access to electricity; T&D losses; consumption per person',
    'various', 'latest available year per indicator (shown)', 'South Africa, Nigeria, Ghana, Kenya, Zambia, Zimbabwe',
    'World Bank WDI and Enterprise Surveys', 'https://data.worldbank.org')
src('Figure 10 (employment)', 'Employment in industry (SL.IND.EMPL.ZS)', '% of total employment', f'{emp.year.min()}-{emp.year.max()}', 'South Africa',
    'World Bank, World Development Indicators (ILO modelled estimates)', 'https://data.worldbank.org/indicator/SL.IND.EMPL.ZS')
pd.set_option('display.width', 250); print(facts.round(1).to_string())

# ======================================================================
# Data package
# ======================================================================
readme = pd.DataFrame({'Productive scars: data package': [
    'RITA Study No. 01, Productive scars: What South Africa\'s electricity crises did to manufacturing, and what a green transition must repair (Avenyo and Ndubuisi, 2026).',
    'This workbook holds the data behind every chart, stat tile, country fact strip and key-numbers box in the study.',
    'Sheets F1-F14 follow the chart file numbers in figs/ (fig-01 ... fig-14); the Sources sheet maps each to its figure number in the PDF and on the website. Sheet Sources lists, for each figure, the variable, unit, years, geography, source, URL and access date.',
    'Figures 1-11 use public data: World Bank World Development Indicators and Enterprise Surveys (api.worldbank.org) and the Our World in Data energy dataset (Ember, Energy Institute).',
    'Figures 12-14 restyle estimates published in the RITA studies cited in the paper (Ndubuisi and Avenyo, 2026a; Ndubuisi et al., 2025).',
    'Enterprise Survey values are from each country\'s latest survey; survey years differ across countries and are given in each sheet.',
    'No values are estimated, interpolated or imputed. Countries without data are left out of the charts.',
    'Charts are rebuilt with make_figs.py in the paper folder. Accessed ' + ACCESS + '.']})
# chart file / sheet number (F#) -> figure number in the PDF (main.tex) and on the website (web.md)
PAPER_FIG = {'Figure 1': 7, 'Figure 2': 8, 'Figure 4': 15, 'Figure 5': 3, 'Figure 6': 4, 'Figure 7': 5, 'Figure 8': 6, 'Figure 9': 9,
             'Figure 10': 1, 'Figure 10 (employment)': 1, 'Figure 11': 10, 'Figure 12': 12, 'Figure 13': 13, 'Figure 14': 14}
WEB_FIG = {'Figure 1': 6, 'Figure 2': 7, 'Figure 4': 13, 'Figure 5': 2, 'Figure 6': 3, 'Figure 7': 4, 'Figure 8': 5, 'Figure 9': 8,
           'Figure 10': 1, 'Figure 10 (employment)': 1, 'Figure 11': 9, 'Figure 12': 10, 'Figure 13': 11, 'Figure 14': 12}
srcdf = pd.DataFrame(SOURCES).rename(columns={'figure': 'sheet_and_chart_file'})
srcdf.insert(1, 'figure_in_pdf', srcdf.sheet_and_chart_file.map(PAPER_FIG))
srcdf.insert(2, 'figure_on_website', srcdf.sheet_and_chart_file.map(WEB_FIG))
with pd.ExcelWriter('data/productive-scars-data.xlsx', engine='openpyxl') as xw:
    readme.to_excel(xw, sheet_name='README', index=False)
    srcdf.to_excel(xw, sheet_name='Sources', index=False)
    for k, v in SHEETS.items(): v.to_excel(xw, sheet_name=k[:31], index=False)
print('package written', len(SHEETS), 'sheets')
