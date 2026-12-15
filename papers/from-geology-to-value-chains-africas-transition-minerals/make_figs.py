"""Data charts for RITA White Paper No. 02, From geology to value chains (Ndubuisi & Avenyo).

Rebuild all charts and the data package with:  python3 make_figs.py
Outputs: figs/<name>.pdf|png|csv, data/{SLUG}-data.xlsx, figs/numbers.json (numbers quoted in the text).
All data come from the World Bank World Development Indicators (api.worldbank.org) or from sources cited in the paper.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import ritachart as rc
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

SLUG = 'from-geology-to-value-chains-africas-transition-minerals'
ACCESS = time.strftime('%d %B %Y')
FOCUS = {'COD', 'ZMB', 'ZAF', 'ZWE', 'MAR', 'GIN'}
COMP = ['CHL', 'AUS', 'IDN', 'PER', 'WLD']
# comparators outside the shared kit's list (runtime only; the shared kit is not edited)
rc.COMPARATORS.update({'AUS': 'Oceania', 'PER': 'Latin America'})
rc.REGION_COLOURS['Oceania'] = '#8A877F'
NAMES = {'WLD': 'World', 'IDN': 'Indonesia', 'CHL': 'Chile', 'AUS': 'Australia', 'PER': 'Peru'}
os.makedirs('figs', exist_ok=True); os.makedirs('data', exist_ok=True)
SHEETS, SOURCES, NUM = {}, [], {}

def wdi_url(ind): return f'https://data.worldbank.org/indicator/{ind}'

def src(fig, var, unit, years, geo, ind=None, source=None, url=None):
    SOURCES.append({'Figure': fig, 'Variable': var, 'Unit': unit, 'Year(s)': years, 'Geography': geo,
                    'Source': source or f'World Bank, World Development Indicators ({ind})',
                    'URL': url or wdi_url(ind), 'Accessed': ACCESS})

def latest(ind, countries, since=2015):
    d = rc.wb(ind, countries, start=1995, end=2025)
    if d.empty: return d
    d = d[d.year >= since].sort_values('year').groupby('iso3').tail(1).copy()
    d['country'] = [NAMES.get(i, c) for i, c in zip(d.iso3, d.country)]
    return d

def series(ind, countries, start=1995, end=2025):
    d = rc.wb(ind, countries, start=start, end=end)
    d['country'] = [NAMES.get(i, c) for i, c in zip(d.iso3, d.country)]
    return d

def yearmarks(d, ref):
    return {r.iso3: f'({r.year})' for r in d.itertuples() if r.year < ref}

def keep(name, df, cols=None):
    SHEETS[name] = (df[cols] if cols else df).copy()

# ======================================================================
# Fig A: ores and metals share of merchandise exports, ranked (latest year)
# ======================================================================
ores = latest('TX.VAL.MMTL.ZS.UN', rc.AFRICA + COMP)
af = ores[ores.iso3.isin(rc.AFRICA)]
NUM['ores_n'] = len(af); NUM['ores_years'] = (int(af.year.min()), int(af.year.max()))
NUM['ores_over25'] = int((af.value > 25).sum()); NUM['ores_over50'] = int((af.value > 50).sum())
NUM['ores_over25_list'] = af[af.value > 25].sort_values('value', ascending=False)[['country', 'value', 'year']].values.tolist()
NUM['ores_world'] = round(float(ores[ores.iso3 == 'WLD'].value.iloc[0]), 1)
rc.hbar(ores, 'value', 'figs/fig-ores-share', highlight=FOCUS | set(COMP), xmax=100, unit='%',
        note_marks=yearmarks(ores, 2023))
keep('A ores share', ores, ['iso3', 'country', 'year', 'value'])
src('Ores and metals share (ranked)', 'Ores and metals exports', '% of merchandise exports',
    f'latest available, {af.year.min()}-{af.year.max()}', f'{len(af)} African countries + Chile, Australia, Indonesia, Peru, World', 'TX.VAL.MMTL.ZS.UN')

# ======================================================================
# Fig B: dumbbell 2000 vs latest, countries where ores/metals >= 10% in either year
# ======================================================================
o_all = series('TX.VAL.MMTL.ZS.UN', rc.AFRICA)
o00 = o_all[o_all.year == 2000][['iso3', 'value']].rename(columns={'value': 'v2000'})
db = af[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'latest'}).merge(o00, on='iso3')
db = db[(db.latest >= 10) | (db.v2000 >= 10)].copy()
db['change'] = db.latest - db.v2000
db['country'] = [f'{c} ({y})' if y < 2023 else c for c, y in zip(db.country, db.year)]
NUM['db_n'] = len(db); NUM['db_up'] = int((db.change > 0).sum())
NUM['db'] = db.set_index('iso3')[['v2000', 'latest', 'year']].round(1).to_dict('index')
rc.dumbbell(db, 'v2000', 'latest', 'figs/fig-ores-change', a_name='2000', b_name='Latest year', a_col='#B9B6AE', b_col='#C2502A',
            unit='%', highlight=FOCUS, xlabel='Ores and metals, % of merchandise exports')
keep('B ores 2000 vs latest', db, ['iso3', 'country', 'v2000', 'latest', 'year', 'change'])
src('Ores and metals share, 2000 vs latest', 'Ores and metals exports', '% of merchandise exports', '2000 and latest available',
    f'{len(db)} African countries with a share of 10% or more in either year and data for 2000', 'TX.VAL.MMTL.ZS.UN')

# ======================================================================
# Fig C: mineral rents % GDP, 2021, Africa top 25 + comparators
# ======================================================================
rents = series('NY.GDP.MINR.RT.ZS', rc.AFRICA + COMP)
rents = rents[rents.year == 2021].copy()
ra = rents[rents.iso3.isin(rc.AFRICA)].sort_values('value', ascending=False)
NUM['rents_n'] = len(ra)
top = ra.head(25)
NUM['rents_rest_max'] = round(float(ra.iloc[25:].value.max()), 1)
rshow = pd.concat([top, rents[rents.iso3.isin(COMP)]])
NUM['rents'] = rents.set_index('iso3').value.round(1).to_dict()
rc.hbar(rshow, 'value', 'figs/fig-mineral-rents', highlight=FOCUS | set(COMP), unit='%', fmt='{:.1f}', xmax=33)
keep('C mineral rents 2021', rents, ['iso3', 'country', 'year', 'value'])
src('Mineral rents', 'Mineral rents', '% of GDP', '2021', f'{len(ra)} African countries (top 25 shown) + comparators', 'NY.GDP.MINR.RT.ZS')

# ======================================================================
# Fig D: scatter ores/metals share vs manufactures share (same latest year)
# ======================================================================
man = series('TX.VAL.MANF.ZS.UN', rc.AFRICA + ['IDN', 'CHL', 'AUS', 'PER'])
oo = series('TX.VAL.MMTL.ZS.UN', rc.AFRICA + ['IDN', 'CHL', 'AUS', 'PER'])
both = oo[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'ores'}).merge(
    man[['iso3', 'year', 'value']].rename(columns={'value': 'manuf'}), on=['iso3', 'year'])
both = both[both.year >= 2015].sort_values('year').groupby('iso3').tail(1)
sc = both[both.ores >= 5].copy()   # mineral exporters only
NUM['sc_n'] = int(sc.iso3.isin(rc.AFRICA).sum())
NUM['sc'] = sc.set_index('iso3')[['ores', 'manuf', 'year']].round(1).to_dict('index')
NUM['sc_ores_gt_manuf'] = int((sc.iso3.isin(rc.AFRICA) & (sc.ores > sc.manuf)).sum())

def scatter_custom(d, out):
    d = d.copy(); d['region'] = d.iso3.map(rc.region)
    fig, ax = plt.subplots(figsize=(rc.W, 3.9))
    for reg, s in d.groupby('region'):
        hl = s.iso3.isin(FOCUS | {'IDN', 'CHL', 'AUS', 'PER'})
        ax.scatter(s.ores[~hl], s.manuf[~hl], s=22, color=rc.tint(rc.REGION_COLOURS[reg], 0.45), lw=0)
        ax.scatter(s.ores[hl], s.manuf[hl], s=34, color=rc.REGION_COLOURS[reg], lw=0, label=reg.upper())
    ax.plot([0, 100], [0, 100], color=rc.MUTE, lw=0.6, ls=(0, (3, 2)))
    ax.text(88, 82, 'equal shares', fontsize=6.6, color=rc.MUTE, family=rc.MONO, rotation=0, ha='right')
    off = {'COD': (5, -2), 'ZMB': (-6, 5), 'ZAF': (4, 3), 'ZWE': (5, -7), 'MAR': (4, -2), 'GIN': (-5, 2), 'IDN': (4, 2),
           'CHL': (4, -8), 'AUS': (4, 4), 'PER': (4, 3), 'BWA': (5, -2), 'CAF': (5, -2), 'MDG': (4, 2), 'NAM': (4, 2)}
    for r in d.itertuples():
        if r.iso3 in off:
            bold = r.iso3 in FOCUS | {'IDN', 'CHL', 'AUS', 'PER'}
            lab = r.country + (f' ({r.year})' if r.year < 2023 else '')
            dx, dy = off.get(r.iso3, (4, 2))
            ax.annotate(lab, (r.ores, r.manuf), xytext=(dx, dy), textcoords='offset points', fontsize=6.8,
                        fontweight='bold' if bold else 'normal', color=rc.INK, ha='right' if dx < 0 else 'left')
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.set_xlabel('Ores and metals, % of merchandise exports', color=rc.MUTE, fontsize=7.5)
    ax.set_ylabel('Manufactures, % of merchandise exports', color=rc.MUTE, fontsize=7.5)
    ax.grid(color=rc.LINE, lw=0.4); ax.set_axisbelow(True)
    h, l = ax.get_legend_handles_labels(); seen = {}
    for hh, ll in zip(h, l): seen.setdefault(ll, hh)
    order = [r.upper() for r in rc.REGION_COLOURS if r.upper() in seen]
    fig.legend([seen[o] for o in order], order, loc='upper left', bbox_to_anchor=(0, 1.0), ncol=6,
               prop={'family': rc.MONO, 'size': 6.6}, handletextpad=0.3, columnspacing=1.2, borderaxespad=0)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); rc.save(fig, d, out)
scatter_custom(sc, 'figs/fig-ores-vs-manufactures')
keep('D ores vs manufactures', sc, ['iso3', 'country', 'year', 'ores', 'manuf'])
src('Ores vs manufactures', 'Ores and metals exports; manufactures exports', '% of merchandise exports',
    'latest year with both, 2015-2025', f'{NUM["sc_n"]} African countries with ores and metals at 5% or more + Indonesia, Chile, Australia, Peru',
    'TX.VAL.MMTL.ZS.UN; TX.VAL.MANF.ZS.UN', url=wdi_url('TX.VAL.MANF.ZS.UN'))

# ======================================================================
# Fig E: electric power consumption per capita (latest)
# ======================================================================
el = latest('EG.USE.ELEC.KH.PC', rc.AFRICA + ['IDN', 'CHL', 'AUS', 'WLD'], since=2020)
ea = el[el.iso3.isin(rc.AFRICA)]
NUM['el_n'] = len(ea); NUM['el_years'] = (int(ea.year.min()), int(ea.year.max()))
NUM['el'] = el.set_index('iso3').value.round(0).to_dict()
NUM['el_under1000'] = int((ea.value < 1000).sum()); NUM['el_under500'] = int((ea.value < 500).sum())
NUM['el_median'] = round(float(ea.value.median()), 0)
rc.hbar(el, 'value', 'figs/fig-power-use', highlight=FOCUS | {'IDN', 'CHL', 'AUS', 'WLD'}, fmt='{:,.0f}', xmax=11500,
        ref=(float(el[el.iso3 == 'WLD'].value.iloc[0]), 'world average'))
keep('E power use', el, ['iso3', 'country', 'year', 'value'])
src('Electric power consumption', 'Electric power consumption', 'kWh per capita', f'{ea.year.min()}-{ea.year.max()}',
    f'{len(ea)} African countries with data + Indonesia, Chile, Australia, World', 'EG.USE.ELEC.KH.PC')

# ======================================================================
# Fig F: power use per capita over time, Indonesia vs DRC, Zambia, Zimbabwe, Morocco
# ======================================================================
pt = series('EG.USE.ELEC.KH.PC', ['IDN', 'COD', 'ZMB', 'ZWE', 'MAR'], 2000, 2025)
pt = pt[pt.year <= 2024]
p = pt.pivot(index='year', columns='iso3', values='value')
NUM['pt'] = {c: {'2000': round(float(p.loc[2000, c])), '2024': round(float(p.loc[2024, c]))} for c in p.columns}
NUM['idn_ratio'] = round(float(p.loc[2024, 'IDN'] / p.loc[2000, 'IDN']), 1)
NUM['cod_ratio'] = round(float(p.loc[2024, 'COD'] / p.loc[2000, 'COD']), 1)
LC = {'Indonesia': '#3E5BA9', 'DR Congo': '#7FA33B', 'Zambia': '#D9A441', 'Zimbabwe': '#A87C2E', 'Morocco': '#6B3F87', 'Chile': '#4A8C98'}

def lines_custom(d, y, out, ylabel, fmt='{:,.0f}', unit='', ylim=None, annotate=(), height=3.0, nudge=None, ax=None, fig=None, title=None):
    own = ax is None
    if own: fig, ax = plt.subplots(figsize=(rc.W, height))
    nudge = nudge or {}
    for g, s in d.dropna(subset=[y]).sort_values('year').groupby('country'):
        c = LC.get(g, rc.INK)
        ax.plot(s.year, s[y], color=c, lw=1.6)
        ax.text(s.year.iloc[-1] + 0.5, s[y].iloc[-1] + nudge.get(g, 0), f'{g} {fmt.format(s[y].iloc[-1])}{unit}',
                fontsize=6.8, va='center', color=c, fontweight='bold')
    if ylim: ax.set_ylim(*ylim)
    ax.set_xlim(d.year.min() - 0.5, d.year.max() + 0.5)
    ax.grid(axis='y', color=rc.LINE, lw=0.5); ax.set_axisbelow(True)
    ax.set_ylabel(ylabel, color=rc.MUTE, fontsize=7.2)
    for xv, text in annotate:
        ax.axvline(xv, color=rc.MUTE, lw=0.6, ls=(0, (3, 2)))
        ax.text(xv + 0.3, ax.get_ylim()[1], text, fontsize=6.4, color=rc.MUTE, va='top', family=rc.MONO)
    if title: ax.set_title(title.upper(), fontsize=6.8, family=rc.MONO, color='#45433F', loc='left')
    ax.tick_params(labelsize=7)
    if own:
        fig.tight_layout(rect=(0, 0, 0.86, 1)); rc.save(fig, d, out)

lines_custom(pt, 'value', 'figs/fig-power-indonesia', 'kWh per person per year', ylim=(0, 1800),
             annotate=[(2014, 'IDN ore\nexport ban'), (2020, 'IDN nickel\nore ban')], height=2.7,
             nudge={'Zambia': -40, 'Zimbabwe': 40})
keep('F power over time', pt, ['iso3', 'country', 'year', 'value'])
src('Power use over time', 'Electric power consumption', 'kWh per capita', '2000-2024', 'Indonesia, DRC, Zambia, Zimbabwe, Morocco', 'EG.USE.ELEC.KH.PC')

# ======================================================================
# Fig G: Indonesia vs DRC and Zambia, export composition over time (two panels)
# ======================================================================
tr = []
for ind, lab in [('TX.VAL.MMTL.ZS.UN', 'ores'), ('TX.VAL.MANF.ZS.UN', 'manuf')]:
    s = series(ind, ['IDN', 'COD', 'ZMB', 'ZAF'], 2000, 2025); s['measure'] = lab; tr.append(s)
tr = pd.concat(tr)
w = tr.pivot_table(index=['iso3', 'country', 'year'], columns='measure', values='value').reset_index()
NUM['tr'] = {c: {int(r.year): {'ores': round(float(r.ores), 1) if pd.notna(r.ores) else None, 'manuf': round(float(r.manuf), 1) if pd.notna(r.manuf) else None}
                 for r in w[w.iso3 == c].itertuples() if r.year in (2000, 2010, 2013, 2014, 2019, 2020, 2023, 2024, 2025)} for c in w.iso3.unique()}
LC['South Africa'] = '#C2502A'
fig, axs = plt.subplots(1, 2, figsize=(rc.W, 2.7))
lines_custom(w, 'ores', None, '% of merchandise exports', fmt='{:.0f}', unit='%', ylim=(0, 100), ax=axs[0], fig=fig,
             annotate=[(2014, 'ban'), (2020, 'ban')], title='Ores and metals', nudge={'DR Congo': 4, 'Zambia': -4})
lines_custom(w, 'manuf', None, '', fmt='{:.0f}', unit='%', ylim=(0, 100), ax=axs[1], fig=fig,
             annotate=[(2014, 'ban'), (2020, 'ban')], title='Manufactures', nudge={'DR Congo': 3, 'Zambia': -3})
for a in axs: a.set_xlim(1999.5, 2025.5); a.set_xticks([2000, 2010, 2020])
fig.tight_layout(rect=(0, 0, 1, 1), w_pad=5.5)
rc.save(fig, w, 'figs/fig-indonesia-exports')
keep('G export composition', w, ['iso3', 'country', 'year', 'ores', 'manuf'])
src('Indonesia vs DRC, Zambia, South Africa', 'Ores and metals exports; manufactures exports', '% of merchandise exports', '2000-2025',
    'Indonesia, DRC (from 2015), Zambia, South Africa', 'TX.VAL.MMTL.ZS.UN; TX.VAL.MANF.ZS.UN', url=wdi_url('TX.VAL.MMTL.ZS.UN'))

# ======================================================================
# Fig H: FDI net inflows % GDP, average 2016-2025
# ======================================================================
fdi = series('BX.KLT.DINV.WD.GD.ZS', rc.AFRICA + ['IDN', 'CHL', 'AUS', 'WLD'], 2016, 2025)
g = fdi.groupby(['iso3', 'country']).agg(value=('value', 'mean'), n=('value', 'size')).reset_index()
g = g[g.n >= 8]
fa = g[g.iso3.isin(rc.AFRICA)].sort_values('value', ascending=False)
NUM['fdi_n'] = len(fa); NUM['fdi'] = g.set_index('iso3').value.round(1).to_dict()
NUM['fdi_top10'] = fa.head(10)[['country', 'value']].round(1).values.tolist()
fshow = g[g.iso3.isin(set(fa.head(12).iso3) | FOCUS | {'IDN', 'CHL', 'AUS', 'WLD'})].copy()   # top 12 + focus + comparators
rc.hbar(fshow, 'value', 'figs/fig-fdi', highlight=FOCUS | {'IDN', 'CHL', 'AUS', 'WLD'}, unit='%', fmt='{:.1f}', xmax=max(fshow.value) * 1.13)
keep('H FDI 2016-2025', fdi, ['iso3', 'country', 'year', 'value'])
SHEETS['H FDI average'] = g
src('FDI net inflows', 'Foreign direct investment, net inflows', '% of GDP, mean of 2016-2025 (countries with 8+ years)', '2016-2025',
    f'{len(fa)} African countries + comparators', 'BX.KLT.DINV.WD.GD.ZS')

# ======================================================================
# Fig I: exports to Sub-Saharan Africa, 2023
# ======================================================================
ssa = series('TX.VAL.MRCH.R6.ZS', rc.AFRICA + ['IDN', 'CHL', 'WLD'], 2023, 2023)
sa = ssa[ssa.iso3.isin(rc.AFRICA)]
NUM['ssa_n'] = len(sa); NUM['ssa_median'] = round(float(sa.value.median()), 1)
NUM['ssa'] = ssa.set_index('iso3').value.round(1).to_dict()
NUM['ssa_under10'] = int((sa.value < 10).sum()); NUM['ssa_over25'] = int((sa.value > 25).sum())
rc.hbar(ssa, 'value', 'figs/fig-exports-ssa', highlight=FOCUS | {'IDN', 'CHL', 'WLD'}, unit='%', xmax=100,
        ref=(NUM['ssa_median'], f'African median {NUM["ssa_median"]:.0f}%'))
keep('I exports to SSA 2023', ssa, ['iso3', 'country', 'year', 'value'])
src('Exports to Sub-Saharan Africa', 'Merchandise exports to low- and middle-income economies in Sub-Saharan Africa',
    '% of total merchandise exports', '2023', f'{len(sa)} African countries + Indonesia, Chile, World', 'TX.VAL.MRCH.R6.ZS')

# ======================================================================
# Fig J: cobalt value step (restyled from the paper; Ndubuisi et al. 2025)
# ======================================================================
cob = pd.DataFrame({'stage': ['At extraction', 'After local refining'], 'usd_per_kg': [5.80, 16.20]})
fig, ax = plt.subplots(figsize=(rc.W, 1.7))
ax.barh([1, 0], cob.usd_per_kg, color=['#B9B6AE', '#C2502A'], height=0.55)
for yv, v in zip([1, 0], cob.usd_per_kg):
    ax.text(v + 0.25, yv, f'US${v:.2f}', va='center', fontsize=9, fontweight='bold', color=rc.INK)
ax.set_yticks([1, 0]); ax.set_yticklabels(cob.stage, fontsize=8.2)
ax.annotate('', xy=(16.2, 0.32), xytext=(5.8, 0.68), arrowprops=dict(arrowstyle='-|>', color=rc.MUTE, lw=0.8))
ax.text(11.4, 0.62, f'×{16.2/5.8:.1f} after one refining step', fontsize=7.2, color=rc.MUTE, family=rc.MONO, ha='left')
ax.set_xlim(0, 20); ax.spines['left'].set_visible(False); ax.set_xlabel('US$ per kilogram', color=rc.MUTE, fontsize=7.5)
fig.tight_layout(); rc.save(fig, cob, 'figs/fig-cobalt')
keep('J cobalt', cob)
src('Cobalt value step', 'Unit value of Congolese cobalt', 'US$ per kg', 'as reported in source', 'DRC', source='Ndubuisi et al. (2025), World Bank study, as cited in the paper',
    url='see refs.bib: ndubuisi2025wb')

# ======================================================================
# Fig K: projected battery material demand growth (restyled; Xu et al. 2020)
# ======================================================================
xu = pd.DataFrame({'material': ['Nickel', 'Lithium', 'Cobalt', 'Most other materials'], 'low': [28, 18, 17, 15], 'high': [31, 20, 19, 20]})
fig, ax = plt.subplots(figsize=(rc.W, 1.95))
yy = np.arange(len(xu))[::-1]
for yv, r in zip(yy, xu.itertuples()):
    ax.barh(yv, r.low, color=rc.tint('#4A6C8C', 0.7), height=0.5)
    ax.barh(yv, r.high - r.low, left=r.low, color='#4A6C8C', height=0.5)
    ax.text(r.high + 0.4, yv, f'×{r.low} to ×{r.high}', va='center', fontsize=7.6, fontweight='bold')
ax.set_yticks(yy); ax.set_yticklabels(xu.material, fontsize=8)
ax.set_xlim(0, 36); ax.spines['left'].set_visible(False)
ax.set_xlabel('Projected automotive demand in 2050 as a multiple of 2020', color=rc.MUTE, fontsize=7.5)
fig.tight_layout(); rc.save(fig, xu, 'figs/fig-demand')
keep('K demand projections', xu)
src('Battery material demand', 'Projected automotive battery material demand, 2050 relative to 2020 (NCM-dominated scenario)', 'multiple',
    '2020-2050', 'World', source='Xu et al. (2020), Communications Materials, as cited in the paper', url='https://doi.org/10.1038/s43246-020-00095-x')

# ======================================================================
# Fact strips and tiles: numbers for focus countries
# ======================================================================
def val(ind, iso, since=2015):
    d = latest(ind, [iso], since)
    return (round(float(d.value.iloc[0]), 1), int(d.year.iloc[0])) if len(d) else (None, None)
facts = []
for iso in ['COD', 'ZMB', 'ZAF', 'ZWE', 'MAR', 'GIN']:
    row = {'iso3': iso}
    for ind, lab in [('TX.VAL.MMTL.ZS.UN', 'ores'), ('TX.VAL.MANF.ZS.UN', 'manuf'), ('NY.GDP.MINR.RT.ZS', 'rents'),
                     ('EG.ELC.ACCS.ZS', 'access'), ('EG.USE.ELEC.KH.PC', 'kwh'), ('NV.IND.MANF.ZS', 'mva'), ('TX.VAL.MRCH.CD.WT', 'exports')]:
        v, y = val(ind, iso); row[lab] = v; row[lab + '_year'] = y
    facts.append(row)
facts = pd.DataFrame(facts)
NUM['facts'] = facts.set_index('iso3').to_dict('index')
SHEETS['L focus country facts'] = facts
for ind, var, unit in [('EG.ELC.ACCS.ZS', 'Access to electricity', '% of population'), ('NV.IND.MANF.ZS', 'Manufacturing value added', '% of GDP'),
                       ('TX.VAL.MRCH.CD.WT', 'Merchandise exports', 'current US$')]:
    src('Country fact strips', var, unit, 'latest available (see sheet)', 'DRC, Zambia, South Africa, Zimbabwe, Morocco, Guinea', ind)

# ======================================================================
# Map: ores and metals share of merchandise exports, latest year (same data and year rule as Fig A)
# ======================================================================
import ritamap as rm
om = latest('TX.VAL.MMTL.ZS.UN', rc.AFRICA + COMP); om = om[om.iso3.isin(rc.AFRICA)][['iso3', 'country', 'year', 'value']]
MAP_BINS = [0, 1, 5, 10, 25, 50, 100]
rm.africa_map(dict(zip(om.iso3, om.value)), 'figs/fig-map-ores', MAP_BINS, ['#FEEBD6', '#FDCB9A', '#FCA464', '#F07C35', '#CC5214', '#8E3308'],
              'ORES AND METALS (% OF MERCHANDISE EXPORTS)', lambda v: f'{v:.0f}%', 'NO DATA FOR 2015-2025', focus=FOCUS,
              labels={'MAR': (-12, 36, 'right'), 'GIN': (-25, 5, 'left'), 'COD': (7, -6, 'right'), 'ZMB': (8, -13, 'right'), 'ZWE': (8, -20, 'right'), 'ZAF': (40, -33)},
              names={'ZAF': 'South Africa', 'MAR': 'Morocco', 'COD': 'DR Congo'}, suffix={'GIN': ' (2016)'}, data=om)
keep('M map ores share', om)
src('Map: ores and metals share', 'Ores and metals exports; country polygons Natural Earth 1:50m admin-0', '% of merchandise exports',
    f'latest available, {om.year.min()}-{om.year.max()}', f'{len(om)} African countries (Somaliland drawn with Somalia; Western Sahara no data)', 'TX.VAL.MMTL.ZS.UN',
    source='World Bank, World Development Indicators (TX.VAL.MMTL.ZS.UN); Natural Earth')
NUM['map_ores_n'] = len(om); NUM['map_ores_years'] = om.year.value_counts().sort_index().to_dict()
NUM['map_ores_bins'] = [MAP_BINS, rm.bin_counts(dict(zip(om.iso3, om.value)), MAP_BINS)]
NUM['map_ores_missing'] = sorted(set(rc.AFRICA) - set(om.iso3))
NUM['map_ores_over25'] = om[om.value > 25].sort_values('value', ascending=False)[['iso3', 'value', 'year']].round(1).values.tolist()
NUM['map_ores_below1'] = sorted(om[om.value < 1].iso3)
NUM['map_ores_focus'] = om[om.iso3.isin(FOCUS)][['iso3', 'value', 'year']].round(1).values.tolist()

# ======================================================================
# Map: transport and ports. Railways and seaports (Natural Earth 1:10m), landlocked countries (from the Natural Earth
# 1:50m topology) and container port traffic (IS.SHP.GOOD.TU, national totals, latest year 2019-2024)
# ======================================================================
from matplotlib.path import Path as MPath
teu = latest('IS.SHP.GOOD.TU', rc.AFRICA, since=2019)[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'teu'})
LANDLOCKED = rm.landlocked()
ports = rm.points('ne_10m_ports', 7)
ports = ports[~ports.name.isin(['Ceuta', 'Melilla', 'Dakhla'])].copy()   # Spanish enclaves and Western Sahara, not in the TEU data
ne_lab = {rm.feat_iso(f['properties']): (f['properties']['LABEL_X'], f['properties']['LABEL_Y'])
          for f in rm.ne()['features'] if f['properties']['ADM0_A3'] != 'SOL'}
ports['dist_label'] = [np.hypot(r.lon - ne_lab[r.iso3][0], r.lat - ne_lab[r.iso3][1]) for r in ports.itertuples()]
main_port = ports.sort_values(['scalerank', 'dist_label']).groupby('iso3').head(1).set_index('iso3')
# place each national total at the country's main container port where it differs from the highest-ranked port in the layer
MAIN_CONTAINER = {'ZAF': 'Durban', 'NGA': 'Tin Can Island', 'MAR': 'Tangier', 'MOZ': 'Maputo', 'NAM': 'Walvis Bay', 'GHA': 'Tema', 'DZA': 'Alger'}
allp = rm.points('ne_10m_ports', 99)
for iso, nm in MAIN_CONTAINER.items():
    hit = allp[(allp.iso3 == iso) & allp.name.str.contains(nm, case=False, na=False)]
    if len(hit) and iso in main_port.index:
        main_port.loc[iso, ['name', 'lon', 'lat']] = [hit.iloc[0]['name'], hit.iloc[0]['lon'], hit.iloc[0]['lat']]
    print('main port', iso, nm, 'found' if len(hit) else 'NOT FOUND', list(hit.name)[:3])
teu['circle_at'] = [main_port.name.get(i, 'coast point nearest the country label point (no port in layer)') for i in teu.iso3]
at = {i: ((main_port.lon[i], main_port.lat[i]) if i in main_port.index else rm.coast_point(i, *ne_lab[i])) for i in teu.iso3}
teu['circle_lon'] = [at[i][0] for i in teu.iso3]; teu['circle_lat'] = [at[i][1] for i in teu.iso3]
teu['landlocked'] = teu.iso3.isin(LANDLOCKED)
P = ports.drop_duplicates('name').set_index('name')
def plab(n, tlon, tlat, *ha): return (n, P.lon[n], P.lat[n], tlon, tlat, *ha)
rm.africa_circles_map(dict(zip(teu.iso3, teu.teu)), 'figs/fig-map-transport', at, 'CONTAINER PORT TRAFFIC, MILLION TEU', [1e6, 5e6, 10e6],
                      lambda v: f'{v / 1e6:.1f}m TEU', 1e6, None, shade=LANDLOCKED, shade_label='LANDLOCKED COUNTRY',
                      lines=rm.railways(), line_label='RAILWAY', dots=ports, dot_label='SEAPORT', circle_colour='#3E5BA9',
                      labels={'MAR': (-19, 31, 'right'), 'EGY': (40, 35, 'left'), 'ZAF': (36, -36, 'left'), 'ZMB': (22, -9.5, 'right'),
                              'ZWE': (44, -16.5, 'left')},
                      names={'ZAF': 'South Africa', 'MAR': 'Morocco', 'ZMB': 'Zambia', 'ZWE': 'Zimbabwe'},
                      place_labels=[plab('Lobito', 4, -12.5), plab('Walvis Bay', 6, -22), plab('Durban', 38, -29), plab('Beira', 42, -21),
                                    plab('Dar es Salaam', 45, -8), plab('Mombasa', 45, -3), plab('Djibouti', 49, 13)],
                      data=teu)
keep('N map transport TEU', teu)
keep('N map transport ports', ports.drop(columns=['type', 'iata', 'dist_label']))
keep('N map landlocked', pd.DataFrame({'iso3': LANDLOCKED}))
# which seaports does each landlocked country's rail network reach? (connectivity of the Natural Earth railway lines)
net = rm.rail_networks()
port_net = {r.name: net(r.lon, r.lat) for r in ports.drop_duplicates('name').itertuples()}
rails = rm.railways(); V = np.vstack(rails)
reach = []
for f in rm.ne()['features']:
    iso = rm.feat_iso(f['properties'])
    if iso not in LANDLOCKED: continue
    inside = np.zeros(len(V), bool)
    for r in rm._rings(f['geometry']): inside |= MPath(np.asarray(r)).contains_points(V)
    nets = {net(x, y)[0] for x, y in V[inside][::5]}
    ok = sorted(n for n, (pid, d) in port_net.items() if pid in nets and d < 0.05 and ports[ports.name == n].iso3.iloc[0] not in LANDLOCKED)
    reach.append(dict(iso3=iso, rail_vertices=int(inside.sum()), seaports_on_same_rail_network=', '.join(ok)))
reach = pd.DataFrame(reach); keep('N map landlocked rail reach', reach)
src('Map: transport and ports', 'Container port traffic (IS.SHP.GOOD.TU); railways, seaports (scalerank <= 7) Natural Earth 1:10m; country polygons Natural Earth 1:50m',
    'TEU (twenty-foot equivalent units), national total', f'latest available, {teu.year.min()}-{teu.year.max()}', f'{len(teu)} African countries with TEU data', 'IS.SHP.GOOD.TU',
    source='World Bank, World Development Indicators (IS.SHP.GOOD.TU); Natural Earth 1:10m railroads and ports; Natural Earth 1:50m admin-0')
NUM['map_teu_n'] = len(teu); NUM['map_teu_years'] = teu.year.value_counts().sort_index().to_dict()
NUM['map_teu_top'] = teu.sort_values('teu', ascending=False).head(8)[['iso3', 'teu', 'year', 'circle_at']].values.tolist()
NUM['map_teu_total'] = float(teu.teu.sum()); NUM['map_teu_top3_share'] = round(float(teu.nlargest(3, 'teu').teu.sum() / teu.teu.sum() * 100), 1)
NUM['map_teu_focus'] = teu[teu.iso3.isin(FOCUS)][['iso3', 'teu', 'year']].values.tolist()
NUM['map_teu_missing_coastal'] = sorted(set(rc.AFRICA) - set(teu.iso3) - set(LANDLOCKED))
NUM['map_landlocked'] = LANDLOCKED
NUM['map_ports_n'] = len(ports.drop_duplicates('name'))
NUM['map_rail_reach'] = reach.set_index('iso3').seaports_on_same_rail_network.to_dict()

# ======================================================================
# Data package
# ======================================================================
readme = pd.DataFrame({'RITA White Paper No. 02: From geology to value chains (Ndubuisi & Avenyo, 2026). Data package for the charts.': [
    'Each sheet A-K holds the data behind one chart in the paper (letters follow make_figs.py). Sheet L holds the country fact strips.',
    'Sheet Sources lists variable, unit, years, geography, source, URL and access date for every chart and number.',
    'World Bank WDI values are downloaded from api.worldbank.org; "latest" means the most recent non-empty year in the range stated.',
    'Ores and metals = SITC 27, 28 and 68; manufactures = SITC 5-8 excluding 68 (World Bank definitions). Non-monetary gold is in neither.',
    'Cobalt and battery demand figures are taken from the cited studies, not computed by RITA.',
    f'Built by make_figs.py on {ACCESS}. No values are estimated or interpolated.']})
with pd.ExcelWriter(f'data/{SLUG}-data.xlsx') as xw:
    readme.to_excel(xw, sheet_name='README', index=False)
    pd.DataFrame(SOURCES).to_excel(xw, sheet_name='Sources', index=False)
    for k, v in SHEETS.items(): v.to_excel(xw, sheet_name=k[:31], index=False)
json.dump(NUM, open('figs/numbers.json', 'w'), indent=1, default=str)
print(json.dumps(NUM, indent=1, default=str))
