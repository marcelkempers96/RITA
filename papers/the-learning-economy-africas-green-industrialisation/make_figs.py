"""Charts and data package for RITA White Paper No. 01, 'The learning economy'.

Run from this folder:  python3 make_figs.py
Outputs: figs/<name>.pdf/.png/.csv, data/the-learning-economy-africas-green-industrialisation-data.xlsx,
and prints the numbers quoted in the paper (stat tiles, fact strips, key-number boxes) to stdout and to figs/numbers.txt.
Data: World Bank WDI (api.worldbank.org) and Our World in Data energy dataset (github.com/owid/energy-data),
fetched through ../shared/ritachart.py and cached in ../data/cache.
"""
import os, sys, time
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import ritachart as rc
import matplotlib.pyplot as plt

SLUG = 'the-learning-economy-africas-green-industrialisation'
FOCUS = ['ZAF', 'NGA', 'KEN', 'ETH', 'GHA', 'MAR']
ASIA = ['CHN', 'IND', 'VNM', 'IDN', 'BGD', 'THA', 'MYS']
ACCESS = time.strftime('%d %B %Y')
os.makedirs('figs', exist_ok=True); os.makedirs('data', exist_ok=True)

SHEETS = {}     # sheet name -> DataFrame for the data package
SOURCES = []    # rows for the Sources sheet
NUMS = []       # numbers quoted in the text


def src(fig, variable, unit, years, geo, source, url):
    SOURCES.append(dict(figure=fig, variable=variable, unit=unit, years=years, geography=geo, source=source, url=url,
                        accessed=ACCESS))


def num(key, value):
    NUMS.append(f'{key}: {value}'); print(f'  {key}: {value}')


def wburl(i): return f'https://data.worldbank.org/indicator/{i}'


def dumbbell2(df, a, b, out, label='country', a_name='', b_name='', a_col='#B9B6AE', b_col='#1D6B55', highlight=(),
              xlabel='', fmt='{:.1f}', sep=' \u2192 ', xmax=None, sort_by=None):
    """Dot pair per country (a grey, b coloured), sorted by b; label 'a -> b' to the right of the pair."""
    d = df.dropna(subset=[a, b]).sort_values(sort_by or b).copy(); n = len(d)
    fig, ax = plt.subplots(figsize=(rc.W, min(rc.MAXH, max(1.8, 0.7 + n * 0.152)))); hl = set(highlight)
    xm = xmax or d[[a, b]].max().max() * 1.22
    for i, (_, r) in enumerate(d.iterrows()):
        ax.plot([r[a], r[b]], [i, i], color='#CFCCC5', lw=1.1, zorder=1)
        ax.text(max(r[a], r[b]) + xm * 0.012, i, fmt.format(r[a]) + sep + fmt.format(r[b]), va='center', fontsize=6.6, color=rc.INK)
    ax.scatter(d[a], range(n), color=a_col, s=16, zorder=2, label=a_name.upper())
    ax.scatter(d[b], range(n), color=b_col, s=16, zorder=3, label=b_name.upper())
    ax.set_yticks(range(n)); ax.set_yticklabels(d[label], fontsize=7.0)
    for t, (_, r) in zip(ax.get_yticklabels(), d.iterrows()):
        if r.get('iso3') in hl: t.set_fontweight('bold')
    ax.spines['left'].set_visible(False); ax.set_ylim(-0.7, n - 0.3); ax.set_xlim(0, xm)
    ax.set_xlabel(xlabel, color=rc.MUTE, fontsize=7.5)
    fig.legend(loc='upper left', bbox_to_anchor=(0, 1.0), ncol=2, prop={'family': rc.MONO, 'size': 6.6}, handletextpad=0.3, borderaxespad=0)
    fig.tight_layout(rect=(0, 0, 1, 0.975)); rc.save(fig, d, out)


def latest_from_series(ind, countries, start=1995, min_year=None):
    d = rc.wb(ind, countries, start=start, end=2025)
    d = d.sort_values('year').groupby('iso3').tail(1)
    if min_year: d = d[d.year >= min_year]
    return d


# ---------------------------------------------------------------- 1. Manufacturing value added, 2000 vs latest
print('Fig: manufacturing value added 2000 vs latest')
m = rc.wb('NV.IND.MANF.ZS', rc.AFRICA + ['SSF', 'WLD'] + ASIA, start=1995, end=2025)
m00 = m[m.year == 2000][['iso3', 'country', 'value']].rename(columns={'value': 'mva_2000'})
mlt = m[m.iso3.isin(rc.AFRICA)].sort_values('year').groupby('iso3').tail(1)
mlt = mlt[mlt.year >= 2022][['iso3', 'year', 'value']].rename(columns={'value': 'mva_latest', 'year': 'latest_year'})
mva = m00[m00.iso3.isin(rc.AFRICA)].merge(mlt, on='iso3')
mva['change_pp'] = mva.mva_latest - mva.mva_2000
mva['label'] = mva.country + np.where(mva.latest_year < 2025, ' (' + mva.latest_year.astype(str) + ')', '')
dumbbell2(mva, 'mva_2000', 'mva_latest', 'figs/mva-2000-latest', label='label', a_name='2000', b_name='Latest year (2025 unless shown)',
          highlight=set(FOCUS), xlabel='Manufacturing value added, % of GDP', xmax=56)
SHEETS['F_mva_2000_latest'] = mva
src('Manufacturing share, 2000 vs latest', 'Manufacturing, value added (NV.IND.MANF.ZS)', '% of GDP', '2000; latest 2022-2024',
    f'{len(mva)} African countries', 'World Bank, World Development Indicators', wburl('NV.IND.MANF.ZS'))
fell = (mva.change_pp < 0).sum()
num('MVA countries covered', len(mva)); num('MVA countries where share fell since 2000', fell)
num('MVA median 2000', round(mva.mva_2000.median(), 1)); num('MVA median latest', round(mva.mva_latest.median(), 1))
for c in FOCUS:
    r = mva[mva.iso3 == c]
    if len(r): num(f'MVA {c}', f'{r.mva_2000.iloc[0]:.1f} (2000) -> {r.mva_latest.iloc[0]:.1f} ({r.latest_year.iloc[0]})')
print(mva.sort_values('change_pp')[['country', 'mva_2000', 'mva_latest', 'latest_year', 'change_pp']].round(1).to_string())

# ---------------------------------------------------------------- 2. Manufacturing share over time, SSA vs comparators
print('Fig: manufacturing share over time')
LN = {'SSF': ('Sub-Saharan Africa', '#C2502A'), 'WLD': ('World', '#111110'), 'VNM': ('Vietnam', '#3E5BA9'),
      'BGD': ('Bangladesh', '#7F97CF'), 'ZAF': ('South Africa', '#D9A441'), 'NGA': ('Nigeria', '#E08A62')}
ls = m[m.iso3.isin(LN)].copy(); ls = ls[ls.year <= 2024]
fig, ax = plt.subplots(figsize=(rc.W, 2.6))
ends = []
for iso, (name, col) in LN.items():
    s = ls[ls.iso3 == iso].sort_values('year')
    ax.plot(s.year, s.value, color=col, lw=2.0 if iso == 'SSF' else 1.4, zorder=3)
    ends.append([s.value.iloc[-1], name, col, s.year.iloc[-1]])
# spread end labels so they do not overlap
ends.sort(key=lambda e: e[0]); pos = []
for e in ends:
    y = e[0] if not pos else max(e[0], pos[-1] + 1.9)
    pos.append(y)
for e, y in zip(ends, pos):
    ax.text(e[3] + 0.6, y, f'{e[1]} {e[0]:.1f}%', fontsize=7.2, va='center', color=e[2],
            fontweight='bold' if e[1] == 'Sub-Saharan Africa' else 'normal')
ax.set_xlim(1995, 2024); ax.set_ylim(0, 30)
ax.set_ylabel('Manufacturing value added, % of GDP', color=rc.MUTE, fontsize=7.5)
ax.grid(axis='y', color=rc.LINE, lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(rect=(0, 0, 0.84, 1))
rc.save(fig, ls[['iso3', 'country', 'year', 'value']], 'figs/mva-trend')
SHEETS['F_mva_trend'] = ls[['iso3', 'country', 'year', 'value']]
src('Manufacturing share over time', 'Manufacturing, value added (NV.IND.MANF.ZS)', '% of GDP', '1995-2024',
    'Sub-Saharan Africa aggregate, World, Vietnam, Bangladesh, South Africa, Nigeria', 'World Bank, World Development Indicators',
    wburl('NV.IND.MANF.ZS'))
for iso in LN:
    s = ls[ls.iso3 == iso].sort_values('year')
    num(f'MVA trend {iso}', f'{s.value.iloc[0]:.1f} ({s.year.iloc[0]}) -> {s.value.iloc[-1]:.1f} ({s.year.iloc[-1]})')

# ---------------------------------------------------------------- 3. Medium- and high-tech share of MVA
print('Fig: medium and high-tech share of MVA')
tt = rc.wb('NV.MNF.TECH.ZS.UN', rc.AFRICA + ASIA, start=2000, end=2025)
tl = tt.sort_values('year').groupby('iso3').tail(1)
# flag series that have not changed since 2015 (values carried forward in the source)
flat = tt[tt.year >= 2015].groupby('iso3').value.agg(lambda s: s.round(3).nunique() == 1)
tl['flat_since_2015'] = tl.iso3.map(flat)
marks = {i: '*' for i in tl[tl.flat_since_2015].iso3}
rc.hbar(tl, 'value', 'figs/mht-share', highlight=set(FOCUS) | set(ASIA), xmax=52, unit='%', fmt='{:.0f}', note_marks=marks, height_per=0.112)
SHEETS['F_mht_share'] = tl[['iso3', 'country', 'year', 'value', 'flat_since_2015']]
src('Medium- and high-tech share of manufacturing', 'Medium and high-tech manufacturing value added (NV.MNF.TECH.ZS.UN), from UNIDO CIP',
    '% of manufacturing value added', f'latest {tl.year.min()}-{tl.year.max()}', f'{tl.iso3.isin(rc.AFRICA).sum()} African countries and 7 Asian comparators',
    'World Bank, World Development Indicators (UNIDO Competitive Industrial Performance data)', wburl('NV.MNF.TECH.ZS.UN'))
af = tl[tl.iso3.isin(rc.AFRICA)]; asia = tl[tl.iso3.isin(ASIA)]
num('MHT African countries', len(af)); num('MHT African median', round(af.value.median(), 1))
num('MHT Asian comparators', ', '.join(f'{r.country} {r.value:.1f}' for _, r in asia.iterrows()))
num('MHT Asian median', round(asia.value.median(), 1))
num('MHT African countries >= 30%', ', '.join(f'{r.country} {r.value:.1f}' for _, r in af[af.value >= 30].iterrows()))
num('MHT flat since 2015 (marked *)', ', '.join(sorted(af[af.flat_since_2015].country)))
num('MHT years', f'{tl.year.min()}-{tl.year.max()}')
for c in FOCUS:
    r = tl[tl.iso3 == c]
    num(f'MHT {c}', f'{r.value.iloc[0]:.1f} ({r.year.iloc[0]})')
zaf = tt[tt.iso3 == 'ZAF'].sort_values('year').set_index('year').value
num('MHT ZAF 2020 vs 2021 vs latest', f'{zaf.get(2020):.1f}, {zaf.get(2021):.1f}, {zaf.iloc[-1]:.1f}')

# ---------------------------------------------------------------- 4. High-technology exports
print('Fig: high-tech exports')
hx = latest_from_series('TX.VAL.TECH.MF.ZS', rc.AFRICA + ASIA, start=2015, min_year=2018)
hx['label'] = hx.country + ' (' + hx.year.astype(str) + ')'
hx.loc[hx.year >= 2023, 'label'] = hx.country
rc.hbar(hx, 'value', 'figs/hightech-exports', label='label', highlight=set(FOCUS) | set(ASIA), xmax=68, unit='%', fmt='{:.1f}', height_per=0.105)
SHEETS['F_hightech_exports'] = hx[['iso3', 'country', 'year', 'value']]
af = hx[hx.iso3.isin(rc.AFRICA)]
src('High-technology exports', 'High-technology exports (TX.VAL.TECH.MF.ZS)', '% of manufactured exports', f'latest 2018-2024',
    f'{len(af)} African countries and {hx.iso3.isin(ASIA).sum()} Asian comparators', 'World Bank, World Development Indicators (UN Comtrade)',
    wburl('TX.VAL.TECH.MF.ZS'))
num('HTX African countries', len(af)); num('HTX African median', round(af.value.median(), 1))
num('HTX African countries below 5%', (af.value < 5).sum())
num('HTX top African', ', '.join(f'{r.country} {r.value:.1f}' for _, r in af.nlargest(4, 'value').iterrows()))
num('HTX Asia', ', '.join(f'{r.country} {r.value:.1f}' for _, r in hx[hx.iso3.isin(ASIA)].iterrows()))
for c in FOCUS:
    r = hx[hx.iso3 == c]
    if len(r): num(f'HTX {c}', f'{r.value.iloc[0]:.1f} ({r.year.iloc[0]})')

# ---------------------------------------------------------------- 5. Manufactures in imports vs exports
print('Fig: manufactures in merchandise imports and exports')
mi = latest_from_series('TM.VAL.MANF.ZS.UN', rc.AFRICA, start=2015, min_year=2020)
mx = latest_from_series('TX.VAL.MANF.ZS.UN', rc.AFRICA, start=2015, min_year=2020)
tr = mi[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'imports', 'year': 'year_imp'}).merge(
    mx[['iso3', 'year', 'value']].rename(columns={'value': 'exports', 'year': 'year_exp'}), on='iso3')
tr = tr[tr.year_imp == tr.year_exp].rename(columns={'year_imp': 'year'}).drop(columns='year_exp')
tr['gap_pp'] = tr.imports - tr.exports
d = tr.sort_values('imports').copy(); n = len(d)
fig, ax = plt.subplots(figsize=(rc.W, min(rc.MAXH, 0.7 + n * 0.152)))
for i, (_, r) in enumerate(d.iterrows()):
    ax.plot([r.exports, r.imports], [i, i], color='#CFCCC5', lw=1.1, zorder=1)
ax.scatter(d.exports, range(n), color='#C2502A', s=16, zorder=3, label='MANUFACTURES IN EXPORTS (SECOND VALUE)')
ax.scatter(d.imports, range(n), color='#3E5BA9', s=16, zorder=3, label='MANUFACTURES IN IMPORTS (FIRST VALUE)')
for i, (_, r) in enumerate(d.iterrows()):
    ax.text(max(r.imports, r.exports) + 1.2, i, f'{r.imports:.0f}% / {r.exports:.0f}%', va='center', fontsize=6.6, color=rc.INK)
ax.set_yticks(range(n)); ax.set_yticklabels([f'{r.country}' + ('' if r.year >= 2023 else f' ({r.year})') for _, r in d.iterrows()], fontsize=7.0)
for t, (_, r) in zip(ax.get_yticklabels(), d.iterrows()):
    if r.iso3 in FOCUS: t.set_fontweight('bold')
ax.spines['left'].set_visible(False); ax.set_ylim(-0.7, n - 0.3); ax.set_xlim(0, 112)
ax.set_xlabel('Share of merchandise trade, %', color=rc.MUTE, fontsize=7.5)
fig.legend(loc='upper left', bbox_to_anchor=(0, 1.0), ncol=2, prop={'family': rc.MONO, 'size': 6.6}, handletextpad=0.3, borderaxespad=0)
fig.tight_layout(rect=(0, 0, 1, 0.975))
rc.save(fig, d, 'figs/manufactures-trade')
SHEETS['F_manufactures_trade'] = d
src('Manufactures in imports and exports', 'Manufactures imports (TM.VAL.MANF.ZS.UN) and exports (TX.VAL.MANF.ZS.UN)',
    '% of merchandise imports / exports', 'latest common year 2020-2024', f'{len(d)} African countries',
    'World Bank, World Development Indicators (UN Comtrade)', wburl('TM.VAL.MANF.ZS.UN') + '; ' + wburl('TX.VAL.MANF.ZS.UN'))
num('TRADE countries', len(d)); num('TRADE imports share > exports share', (d.gap_pp > 0).sum())
num('TRADE median imports', round(d.imports.median(), 1)); num('TRADE median exports', round(d.exports.median(), 1))
num('TRADE years', f'{d.year.min()}-{d.year.max()}')
for c in FOCUS:
    r = d[d.iso3 == c]
    if len(r): num(f'TRADE {c}', f'imp {r.imports.iloc[0]:.1f} / exp {r.exports.iloc[0]:.1f} ({r.year.iloc[0]})')

# ---------------------------------------------------------------- 6. Firms offering formal training (Enterprise Surveys)
print('Fig: firms offering formal training')
fr = latest_from_series('IC.FRM.TRNG.ZS', rc.AFRICA + ASIA, start=2000, min_year=2016)
fr['label'] = fr.country + ' (' + fr.year.astype(str) + ')'
rc.hbar(fr, 'value', 'figs/firm-training', label='label', highlight=set(FOCUS) | set(ASIA), xmax=88, unit='%', fmt='{:.0f}', height_per=0.105)
SHEETS['F_firm_training'] = fr[['iso3', 'country', 'year', 'value']]
af = fr[fr.iso3.isin(rc.AFRICA)]
src('Firms offering formal training', 'Firms offering formal training (IC.FRM.TRNG.ZS), World Bank Enterprise Surveys', '% of firms',
    f'latest survey {fr.year.min()}-{fr.year.max()}', f'{len(af)} African countries and {fr.iso3.isin(ASIA).sum()} Asian comparators',
    'World Bank, World Development Indicators (Enterprise Surveys)', wburl('IC.FRM.TRNG.ZS'))
num('TRAIN African countries', len(af)); num('TRAIN African median', round(af.value.median(), 1))
num('TRAIN African below 25%', (af.value < 25).sum()); num('TRAIN years', f'{fr.year.min()}-{fr.year.max()}')
num('TRAIN top African', ', '.join(f'{r.country} {r.value:.1f}' for _, r in af.nlargest(4, 'value').iterrows()))
num('TRAIN Asia', ', '.join(f'{r.country} {r.value:.1f} ({r.year})' for _, r in fr[fr.iso3.isin(ASIA)].iterrows()))
for c in FOCUS:
    r = fr[fr.iso3 == c]
    if len(r): num(f'TRAIN {c}', f'{r.value.iloc[0]:.1f} ({r.year.iloc[0]})')

# ---------------------------------------------------------------- 7. Unemployment by education
print('Fig: unemployment, advanced vs basic education')
ua = rc.wb('SL.UEM.ADVN.ZS', rc.AFRICA, start=2000, end=2025); ub = rc.wb('SL.UEM.BASC.ZS', rc.AFRICA, start=2000, end=2025)
ue = ua[['iso3', 'country', 'year', 'value']].merge(ub[['iso3', 'year', 'value']], on=['iso3', 'year'], suffixes=('_adv', '_basic'))
ue = ue.sort_values('year').groupby('iso3').tail(1); ue = ue[ue.year >= 2015].rename(columns={'value_adv': 'advanced', 'value_basic': 'basic'})
ue['label'] = ue.country + ' (' + ue.year.astype(str) + ')'
ue['ratio'] = ue.advanced / ue.basic
dumbbell2(ue, 'basic', 'advanced', 'figs/unemployment-education', label='label', a_name='Basic education',
          b_name='Advanced education', highlight=set(FOCUS), sep=' | ', xmax=48,
          xlabel='Unemployment rate, % of labour force with that level of education (labels: basic | advanced)', b_col='#C2502A')
SHEETS['F_unemployment_education'] = ue
src('Unemployment by level of education', 'Unemployment with advanced education (SL.UEM.ADVN.ZS) and with basic education (SL.UEM.BASC.ZS), ILO',
    '% of labour force with that education level', 'latest common year 2015-2024', f'{len(ue)} African countries',
    'World Bank, World Development Indicators (ILO)', wburl('SL.UEM.ADVN.ZS') + '; ' + wburl('SL.UEM.BASC.ZS'))
num('UNEMP countries', len(ue)); num('UNEMP advanced > basic', (ue.advanced > ue.basic).sum())
num('UNEMP at least twice', (ue.ratio >= 2).sum()); num('UNEMP median adv', round(ue.advanced.median(), 1))
num('UNEMP median basic', round(ue.basic.median(), 1))
for c in FOCUS:
    r = ue[ue.iso3 == c]
    if len(r): num(f'UNEMP {c}', f'adv {r.advanced.iloc[0]:.1f} / basic {r.basic.iloc[0]:.1f} ({r.year.iloc[0]})')

# ---------------------------------------------------------------- 8. Tertiary enrolment: early 2000s vs latest
print('Fig: tertiary enrolment')
te = rc.wb('SE.TER.ENRR', rc.AFRICA, start=2000, end=2025)
e0 = te[te.year.between(2000, 2005)].sort_values('year').groupby('iso3').head(1)[['iso3', 'country', 'year', 'value']]
e1 = te[te.year >= 2018].sort_values('year').groupby('iso3').tail(1)[['iso3', 'year', 'value']]
ter = e0.rename(columns={'year': 'year_early', 'value': 'early'}).merge(e1.rename(columns={'year': 'year_latest', 'value': 'latest'}), on='iso3')
ter['label'] = ter.country + ' (' + ter.year_early.astype(str) + '-' + ter.year_latest.astype(str) + ')'
dumbbell2(ter, 'early', 'latest', 'figs/tertiary-enrolment', label='label', a_name='First year 2000-2005',
          b_name='Latest year 2018-2025', highlight=set(FOCUS), xlabel='Gross tertiary enrolment ratio, %', b_col='#3E5BA9')
SHEETS['F_tertiary_enrolment'] = ter
src('Tertiary enrolment', 'School enrolment, tertiary (SE.TER.ENRR), UNESCO Institute for Statistics', '% gross',
    'first year 2000-2005; latest year 2018-2025', f'{len(ter)} African countries', 'World Bank, World Development Indicators (UNESCO UIS)',
    wburl('SE.TER.ENRR'))
num('TER countries', len(ter)); num('TER rose', (ter.latest > ter.early).sum())
num('TER median early', round(ter.early.median(), 1)); num('TER median latest', round(ter.latest.median(), 1))
ter_mva = ter.merge(mva[['iso3', 'mva_2000', 'mva_latest']], on='iso3')
num('TER & MVA: enrolment up and MVA share down', ((ter_mva.latest > ter_mva.early) & (ter_mva.mva_latest < ter_mva.mva_2000)).sum())
num('TER & MVA: countries in both', len(ter_mva))
for c in FOCUS:
    r = ter[ter.iso3 == c]
    if len(r): num(f'TER {c}', f'{r.early.iloc[0]:.1f} ({r.year_early.iloc[0]}) -> {r.latest.iloc[0]:.1f} ({r.year_latest.iloc[0]})')

# ---------------------------------------------------------------- 9. R&D expenditure
print('Fig: R&D expenditure')
rd = latest_from_series('GB.XPD.RSDV.GD.ZS', rc.AFRICA + ASIA, start=2005, min_year=2010)
rd['label'] = rd.country + ' (' + rd.year.astype(str) + ')'
rc.hbar(rd, 'value', 'figs/rd-expenditure', label='label', highlight=set(FOCUS) | set(ASIA), xmax=3.0, unit='%', fmt='{:.2f}', height_per=0.12)
SHEETS['F_rd_expenditure'] = rd[['iso3', 'country', 'year', 'value']]
af = rd[rd.iso3.isin(rc.AFRICA)]
src('R&D expenditure', 'Research and development expenditure (GB.XPD.RSDV.GD.ZS), UNESCO Institute for Statistics', '% of GDP',
    f'latest {rd.year.min()}-{rd.year.max()}', f'{len(af)} African countries and {rd.iso3.isin(ASIA).sum()} Asian comparators',
    'World Bank, World Development Indicators (UNESCO UIS)', wburl('GB.XPD.RSDV.GD.ZS'))
num('RD African countries', len(af)); num('RD African median', round(af.value.median(), 2))
num('RD African >= 1%', ', '.join(f'{r.country} {r.value:.2f} ({r.year})' for _, r in af[af.value >= 0.995].iterrows()) or 'none')
num('RD African below 0.5%', (af.value < 0.5).sum())
num('RD Asia', ', '.join(f'{r.country} {r.value:.2f} ({r.year})' for _, r in rd[rd.iso3.isin(ASIA)].iterrows()))
rs = latest_from_series('SP.POP.SCIE.RD.P6', rc.AFRICA + ASIA, start=2005, min_year=2010)
SHEETS['T_researchers'] = rs[['iso3', 'country', 'year', 'value']]
src('Fact strips (researchers)', 'Researchers in R&D (SP.POP.SCIE.RD.P6), UNESCO Institute for Statistics', 'per million people',
    'latest 2010-2024', 'African countries and Asian comparators', 'World Bank, World Development Indicators (UNESCO UIS)', wburl('SP.POP.SCIE.RD.P6'))
for c in FOCUS:
    r = rd[rd.iso3 == c]
    if len(r): num(f'RD {c}', f'{r.value.iloc[0]:.2f} ({r.year.iloc[0]})')
    r = rs[rs.iso3 == c]
    if len(r): num(f'RESEARCHERS {c}', f'{r.value.iloc[0]:.0f} ({r.year.iloc[0]})')
num('RESEARCHERS African median', round(rs[rs.iso3.isin(rc.AFRICA)].value.median(), 0))
num('RESEARCHERS Asia', ', '.join(f'{r.country} {r.value:.0f} ({r.year})' for _, r in rs[rs.iso3.isin(ASIA)].iterrows()))

# ---------------------------------------------------------------- 10. Solar and wind generation in Africa (OWID)
print('Fig: solar and wind electricity in Africa')
en = rc.owid_energy()
afr = en[(en.country == 'Africa') & en.year.between(2010, 2024)][['year', 'solar_electricity', 'wind_electricity', 'electricity_generation']].copy()
afr['solar_wind_share_pct'] = (afr.solar_electricity + afr.wind_electricity) / afr.electricity_generation * 100
afr = afr.rename(columns={'solar_electricity': 'solar_twh', 'wind_electricity': 'wind_twh', 'electricity_generation': 'total_generation_twh'})
rc.columns(afr, 'year', ['solar_twh', 'wind_twh'], 'figs/solar-wind-africa', names=['Solar', 'Wind'], colours=['#E2A93B', '#2F6B57'],
           stacked=True, fmt='{:.0f}', ylabel='Electricity generation, TWh')
SHEETS['F_solar_wind_africa'] = afr
src('Solar and wind electricity in Africa', 'Solar and wind electricity generation; total electricity generation', 'TWh', '2010-2024',
    'Africa (OWID aggregate)', 'Our World in Data energy dataset (Ember; Energy Institute Statistical Review of World Energy)',
    'https://github.com/owid/energy-data')
a15 = afr[afr.year == 2015].iloc[0]; a24 = afr[afr.year == 2024].iloc[0]
num('SW 2015 TWh', round(a15.solar_twh + a15.wind_twh, 1)); num('SW 2024 TWh', round(a24.solar_twh + a24.wind_twh, 1))
num('SW 2024 solar', a24.solar_twh); num('SW 2024 wind', a24.wind_twh)
num('SW multiple 2015-2024', round((a24.solar_twh + a24.wind_twh) / (a15.solar_twh + a15.wind_twh), 1))
num('SW share of generation 2024', round(a24.solar_wind_share_pct, 1)); num('SW share 2015', round(a15.solar_wind_share_pct, 1))
num('SW total generation 2024', a24.total_generation_twh)
# country split for 2024 (key numbers box)
own = en[(en.iso_code.isin(rc.AFRICA)) & (en.year == 2024)][['iso_code', 'country', 'solar_electricity', 'wind_electricity']].dropna()
own['sw'] = own.solar_electricity + own.wind_electricity
own = own.sort_values('sw', ascending=False)
SHEETS['T_solar_wind_countries_2024'] = own
tot = own.sw.sum()
num('SW countries 2024 top', ', '.join(f'{r.country} {r.sw:.1f}' for _, r in own.head(5).iterrows()))
num('SW top3 share of country sum', round(own.head(3).sw.sum() / tot * 100, 1)); num('SW country sum 2024', round(tot, 1))

# ---------------------------------------------------------------- 11. Converted figure: temporal coverage of RITA studies
print('Fig: study coverage (converted from pgfplots)')
cov = pd.DataFrame([
    ('Avenyo & Tregenna (2022): 68 economies', 1990, 2016, 'panel'),
    ('Ndubuisi et al. (2026): 52 African countries', 2000, 2022, 'panel'),
    ('Owusu et al. (2025): 34 African countries', 2003, 2014, 'panel'),
    ('Mazzi et al. (2024): South African firms', 2009, 2017, 'panel'),
    ('Avenyo & Kraemer-Mbula (2021): 513 informal firms', 2013, 2015, 'survey'),
    ('Avenyo (2018): 513 informal firms, Ghana', 2016, 2016, 'survey')], columns=['study', 'start', 'end', 'type'])
fig, ax = plt.subplots(figsize=(rc.W, 2.4))
for i, r in enumerate(cov[::-1].itertuples()):
    col = '#4A6C8C' if r.type == 'panel' else '#B9B6AE'
    if r.start == r.end:
        ax.scatter([r.start], [i], marker='s', s=40, color=col, zorder=3)
        ax.text(r.end + 0.8, i, f'{r.start}', va='center', fontsize=7, color=rc.INK)
    else:
        ax.plot([r.start, r.end], [i, i], color=col, lw=7, solid_capstyle='butt', zorder=3)
        ax.text(r.end + 0.8, i, f'{r.start}-{r.end}', va='center', fontsize=7, color=rc.INK)
ax.set_yticks(range(len(cov))); ax.set_yticklabels(cov.study[::-1], fontsize=7.4)
ax.set_xlim(1988, 2029); ax.spines['left'].set_visible(False)
ax.grid(axis='x', color=rc.LINE, lw=0.5); ax.set_axisbelow(True)
h = [plt.Line2D([0], [0], marker='s', ls='', ms=6, color=c) for c in ('#4A6C8C', '#B9B6AE')]
fig.legend(h, ['COUNTRY OR FIRM PANEL', 'GHANA INFORMAL-ENTERPRISE SURVEY'], loc='upper left', bbox_to_anchor=(0, 1.0), ncol=2,
           prop={'family': rc.MONO, 'size': 6.6}, handletextpad=0.3, borderaxespad=0)
fig.tight_layout(rect=(0, 0, 1, 0.93))
rc.save(fig, cov, 'figs/study-coverage')
SHEETS['F_study_coverage'] = cov
src('Temporal coverage of RITA studies', 'Years covered by each study', 'years', '1990-2022', 'as listed', 'The studies cited (see References)', '')

# ---------------------------------------------------------------- check (no chart): technology share vs CO2 intensity
# We tested a simple cross-country scatter to echo Avenyo & Tregenna (2022). It shows no negative relationship in raw
# 2022 data, so it is not charted; the numbers are kept in the data package and quoted in a key-numbers box.
print('Check: MHT share vs CO2 per unit of GDP, 2022')
co2 = rc.owid_co2()
chk = tt[tt.year == 2022][['iso3', 'country', 'value']].rename(columns={'value': 'mht_share_2022'}).merge(
    co2[co2.year == 2022][['iso_code', 'co2_per_gdp']], left_on='iso3', right_on='iso_code').drop(columns='iso_code').dropna()
chk = chk[chk.iso3.isin(rc.AFRICA)]
rho = chk[['mht_share_2022', 'co2_per_gdp']].corr(method='spearman').iloc[0, 1]
SHEETS['T_tech_co2_check'] = chk
src('Key numbers box (technology share vs CO2 intensity check)', 'NV.MNF.TECH.ZS.UN (2022); CO2 emissions per unit of GDP (co2_per_gdp, kg per international-$)',
    '% of MVA; kg CO2 per $ (PPP)', '2022', f'{len(chk)} African countries', 'World Bank WDI (UNIDO); Our World in Data CO2 dataset (Global Carbon Project)',
    'https://github.com/owid/co2-data')
num('CO2 check countries', len(chk)); num('CO2 check Spearman rho', round(rho, 2))

# ---------------------------------------------------------------- fact strips for focus countries
print('Fact strips')
terl = latest_from_series('SE.TER.ENRR', rc.AFRICA, start=2000, min_year=2015)
rows = []
for c in FOCUS:
    def g(df, col='value', yc='year'):
        r = df[df.iso3 == c]
        return (r[col].iloc[0], r[yc].iloc[0]) if len(r) else (None, None)
    rows.append(dict(iso3=c, country=mva[mva.iso3 == c].country.iloc[0],
                     mva=g(mva, 'mva_latest', 'latest_year'), mht=g(tl), htx=g(hx), train=g(fr), ter=g(terl),
                     rd=g(rd), researchers=g(rs), unemp_adv=g(ue, 'advanced')))
facts = pd.DataFrame(rows)
flat_rows = []
for r in rows:
    for k in ['mva', 'mht', 'htx', 'train', 'ter', 'rd', 'researchers', 'unemp_adv']:
        flat_rows.append(dict(iso3=r['iso3'], country=r['country'], measure=k, value=r[k][0], year=r[k][1]))
facts_long = pd.DataFrame(flat_rows)
facts_long.to_csv('figs/fact-strips.csv', index=False)
SHEETS['T_fact_strips'] = facts_long
src('Country fact strips', 'MVA % GDP; medium/high-tech share of MVA; high-tech exports; firms offering training; tertiary enrolment; R&D % GDP; researchers per million; unemployment with advanced education',
    'as in each chart', 'latest available year, shown per value', 'South Africa, Nigeria, Kenya, Ethiopia, Ghana, Morocco',
    'World Bank, World Development Indicators', 'https://data.worldbank.org')
print(facts_long.to_string())

# ---------------------------------------------------------------- Map: manufacturing value added, latest year (same data and year rule as Fig. mva-2000-latest)
print('Map: manufacturing value added')
import ritamap as rm
mm = rc.wb('NV.IND.MANF.ZS', rc.AFRICA, start=1995, end=2025).sort_values('year').groupby('iso3').tail(1)
mm = mm[mm.year >= 2022][['iso3', 'country', 'year', 'value']].rename(columns={'value': 'mva_latest', 'year': 'latest_year'})
MAP_BINS = [0, 5, 7.5, 10, 12.5, 15, 30]
rm.africa_map(dict(zip(mm.iso3, mm.mva_latest)), 'figs/map-mva', MAP_BINS, ['#E5E2F0', '#CBC9E2', '#ADABD3', '#8F89C1', '#6A51A3', '#4A1486'],
              'MANUFACTURING, LATEST YEAR (% OF GDP)', lambda v: f'{v:.1f}%', 'NO DATA FOR 2022-2025', focus=FOCUS,
              labels={'MAR': (-12, 36, 'right'), 'GHA': (-12, 2), 'NGA': (2, -3, 'right'), 'ETH': (50, 13), 'KEN': (50, 3), 'ZAF': (40, -33)},
              names={'ZAF': 'South Africa', 'MAR': 'Morocco'}, data=mm)
SHEETS['F_map_mva'] = mm
src('Map: manufacturing share, latest year', 'Manufacturing, value added (NV.IND.MANF.ZS); country polygons Natural Earth 1:50m admin-0', '% of GDP',
    f'latest year {mm.latest_year.min()}-{mm.latest_year.max()}', f'{len(mm)} African countries (Somaliland drawn with Somalia; Western Sahara no data)',
    'World Bank, World Development Indicators; Natural Earth', wburl('NV.IND.MANF.ZS'))
num('MAP MVA countries', len(mm)); num('MAP MVA years', mm.latest_year.value_counts().sort_index().to_dict())
num('MAP MVA bins ' + str(MAP_BINS), rm.bin_counts(dict(zip(mm.iso3, mm.mva_latest)), MAP_BINS))
num('MAP MVA missing', sorted(set(rc.AFRICA) - set(mm.iso3)))
num('MAP MVA above 15', mm[mm.mva_latest > 15].sort_values('mva_latest')[['iso3', 'mva_latest']].round(1).values.tolist())
num('MAP MVA focus', mm[mm.iso3.isin(FOCUS)][['iso3', 'mva_latest', 'latest_year']].round(1).values.tolist())
num('MAP MVA Sahel/Horn', mm[mm.iso3.isin(['MRT', 'MLI', 'BFA', 'NER', 'TCD', 'ETH', 'DJI'])][['iso3', 'mva_latest']].round(1).values.tolist())

# ---------------------------------------------------------------- Map: GDP per capita, current US$, 2025 (log-spaced classes)
print('Map: GDP per capita')
gp = rc.wb('NY.GDP.PCAP.CD', rc.AFRICA, start=2025)[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'gdp_pc_usd'})
GDP_BINS = [200, 500, 1000, 2000, 5000, 10000, 25000]
rm.africa_map(dict(zip(gp.iso3, gp.gdp_pc_usd)), 'figs/map-gdp-per-capita', GDP_BINS, ['#E0F3F8', '#BCE0EC', '#8EC4DD', '#5B9FC8', '#3477AE', '#1A4F8A'],
              'GDP PER PERSON, 2025 (CURRENT US$, LOG SCALE)', lambda v: f'${v:,.0f}', 'NO DATA FOR 2025', focus=FOCUS,
              labels={'MAR': (-12, 36, 'right'), 'GHA': (-12, 2), 'NGA': (2, -3, 'right'), 'ETH': (50, 13), 'KEN': (50, 3), 'ZAF': (40, -33)},
              names={'ZAF': 'South Africa', 'MAR': 'Morocco'}, data=gp)
SHEETS['F_map_gdp_pc'] = gp
src('Map: GDP per capita', 'GDP per capita (NY.GDP.PCAP.CD); country polygons Natural Earth 1:50m admin-0', 'current US$', '2025',
    f'{len(gp)} African countries (Somaliland drawn with Somalia; Western Sahara no data)', 'World Bank, World Development Indicators; Natural Earth', wburl('NY.GDP.PCAP.CD'))
num('MAP GDP countries', len(gp)); num('MAP GDP missing', sorted(set(rc.AFRICA) - set(gp.iso3)))
num('MAP GDP bins ' + str(GDP_BINS), rm.bin_counts(dict(zip(gp.iso3, gp.gdp_pc_usd)), GDP_BINS))
num('MAP GDP median', round(gp.gdp_pc_usd.median())); num('MAP GDP below 2000', int((gp.gdp_pc_usd <= 2000).sum()))
num('MAP GDP below 1000', gp[gp.gdp_pc_usd < 1000].sort_values('gdp_pc_usd')[['iso3', 'gdp_pc_usd']].round(0).values.tolist())
num('MAP GDP above 5000', gp[gp.gdp_pc_usd > 5000].sort_values('gdp_pc_usd')[['iso3', 'gdp_pc_usd']].round(0).values.tolist())
num('MAP GDP focus', gp[gp.iso3.isin(FOCUS)][['iso3', 'gdp_pc_usd']].round(0).values.tolist())

# ---------------------------------------------------------------- Map: air freight carried by each country's registered carriers, 2023
print('Map: air freight')
af = rc.wb('IS.AIR.GOOD.MT.K1', rc.AFRICA, start=2023)[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'air_freight_mtkm'})
hub = rm.hub_airports()   # per country: a 'major' Natural Earth airport if any, the one nearest the most populous place
ne_lab = {rm.feat_iso(f['properties']): (f['properties']['LABEL_X'], f['properties']['LABEL_Y'])
          for f in rm.ne()['features'] if f['properties']['ADM0_A3'] != 'SOL'}
af['circle_at'] = [f'{hub.name[i]} ({hub.iata[i]})' if i in hub.index else 'country label point' for i in af.iso3]
at = {i: ((hub.lon[i], hub.lat[i]) if i in hub.index else ne_lab[i]) for i in af.iso3}
af['circle_lon'] = [at[i][0] for i in af.iso3]; af['circle_lat'] = [at[i][1] for i in af.iso3]
apts = rm.points('ne_10m_airports', 4)
rm.africa_circles_map(dict(zip(af.iso3, af.air_freight_mtkm)), 'figs/map-air-freight', at, 'AIR FREIGHT, MILLION TONNE-KM, 2023', [100, 1000, 4000],
                      lambda v: f'{v:,.0f}', 1, None, dots=apts, dot_label='MAJOR AIRPORT', circle_colour='#2F6B57',
                      labels={'ETH': (50, 14, 'left'), 'EGY': (40, 34, 'left'), 'KEN': (50, 1, 'left'), 'ZAF': (40, -33), 'MAR': (-14, 37, 'right'),
                              'NGA': (2, -3, 'right'), 'GHA': (-12, 2)},
                      names={'ZAF': 'South Africa', 'MAR': 'Morocco'}, suffix={'GHA': '  0'}, data=af)
SHEETS['F_map_air_freight'] = af
SHEETS['T_map_airports'] = apts.drop(columns=['natlscale'])
src('Map: air freight', 'Air transport, freight (IS.AIR.GOOD.MT.K1): freight carried by air carriers registered in the country; airports Natural Earth 1:10m (scalerank <= 4)',
    'million tonne-km', '2023', f'{len(af)} African countries with a 2023 value', 'World Bank, World Development Indicators (from ICAO); Natural Earth', wburl('IS.AIR.GOOD.MT.K1'))
tot = af.air_freight_mtkm.sum()
num('MAP AIR countries', len(af)); num('MAP AIR total', round(tot, 1)); num('MAP AIR zero', sorted(af[af.air_freight_mtkm == 0].iso3))
num('MAP AIR missing', sorted(set(rc.AFRICA) - set(af.iso3)))
num('MAP AIR top', [[r.iso3, round(r.air_freight_mtkm, 1), round(100 * r.air_freight_mtkm / tot, 1), r.circle_at] for r in af.nlargest(8, 'air_freight_mtkm').itertuples()])
num('MAP AIR focus', af[af.iso3.isin(FOCUS)][['iso3', 'air_freight_mtkm']].round(1).values.tolist())
num('MAP AIR airports', len(apts))

# ---------------------------------------------------------------- data package
print('Data package')
readme = pd.DataFrame({'README': [
    'RITA White Paper No. 01: The learning economy. Why Africa\'s green industrialisation is a capability problem before it is a resource problem.',
    'Authors: Gideon Ndubuisi and Elvis Korku Avenyo. Research Institute for Transitions in Africa (RITA), December 2026.',
    'This workbook holds the data behind every original chart, stat tile, country fact strip and key-numbers box in the paper.',
    'Sheet "Sources" lists, for each figure, the variable, unit, years, geography, source and URL, and the access date.',
    'Sheets starting with F_ hold the data plotted in a figure; sheets starting with T_ hold supporting tables (fact strips, country splits).',
    'Latest available year: World Bank series are reported for the most recent year with data for each country; the year is given per row.',
    'No values were estimated, interpolated or imputed by RITA. Countries without data are left out of the chart concerned.',
    'Caution: in the UNIDO medium- and high-tech series (NV.MNF.TECH.ZS.UN), several African countries show values unchanged since 2015;',
    'these are flagged in column flat_since_2015 and with an asterisk in the chart, because they are likely carried forward in the source.',
    'Charts are rebuilt with make_figs.py in the paper folder (requires ../shared/ritachart.py).',
    f'Data accessed {ACCESS}. Licence: World Bank data CC BY 4.0; Our World in Data CC BY 4.0.']})
xl = f'data/{SLUG}-data.xlsx'
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    readme.to_excel(w, sheet_name='README', index=False)
    pd.DataFrame(SOURCES).to_excel(w, sheet_name='Sources', index=False)
    for k, v in SHEETS.items():
        v.to_excel(w, sheet_name=k[:31], index=False)
open('figs/numbers.txt', 'w').write('\n'.join(NUMS) + '\n')
print('wrote', xl)
