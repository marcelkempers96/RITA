"""Charts and data package for RITA White Paper No. 04,
'Who builds Africa's green industry? The private sector, finance and the industrial policy compact'.

Run from this folder:  python3 make_figs.py
Outputs: figs/<name>.pdf|png|csv, data/<slug>-data.xlsx, key numbers printed to stdout (used in the text).
All data: World Bank World Development Indicators (incl. Enterprise Surveys indicators), api.worldbank.org.
"""
import sys, os, time
sys.path.insert(0, '../shared')
import ritachart as rc
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

SLUG = 'who-builds-africas-green-industry-private-sector-and-finance'
os.makedirs('figs', exist_ok=True); os.makedirs('data', exist_ok=True)
ASIA = ['CHN', 'VNM', 'THA', 'MYS', 'IND', 'IDN', 'BGD']
FOCUS = ['ZAF', 'NGA', 'KEN', 'GHA', 'ETH', 'MAR']
HL = set(FOCUS) | set(ASIA)
ACCESS = time.strftime('%Y-%m-%d')
SOURCES = []   # rows for the Sources sheet
SHEETS = {}    # sheet name -> DataFrame
NAMES = {'CHN': 'China', 'VNM': 'Vietnam', 'THA': 'Thailand', 'MYS': 'Malaysia', 'IND': 'India', 'IDN': 'Indonesia',
         'BGD': 'Bangladesh', 'SSF': 'Sub-Saharan Africa'}


def latest(ind, since, countries=None):
    """Most recent non-empty value per country, kept only if the year is >= since."""
    d = rc.wb(ind, countries or rc.AFRICA + ASIA, mrnev=1)
    d = d[d.year >= since].copy()
    d['country'] = [NAMES.get(i, c) for i, c in zip(d.iso3, d.country)]
    return d


def series(ind, start, countries):
    d = rc.wb(ind, countries, start=start, end=2025)
    d['country'] = [NAMES.get(i, c) for i, c in zip(d.iso3, d.country)]
    return d


def scat(d, x, y, out, highlight=(), xlabel='', ylabel='', logx=False, diag=False, fit_on=None, offsets=None):
    """Region-coloured scatter (local variant of rc.scatter): plain log tick labels, optional 45-degree line,
    optional dashed fit computed on the subset fit_on (iso3 set)."""
    from matplotlib.ticker import FuncFormatter
    d = d.dropna(subset=[x, y]).copy(); d['region'] = d['iso3'].map(rc.region)
    fig, ax = plt.subplots(figsize=(rc.W, 3.6))
    for reg, s in d.groupby('region'):
        ax.scatter(s[x], s[y], s=22, color=rc.REGION_COLOURS[reg], alpha=0.85, lw=0)
    for _, r in d.iterrows():
        if r['iso3'] in highlight:
            ax.annotate(r['country'], (r[x], r[y]), xytext=(offsets or {}).get(r['iso3'], (4, 2)), textcoords='offset points', fontsize=6.8, fontweight='bold')
    if logx:
        ax.set_xscale('log'); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'))
    if diag:
        lo = 0; hi = max(d[x].max(), d[y].max())
        ax.plot([lo, hi], [lo, hi], color=rc.MUTE, lw=0.8, ls=(0, (3, 2)))
        ax.text(hi, hi, ' savings = investment', fontsize=6.6, color=rc.MUTE, family=rc.MONO, va='bottom', ha='right')
    if fit_on:
        f = d[d.iso3.isin(fit_on)]; xs = np.log10(f[x]) if logx else f[x]; b = np.polyfit(xs, f[y], 1)
        xx = np.linspace(xs.min(), xs.max(), 50); ax.plot(10 ** xx if logx else xx, b[0] * xx + b[1], color=rc.MUTE, lw=0.8, ls=(0, (3, 2)))
    ax.set_xlabel(xlabel, color=rc.MUTE, fontsize=7.5); ax.set_ylabel(ylabel, color=rc.MUTE, fontsize=7.5)
    ax.grid(color=rc.LINE, lw=0.4); ax.set_axisbelow(True)
    rc._legend(fig, [r for r in rc.REGION_COLOURS if r in set(d['region'])], y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); rc.save(fig, d, out)


def src(fig, variable, ind, unit, years, geo):
    SOURCES.append({'figure': fig, 'variable': variable, 'indicator': ind, 'unit': unit, 'years': years,
                    'geography': geo, 'source': f'World Bank, World Development Indicators ({ind})',
                    'url': f'https://data.worldbank.org/indicator/{ind}', 'accessed': ACCESS})


def yrs(d):
    return f"{int(d.year.min())}-{int(d.year.max())}" if d.year.min() != d.year.max() else str(int(d.year.min()))


def stats(d, label):
    a = d[d.iso3.isin(rc.AFRICA)]
    print(f"[{label}] Africa n={len(a)} years {yrs(a)} median={a.value.median():.1f} min={a.value.min():.1f} "
          f"({a.loc[a.value.idxmin(), 'country']}) max={a.value.max():.1f} ({a.loc[a.value.idxmax(), 'country']})")
    for i in FOCUS + ASIA:
        r = d[d.iso3 == i]
        if len(r): print(f"    {i} {r.value.iloc[0]:.1f} ({int(r.year.iloc[0])})")
    return a


# ---------------------------------------------------------------- Fig 1: private credit
d1 = latest('FS.AST.PRVT.GD.ZS', 2018)
a1 = stats(d1, 'private credit % GDP')
rc.hbar(d1, 'value', 'figs/fig-01-private-credit', highlight=HL, unit='%', xmax=d1.value.max() * 1.12,
        ref=(a1.value.median(), f'African median {a1.value.median():.0f}%'))
SHEETS['Fig2 private credit'] = d1; src('Figure 2; stat tile; fact strips', 'Domestic credit to private sector', 'FS.AST.PRVT.GD.ZS', '% of GDP', yrs(d1), f'{len(a1)} African countries + 7 Asian comparators')

# ---------------------------------------------------------------- Map: private credit, latest year (same data and year rule as Fig 1)
import ritamap as rm
cm = d1[d1.iso3.isin(rc.AFRICA)][['iso3', 'country', 'year', 'value']].copy()
MAP_BINS = [0, 10, 15, 20, 30, 50, 100]
rm.africa_map(dict(zip(cm.iso3, cm.value)), 'figs/fig-map-private-credit', MAP_BINS, ['#E1ECF7', '#BFD6EC', '#93BADD', '#6197C9', '#3473AE', '#0E4C86'],
              'PRIVATE CREDIT, LATEST YEAR (% OF GDP)', lambda v: f'{v:.0f}%', 'NO DATA FOR 2018-2025', focus=FOCUS,
              labels={'MAR': (-12, 36, 'right'), 'GHA': (-12, 2), 'NGA': (2, -3, 'right'), 'ETH': (50, 13), 'KEN': (50, 3), 'ZAF': (40, -33)},
              names={'ZAF': 'South Africa', 'MAR': 'Morocco'}, data=cm)
SHEETS['Map private credit'] = cm
src('Map (private credit)', 'Domestic credit to private sector; country polygons Natural Earth 1:50m admin-0', 'FS.AST.PRVT.GD.ZS', '% of GDP', yrs(cm),
    f'{len(cm)} African countries (Somaliland drawn with Somalia; Western Sahara no data)')
print(f"[map credit] n={len(cm)} years={cm.year.value_counts().sort_index().to_dict()} bins {MAP_BINS} counts {rm.bin_counts(dict(zip(cm.iso3, cm.value)), MAP_BINS)} "
      f"missing={sorted(set(rc.AFRICA) - set(cm.iso3))} over50={cm[cm.value > 50].sort_values('value')[['iso3', 'value']].round(1).values.tolist()} "
      f"central={cm[cm.iso3.isin(rc.REGIONS['Central Africa'].split())][['iso3', 'value']].round(1).values.tolist()} focus={cm[cm.iso3.isin(FOCUS)][['iso3', 'value', 'year']].round(1).values.tolist()}")

# ---------------------------------------------------------------- Map: Logistics Performance Index 2023 (WDI dates the 2023 edition 2022)
LAB6 = {'MAR': (-12, 36, 'right'), 'GHA': (-12, 2), 'NGA': (2, -3, 'right'), 'ETH': (50, 13), 'KEN': (50, 3), 'ZAF': (40, -33)}
lp = rc.wb('LP.LPI.OVRL.XQ', rc.AFRICA, start=2022)[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'lpi_overall'})
for comp, ind in [('customs', 'LP.LPI.CUST.XQ'), ('infrastructure', 'LP.LPI.INFR.XQ'), ('logistics_services', 'LP.LPI.LOGS.XQ'), ('timeliness', 'LP.LPI.TIME.XQ')]:
    lp = lp.merge(rc.wb(ind, rc.AFRICA, start=2022)[['iso3', 'value']].rename(columns={'value': comp}), on='iso3', how='left')
lp['edition'] = 'LPI 2023 (dated 2022 in WDI)'
LPI_BINS = [1, 2.2, 2.4, 2.5, 2.7, 3.0, 4.0]   # scores are published to one decimal; classes: <=2.2, 2.3-2.4, 2.5, 2.6-2.7, 2.8-3.0, 3.1+
rm.africa_map(dict(zip(lp.iso3, lp.lpi_overall)), 'figs/fig-map-lpi', LPI_BINS, ['#EDF8E9', '#C7E9C0', '#A1D99B', '#74C476', '#31A354', '#006D2C'],
              'LOGISTICS PERFORMANCE INDEX 2023 (1 = LOW, 5 = HIGH)', lambda v: f'{v:.1f}', 'NOT COVERED IN LPI 2023', focus=FOCUS, labels=LAB6,
              names={'ZAF': 'South Africa', 'MAR': 'Morocco'}, data=lp)
SHEETS['Map LPI 2023'] = lp
src('Map (logistics performance)', 'Logistics Performance Index 2023: overall score and customs, infrastructure, logistics services and timeliness components; country polygons Natural Earth 1:50m admin-0',
    'LP.LPI.OVRL.XQ; LP.LPI.CUST.XQ; LP.LPI.INFR.XQ; LP.LPI.LOGS.XQ; LP.LPI.TIME.XQ', 'score, 1 (low) to 5 (high)', 'LPI 2023 edition (WDI year 2022)', f'{len(lp)} African countries covered')
print(f"[map LPI] n={len(lp)} bins {LPI_BINS} counts {rm.bin_counts(dict(zip(lp.iso3, lp.lpi_overall)), LPI_BINS)} missing={sorted(set(rc.AFRICA) - set(lp.iso3))}")
print('   sorted', lp.sort_values('lpi_overall')[['iso3', 'lpi_overall']].values.tolist())
for c in ['lpi_overall', 'customs', 'infrastructure']:
    print(f'   {c}: min {lp[c].min()} ({lp.loc[lp[c].idxmin(), "iso3"]}) median {lp[c].median()} max {lp[c].max()} ({lp.loc[lp[c].idxmax(), "iso3"]}) n={lp[c].notna().sum()}')
print('   focus', lp[lp.iso3.isin(FOCUS)][['iso3', 'lpi_overall', 'customs', 'infrastructure']].values.tolist(), ' <=2.6:', int((lp.lpi_overall <= 2.6).sum()))

# ---------------------------------------------------------------- Map: Government effectiveness (Worldwide Governance Indicators), 2025
ge = rc.wb('GOV_WGI_GE.EST', rc.AFRICA, start=2025)[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'gov_effectiveness'})
GE_BINS = [-2.5, -1.5, -1.0, -0.5, 0, 0.5, 1.0]
rm.africa_map(dict(zip(ge.iso3, ge.gov_effectiveness)), 'figs/fig-map-gov-effectiveness', GE_BINS, ['#8C510A', '#BF812D', '#DFC27D', '#F6E8C3', '#80CDC1', '#35978F'],
              'GOVERNMENT EFFECTIVENESS, 2025 (WGI ESTIMATE)', lambda v: f'{v:+.2f}', 'NO DATA', focus=FOCUS, labels=LAB6,
              names={'ZAF': 'South Africa', 'MAR': 'Morocco'}, data=ge)
SHEETS['Map government effectiveness'] = ge
SOURCES.append({'figure': 'Map (government effectiveness)', 'variable': 'Government Effectiveness, estimate; country polygons Natural Earth 1:50m admin-0', 'indicator': 'GOV_WGI_GE.EST',
                'unit': 'estimate, approx. -2.5 (weak) to 2.5 (strong)', 'years': '2025', 'geography': f'{len(ge)} African countries',
                'source': 'World Bank, Worldwide Governance Indicators (GOV_WGI_GE.EST), via api.worldbank.org', 'url': 'https://www.worldbank.org/en/publication/worldwide-governance-indicators', 'accessed': ACCESS})
print(f"[map GE] n={len(ge)} years={ge.year.unique()} bins {GE_BINS} counts {rm.bin_counts(dict(zip(ge.iso3, ge.gov_effectiveness)), GE_BINS)} "
      f"above0={ge[ge.gov_effectiveness > 0].sort_values('gov_effectiveness')[['iso3', 'gov_effectiveness']].round(2).values.tolist()} "
      f"below-1.5={ge[ge.gov_effectiveness <= -1.5][['iso3', 'gov_effectiveness']].round(2).values.tolist()} median={ge.gov_effectiveness.median():.2f} "
      f"focus={ge[ge.iso3.isin(FOCUS)][['iso3', 'gov_effectiveness']].round(2).values.tolist()}")

# ---------------------------------------------------------------- Fig 2: private credit over time
d2 = series('FS.AST.PRVT.GD.ZS', 2000, ['SSF', 'ZAF', 'NGA', 'KEN', 'MAR', 'VNM', 'BGD'])
d2 = d2[d2.year <= 2024]
col2 = {'Sub-Saharan Africa': '#111110', 'South Africa': rc.REGION_COLOURS['Southern Africa'], 'Nigeria': rc.REGION_COLOURS['West Africa'],
        'Kenya': rc.REGION_COLOURS['East Africa'], 'Morocco': rc.REGION_COLOURS['North Africa'], 'Vietnam': '#3E5BA9',
        'India': '#7C93C9', 'Bangladesh': '#9DB0DA'}
fig, ax = plt.subplots(figsize=(rc.W, 3.1))
ends = []
for g, s in d2.sort_values('year').groupby('country'):
    c = col2[g]; ax.plot(s.year, s.value, color=c, lw=1.7 if g in ('Vietnam', 'Sub-Saharan Africa') else 1.2)
    ends.append([s.value.iloc[-1], g, c])
ends.sort(); ypos = []
for v, g, c in ends:   # push end labels apart (min gap 6.5 points of the axis)
    yv = max(v, ypos[-1] + 6.5) if ypos else v; ypos.append(yv)
    ax.text(2024.6, yv, f"{g} {v:.0f}%", fontsize=7, va='center', color=c)
ax.set_xlim(2000, 2029.5); ax.set_ylabel('% of GDP', color=rc.MUTE, fontsize=7.5)
ax.grid(axis='y', color=rc.LINE, lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(); rc.save(fig, d2, 'figs/fig-02-private-credit-trend')
for g, s in d2.sort_values('year').groupby('country'):
    s0 = s[s.year == 2005]; print(f"  trend {g}: 2005 {s0.value.iloc[0] if len(s0) else float('nan'):.1f} -> {int(s.year.iloc[-1])} {s.value.iloc[-1]:.1f}")
SHEETS['Fig3 credit trend'] = d2; src('Figure 3', 'Domestic credit to private sector', 'FS.AST.PRVT.GD.ZS', '% of GDP', yrs(d2), 'SSA aggregate, 4 African countries, 3 Asian comparators')

# ---------------------------------------------------------------- Fig 3: lending rate
d3 = latest('FR.INR.LEND', 2018)
a3 = stats(d3, 'lending rate')
rc.hbar(d3, 'value', 'figs/fig-03-lending-rate', highlight=HL, unit='%', fmt='{:.1f}',
        ref=(a3.value.median(), f'African median {a3.value.median():.1f}%'))
SHEETS['Fig4 lending rate'] = d3; src('Figure 4', 'Lending interest rate', 'FR.INR.LEND', '% a year', yrs(d3), f'{len(a3)} African countries + Asian comparators')
d3s = latest('FR.INR.LNDP', 2018); stats(d3s, 'interest rate spread')
d3r = latest('FR.INR.RINR', 2018); stats(d3r, 'real interest rate')
SHEETS['Box spread+real rate'] = pd.concat([d3s, d3r]); src('Key numbers box (finance)', 'Interest rate spread; real interest rate', 'FR.INR.LNDP; FR.INR.RINR', '%', yrs(d3s), 'Africa + Asian comparators')

# ---------------------------------------------------------------- Fig 4: firms with a bank loan
d4 = latest('IC.FRM.BNKL.ZS', 2015)
a4 = stats(d4, 'firms with bank loan')
# (no chart: numbers used in the fact strips and the key-numbers box of Section 5.2)
SHEETS['Box firms bank loan'] = d4; src('Fact strips; key numbers box (firms)', 'Firms with a bank loan or line of credit', 'IC.FRM.BNKL.ZS', '% of firms', yrs(d4), f'{len(a4)} African countries + Asian comparators (Enterprise Surveys)')

# ---------------------------------------------------------------- Fig 5: credit-constrained firms (stacked)
f5 = latest('IC.FRM.CRDC.FL.ZS', 2015)[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'full'})
p5 = latest('IC.FRM.CRDC.PT.ZS', 2015)[['iso3', 'value', 'year']].rename(columns={'value': 'partial', 'year': 'year_p'})
d5 = f5.merge(p5, on='iso3'); d5 = d5[d5.year == d5.year_p].drop(columns='year_p')
d5['total'] = d5.full + d5.partial; d5 = d5.sort_values('total'); d5['region'] = d5.iso3.map(rc.region)
n = len(d5); fig, ax = plt.subplots(figsize=(rc.W, min(rc.MAXH, 0.7 + n * 0.12)))
y = np.arange(n); fs = 6.4
ax.barh(y, d5.full, color='#C2502A', height=0.72, label='FULLY CREDIT-CONSTRAINED')
ax.barh(y, d5.partial, left=d5.full, color='#E8B9A6', height=0.72, label='PARTIALLY CREDIT-CONSTRAINED')
for yi, t in zip(y, d5.total): ax.text(t + 0.6, yi, f'{t:.0f}%', va='center', fontsize=fs)
ax.set_yticks(y); ax.set_yticklabels(d5.country, fontsize=fs + 0.4)
for t, i in zip(ax.get_yticklabels(), d5.iso3):
    if i in HL: t.set_fontweight('bold')
    if i in ASIA: t.set_color('#3E5BA9')
ax.set_ylim(-0.6, n - 0.4); ax.set_xlim(0, d5.total.max() * 1.1); ax.spines['left'].set_visible(False)
fig.legend(loc='upper left', bbox_to_anchor=(0, 1.0), ncol=2, prop={'family': rc.MONO, 'size': 6.6}, borderaxespad=0)
fig.tight_layout(rect=(0, 0, 1, 1 - 0.3 / (0.7 + n * 0.12))); rc.save(fig, d5, 'figs/fig-04-credit-constrained')
a5 = d5[d5.iso3.isin(rc.AFRICA)]
print(f"[credit constrained] Africa n={len(a5)} years {yrs(a5)} median total={a5.total.median():.1f} full={a5.full.median():.1f} partial={a5.partial.median():.1f}; "
      f"max {a5.total.max():.1f} ({a5.loc[a5.total.idxmax(), 'country']}) min {a5.total.min():.1f} ({a5.loc[a5.total.idxmin(), 'country']}); "
      f"n Africa total>=40: {(a5.total >= 40).sum()}")
print('    Asia:', {r.iso3: round(r.total, 1) for r in d5[d5.iso3.isin(ASIA)].itertuples()})
print('    Focus:', {r.iso3: (round(r.full, 1), round(r.partial, 1), int(r.year)) for r in d5[d5.iso3.isin(FOCUS)].itertuples()})
SHEETS['Fig5 credit constrained'] = d5; src('Figure 5', 'Firms fully / partially credit constrained', 'IC.FRM.CRDC.FL.ZS; IC.FRM.CRDC.PT.ZS', '% of firms', yrs(d5), f'{len(a5)} African countries + Asian comparators (Enterprise Surveys)')

# ---------------------------------------------------------------- Fig 6: total vs private GFCF (same year)
tot = series('NE.GDI.FTOT.ZS', 2000, rc.AFRICA + ASIA)
prv = rc.wb('NE.GDI.FPRV.ZS', rc.AFRICA + ASIA, start=2000, end=2025)
m6 = tot[['iso3', 'country', 'year', 'value']].merge(prv[['iso3', 'year', 'value']], on=['iso3', 'year'], suffixes=('_total', '_private'))
m6 = m6[m6.year >= 2018].sort_values('year').groupby('iso3').tail(1)
m6 = m6.rename(columns={'value_total': 'total', 'value_private': 'private'}); m6['public_and_other'] = m6.total - m6.private
rc.dumbbell(m6, 'private', 'total', 'figs/fig-05-investment-private-total', a_name='Private fixed investment', b_name='Total fixed investment',
            a_col='#D9A441', b_col='#2F6B57', unit='%', highlight=HL, xlabel='% of GDP')
a6 = m6[m6.iso3.isin(rc.AFRICA)]
print(f"[GFCF] Africa n={len(a6)} years {yrs(a6)} median total={a6.total.median():.1f} private={a6.private.median():.1f} private share of total median={(a6.private / a6.total).median() * 100:.0f}%")
print('    Asia:', {r.iso3: (round(r.private, 1), round(r.total, 1), int(r.year)) for r in m6[m6.iso3.isin(ASIA)].itertuples()})
print('    Focus:', {r.iso3: (round(r.private, 1), round(r.total, 1), int(r.year)) for r in m6[m6.iso3.isin(FOCUS)].itertuples()})
SHEETS['Fig6 investment'] = m6; src('Figure 6', 'Gross fixed capital formation, total and private sector', 'NE.GDI.FTOT.ZS; NE.GDI.FPRV.ZS', '% of GDP', yrs(m6), f'{len(a6)} African countries + Asian comparators')
tl = latest('NE.GDI.FTOT.ZS', 2018); stats(tl, 'GFCF total latest')

# ---------------------------------------------------------------- Fig 7: savings vs investment
sv = rc.wb('NY.GDS.TOTL.ZS', rc.AFRICA, mrnev=1); gi = rc.wb('NE.GDI.FTOT.ZS', rc.AFRICA, mrnev=1)
d7 = sv[['iso3', 'country', 'year', 'value']].merge(gi[['iso3', 'year', 'value']], on=['iso3', 'year'], suffixes=('_sav', '_inv'))
d7 = d7[d7.year >= 2018].rename(columns={'value_sav': 'savings', 'value_inv': 'investment'})
d7 = d7[d7.savings.between(-60, 80)]
scat(d7, 'savings', 'investment', 'figs/fig-06-savings-investment', highlight={'ZAF', 'GHA', 'KEN', 'MAR', 'AGO', 'COD', 'ZMB', 'LSO', 'SOM'},
     xlabel='Gross domestic savings, % of GDP', ylabel='Gross fixed capital formation, % of GDP', diag=True)
print(f"[savings-investment] n={len(d7)} years {yrs(d7)} n savings<investment={(d7.savings < d7.investment).sum()} median savings={d7.savings.median():.1f} median inv={d7.investment.median():.1f} corr={d7[['savings','investment']].corr().iloc[0,1]:.2f}")
print('    Focus:', {r.iso3: (round(r.savings, 1), round(r.investment, 1), int(r.year)) for r in d7[d7.iso3.isin(FOCUS)].itertuples()})
SHEETS['Fig7 savings-investment'] = d7; src('Figure 7', 'Gross domestic savings; gross fixed capital formation', 'NY.GDS.TOTL.ZS; NE.GDI.FTOT.ZS', '% of GDP', yrs(d7), f'{len(d7)} African countries')

# ---------------------------------------------------------------- Fig 8: FDI then and now
fd = series('BX.KLT.DINV.WD.GD.ZS', 2005, rc.AFRICA)
p1 = fd[fd.year.between(2010, 2014)].groupby(['iso3', 'country']).value.agg(['mean', 'count']).reset_index()
p2 = fd[fd.year.between(2020, 2024)].groupby(['iso3', 'country']).value.agg(['mean', 'count']).reset_index()
d8 = p1.merge(p2, on=['iso3', 'country'], suffixes=('_1014', '_2024'))
d8 = d8[(d8.count_1014 >= 3) & (d8.count_2024 >= 3)].rename(columns={'mean_1014': 'avg_2010_14', 'mean_2024': 'avg_2020_24'})
d8 = d8[(d8.avg_2010_14.abs() < 25) & (d8.avg_2020_24.abs() < 25)]
rc.dumbbell(d8, 'avg_2010_14', 'avg_2020_24', 'figs/fig-07-fdi', a_name='Average 2010-14', b_name='Average 2020-24',
            a_col='#B9B6AE', b_col='#2F6B57', unit='%', fmt='{:.1f}', highlight=set(FOCUS), xlabel='FDI net inflows, % of GDP')
print(f"[FDI] n={len(d8)} median 2010-14={d8.avg_2010_14.median():.2f} median 2020-24={d8.avg_2020_24.median():.2f} n fell={(d8.avg_2020_24 < d8.avg_2010_14).sum()}")
print('    Focus:', {r.iso3: (round(r.avg_2010_14, 1), round(r.avg_2020_24, 1)) for r in d8[d8.iso3.isin(FOCUS)].itertuples()})
dropped = sorted(set(p1.iso3) - set(d8.iso3)); print('    dropped (outliers/missing):', dropped)
SHEETS['Fig8 FDI'] = d8; src('Figure 8', 'Foreign direct investment, net inflows (period averages)', 'BX.KLT.DINV.WD.GD.ZS', '% of GDP', '2010-2014 and 2020-2024', f'{len(d8)} African countries')

# ---------------------------------------------------------------- Fig 9: debt service
d9 = latest('DT.TDS.DECT.EX.ZS', 2020, rc.AFRICA)
a9 = stats(d9, 'debt service % exports')
# (no chart: numbers used in the key-numbers box of Section 5.4)
print(f"    n >= 20%: {(a9.value >= 20).sum()}")
SHEETS['Box debt service'] = d9; src('Key numbers box (external finance)', 'Total external debt service', 'DT.TDS.DECT.EX.ZS', '% of exports of goods, services and primary income', yrs(d9), f'{len(a9)} African countries')

# ---------------------------------------------------------------- Fig 10: firms adopting energy management
d10 = latest('IC.FRM.ENGM.ZS', 2015)
a10 = stats(d10, 'firms energy management')
rc.hbar(d10, 'value', 'figs/fig-08-energy-management', highlight=HL, unit='%', ref=(a10.value.median(), f'African median {a10.value.median():.0f}%'))
co2 = latest('IC.FRM.CO2.ZS', 2015); stats(co2, 'firms monitoring CO2')
SHEETS['Fig9 energy mgmt'] = d10; SHEETS['Box CO2 monitoring'] = co2
src('Figure 9', 'Firms adopting energy management measures to reduce emissions', 'IC.FRM.ENGM.ZS', '% of firms', yrs(d10), f'{len(a10)} African countries + Asian comparators (Enterprise Surveys)')
src('Key numbers box (green firms)', 'Firms monitoring own CO2 emissions', 'IC.FRM.CO2.ZS', '% of firms', yrs(co2), 'Africa + Asian comparators')

# ---------------------------------------------------------------- Fig 11: credit depth and manufacturing
mv = latest('NV.IND.MANF.ZS', 2018)
d11 = d1[['iso3', 'country', 'year', 'value']].rename(columns={'value': 'credit', 'year': 'year_credit'}).merge(
    mv[['iso3', 'year', 'value']].rename(columns={'value': 'mva', 'year': 'year_mva'}), on='iso3')
d11 = d11[d11.credit > 0]
scat(d11, 'credit', 'mva', 'figs/fig-09-credit-manufacturing', highlight=HL, xlabel='Domestic credit to private sector, % of GDP (log scale)',
     ylabel='Manufacturing value added, % of GDP', logx=True, fit_on=set(rc.AFRICA),
     offsets={'VNM': (-36, 4), 'CHN': (-10, 6), 'THA': (4, -9), 'MYS': (-38, -8)})
a11 = d11[d11.iso3.isin(rc.AFRICA)]
print(f"[credit-MVA] n Africa={len(a11)} corr(log credit, mva) Africa={np.corrcoef(np.log10(a11.credit), a11.mva)[0,1]:.2f} all={np.corrcoef(np.log10(d11.credit), d11.mva)[0,1]:.2f}; median MVA Africa {a11.mva.median():.1f}")
print('    Asia MVA:', {r.iso3: round(r.mva, 1) for r in d11[d11.iso3.isin(ASIA)].itertuples()})
SHEETS['Fig10 credit-MVA'] = d11; src('Figure 10', 'Domestic credit to private sector; manufacturing value added', 'FS.AST.PRVT.GD.ZS; NV.IND.MANF.ZS', '% of GDP', f"{yrs(d1)} / {yrs(mv)}", f'{len(a11)} African countries + Asian comparators')

# ---------------------------------------------------------------- fact strip values for focus countries
print('\n[FACT STRIPS]')
for i in FOCUS:
    def g(d, col='value'):
        r = d[d.iso3 == i]; return f"{r[col].iloc[0]:.1f} ({int(r.year.iloc[0])})" if len(r) else 'n/a'
    print(i, 'credit', g(d1), '| lend', g(d3), '| loan firms', g(d4), '| GFCF', g(tl), '| FDI 20-24',
          (f"{d8[d8.iso3 == i].avg_2020_24.iloc[0]:.1f}" if (d8.iso3 == i).any() else 'n/a'), '| MVA', g(mv), '| energy mgmt', g(d10))

# ---------------------------------------------------------------- data package
readme = pd.DataFrame({'README': [
    "RITA White Paper No. 04: Who builds Africa's green industry? The private sector, finance and the industrial policy compact.",
    'Authors: Gideon Ndubuisi and Elvis Korku Avenyo. Research Institute for Transitions in Africa (ritafrica.org), December 2026.',
    'This workbook holds the data behind every chart, stat tile and key-numbers box in the paper.',
    'All series come from the World Bank World Development Indicators (WDI), retrieved through api.worldbank.org; firm-level shares are World Bank Enterprise Surveys indicators published in WDI.',
    'Latest-value charts use the most recent non-empty value per country and drop values older than the cut-off stated in the Sources sheet; the year of each value is given in the data.',
    'No values were estimated, interpolated or imputed. Countries without data are left out.',
    'Regions follow the African Union regional groupings used in RITA charts. Asian comparators: China, Vietnam, Thailand, Malaysia, India, Indonesia, Bangladesh.',
    'Sheet and figure numbers follow the paper: Figure 1 is the framework diagram, so chart file fig-01 is Figure 2, fig-02 is Figure 3, and so on to fig-09 (Figure 10).',
    'Rebuild the charts with make_figs.py in the paper folder.']})
with pd.ExcelWriter(f'data/{SLUG}-data.xlsx') as xw:
    readme.to_excel(xw, sheet_name='README', index=False)
    pd.DataFrame(SOURCES).to_excel(xw, sheet_name='Sources', index=False)
    for k, v in SHEETS.items():
        v.drop(columns=[c for c in ('source', 'url', 'indicator') if c in v.columns]).to_excel(xw, sheet_name=k[:31], index=False)
print('wrote data package')
