"""Charts and data package for RITA Study 03, 'Connected but informal'.

Run fetch_data.py first (World Bank API -> data/raw/), then: python3 make_figs.py
Outputs: figs/<name>.pdf/.png/.csv, data/<slug>-data.xlsx, website PNGs in public/white-papers/<slug>/,
and figs/numbers.txt with every number quoted in the text, tiles, fact strips and key-number boxes.
"""
import glob, json, os, shutil, sys, time
import pandas as pd
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import ritachart as rc

SLUG = 'digital-technology-informality-and-jobs-in-africa'
WEB = os.path.join(HERE, '..', '..', 'public', 'white-papers', SLUG)
ACCESS = 'December 2026'
FOCUS = {'ZAF', 'GHA', 'KEN', 'NGA', 'SEN', 'RWA'}
NUM = []  # (label, value) pairs written to figs/numbers.txt


def note(label, value):
    NUM.append((label, value)); print(f'{label}: {value}')


def load(ind, africa=True):
    f = glob.glob(f'data/raw/{ind}_*.json')[0]; j = json.load(open(f))
    rows = [dict(iso3=r['countryiso3code'], country=rc.SHORT.get(r['country']['value'], r['country']['value']),
                 year=int(r['date']), value=float(r['value'])) for r in j[1] if r['value'] is not None and r['countryiso3code']]
    d = pd.DataFrame(rows)
    return d[d.iso3.isin(rc.AFRICA)].copy() if africa else d


def latest(d, since=None):
    if since: d = d[d.year >= since]
    return d.sort_values('year').groupby('iso3').tail(1).reset_index(drop=True)


def yrange(d):
    a, b = int(d.year.min()), int(d.year.max())
    return f'{a}' if a == b else f'{a}–{b}'




# ---------------------------------------------------------------- two-panel versions of the kit's ranked charts
# Long country lists (50+) are split into two side-by-side panels so that a chart fits half a page.
def _panels(n_rows):
    h = max(2.2, 0.7 + n_rows * 0.132)
    return plt.subplots(1, 2, figsize=(rc.W, h))


def hbar2(df, value, out, highlight=(), xmax=None, unit='', fmt='{:.0f}'):
    d = df.dropna(subset=[value]).sort_values(value, ascending=False).reset_index(drop=True)
    d['region'] = d['iso3'].map(rc.region); n = len(d); half = (n + 1) // 2
    fig, axes = _panels(half); hl = set(highlight); xm = xmax or d[value].max() * 1.15
    for ax, part in zip(axes, [d.iloc[:half], d.iloc[half:]]):
        part = part.iloc[::-1]; y = list(range(half - len(part), half))
        cols = [rc.REGION_COLOURS[r] if (not hl or i in hl) else rc.tint(rc.REGION_COLOURS[r]) for r, i in zip(part.region, part.iso3)]
        ax.barh(y, part[value], color=cols, height=0.72)
        ax.set_yticks(y); ax.set_yticklabels(part.country, fontsize=7.0)
        for t, iso in zip(ax.get_yticklabels(), part.iso3):
            if iso in hl: t.set_fontweight('bold')
        for yi, v in zip(y, part[value]): ax.text(v + xm * 0.012, yi, fmt.format(v) + unit, va='center', fontsize=6.6, color=rc.INK)
        ax.set_xlim(0, xm); ax.set_ylim(-0.6, half - 0.4); ax.spines['left'].set_visible(False); ax.tick_params(axis='x', labelsize=6.6)
    rc._legend(fig, [r for r in rc.REGION_COLOURS if r in set(d.region)], y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.3 / fig.get_figheight()), w_pad=1.2); rc.save(fig, d, out)


def dumbbell2(df, a, b, out, a_name='', b_name='', a_col='#C2502A', b_col='#2F6B57', unit='', fmt='{:.0f}', highlight=(), sort_by=None, xlabel=''):
    d = df.dropna(subset=[a, b]).sort_values(sort_by or b, ascending=False).reset_index(drop=True)
    n = len(d); half = (n + 1) // 2; fig, axes = _panels(half); hl = set(highlight)
    xm = d[[a, b]].max().max() * 1.13
    for k, (ax, part) in enumerate(zip(axes, [d.iloc[:half], d.iloc[half:]])):
        part = part.iloc[::-1]; y = list(range(half - len(part), half))
        for yi, (_, r) in zip(y, part.iterrows()): ax.plot([r[a], r[b]], [yi, yi], color='#CFCCC5', lw=1.0, zorder=1)
        ax.scatter(part[a], y, color=a_col, s=12, zorder=2, label=a_name.upper() if k == 0 else None)
        ax.scatter(part[b], y, color=b_col, s=12, zorder=3, label=b_name.upper() if k == 0 else None)
        for yi, (_, r) in zip(y, part.iterrows()):
            ax.text(max(r[a], r[b]) + xm * 0.015, yi, fmt.format(r[b]) + unit, va='center', fontsize=6.4, color=rc.INK)
        ax.set_yticks(y); ax.set_yticklabels(part.country, fontsize=7.0)
        for t, iso in zip(ax.get_yticklabels(), part.iso3):
            if iso in hl: t.set_fontweight('bold')
        ax.set_xlim(0, xm); ax.set_ylim(-0.6, half - 0.4); ax.spines['left'].set_visible(False); ax.tick_params(axis='x', labelsize=6.6)
        ax.set_xlabel(xlabel, color=rc.MUTE, fontsize=6.8)
    fig.legend(loc='upper left', bbox_to_anchor=(0, 1.0), ncol=2, prop={'family': rc.MONO, 'size': 6.6}, handletextpad=0.3, borderaxespad=0)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.3 / fig.get_figheight()), w_pad=1.2); rc.save(fig, d, out)

SOURCES = []  # rows for the Sources sheet
SHEETS = {}
SHEETS_BY_FILE = {}


def register(fig, name, variable, unit, years, geography, source, url, data):
    SOURCES.append(dict(figure=fig, file=name, variable=variable, unit=unit, years=years, geography=geography,
                        source=source, url=url, accessed=ACCESS))
    SHEETS_BY_FILE[name] = data


WDI = 'World Bank, World Development Indicators'

# ---------------------------------------------------------------- 1. internet users, latest
net = load('IT.NET.USER.ZS')
netl = latest(net)
hbar2(netl, 'value', 'figs/f01-internet-users', highlight=FOCUS, xmax=108, unit='%')
note('Internet users: countries', len(netl)); note('Internet users: latest years', yrange(netl))
note('Internet users: median latest', round(netl.value.median(), 1))
note('Internet users: countries below 25%', int((netl.value < 25).sum()))
note('Internet users: countries at or above 50%', int((netl.value >= 50).sum()))
for c in sorted(FOCUS): note(f'Internet users {c}', netl[netl.iso3 == c][['year', 'value']].round(1).values.tolist())
note('Internet users: lowest', netl.nsmallest(3, 'value')[['country', 'year', 'value']].round(1).values.tolist())
note('Internet users: highest', netl.nlargest(3, 'value')[['country', 'year', 'value']].round(1).values.tolist())
register('Figure 2', 'f01-internet-users', 'Individuals using the Internet (IT.NET.USER.ZS)', '% of population', yrange(netl),
         f'{len(netl)} African countries', WDI, 'https://data.worldbank.org/indicator/IT.NET.USER.ZS', netl)

# ---------------------------------------------------------------- 1b. map of internet users, latest (same data as Figure 2)
import ritamap as rm
MAP_BINS = [0, 25, 40, 55, 70, 85, 100]
rm.africa_map(dict(zip(netl.iso3, netl.value)), 'figs/f11-internet-map', MAP_BINS, ['#E6EEF6', '#C3D6EA', '#98BADB', '#6B98C6', '#3F72A8', '#1B4C7E'],
              'INTERNET USERS, LATEST YEAR (% OF POPULATION)', lambda v: f'{v:.0f}%', 'NO DATA (WESTERN SAHARA)', focus=FOCUS,
              labels={'SEN': (-19, 21.5, 'right'), 'GHA': (-12, 0), 'NGA': (2, -5, 'right'), 'KEN': (50, 3), 'RWA': (23, -3.5), 'ZAF': (40, -33)},
              names={'ZAF': 'South Africa'}, data=netl)
note('Map internet: bins ' + str(MAP_BINS), rm.bin_counts(dict(zip(netl.iso3, netl.value)), MAP_BINS))
note('Map internet: below 25%', netl[netl.value < 25].sort_values('value')[['iso3', 'year', 'value']].round(1).values.tolist())
note('Map internet: North Africa', netl[netl.iso3.isin(rc.REGIONS['North Africa'].split())][['iso3', 'value']].round(1).values.tolist())
note('Map internet: missing', sorted(set(rc.AFRICA) - set(netl.iso3)))
register('Figure 3', 'f11-internet-map', 'Individuals using the Internet (IT.NET.USER.ZS); country polygons Natural Earth 1:50m admin-0', '% of population', yrange(netl),
         f'{len(netl)} African countries (Somaliland drawn with Somalia; Western Sahara no data)', WDI + '; Natural Earth', 'https://data.worldbank.org/indicator/IT.NET.USER.ZS', netl)

# ---------------------------------------------------------------- 2. internet users, 2010 vs latest
n10 = net[net.year == 2010][['iso3', 'country', 'value']].rename(columns={'value': 'v2010'})
m = n10.merge(netl[['iso3', 'value', 'year']].rename(columns={'value': 'latest', 'year': 'latest_year'}), on='iso3')
m = m[m.latest_year >= 2020]
m['change'] = m.latest - m.v2010
dumbbell2(m, 'v2010', 'latest', 'figs/f02-internet-change', a_name='2010', b_name='Latest year', unit='%',
          highlight=FOCUS, xlabel='% of population')
note('Internet change: countries', len(m)); note('Internet change: all increased', bool((m.change > 0).all()))
note('Internet change: median 2010', round(m.v2010.median(), 1)); note('Internet change: median latest', round(m.latest.median(), 1))
note('Internet change: largest gains', m.nlargest(4, 'change')[['country', 'v2010', 'latest', 'change']].round(1).values.tolist())
note('Internet change: smallest gains', m.nsmallest(3, 'change')[['country', 'v2010', 'latest', 'change']].round(1).values.tolist())
for c in sorted(FOCUS): note(f'Internet change {c}', m[m.iso3 == c][['v2010', 'latest', 'change']].round(1).values.tolist())
register('Figure 3', 'f02-internet-change', 'Individuals using the Internet (IT.NET.USER.ZS)', '% of population',
         f'2010 and latest year (2020 or later)', f'{len(m)} African countries', WDI,
         'https://data.worldbank.org/indicator/IT.NET.USER.ZS', m)

# ---------------------------------------------------------------- 3. SSA trend: internet users vs vulnerable employment
netall = load('IT.NET.USER.ZS', africa=False); vul_all = load('SL.EMP.VULN.ZS', africa=False)
rows = []
for iso, lab, d in [('SSF', 'Internet users', netall), ('SSF', 'Vulnerable employment', vul_all)]:
    s = d[(d.iso3 == iso) & (d.year >= 2000)].sort_values('year')
    for y, v in zip(s.year, s.value): rows.append(dict(series=lab, iso3='SSF', year=y, value=v))
tr = pd.DataFrame(rows)
fig, ax = plt.subplots(figsize=(rc.W, 2.9))
cols = {'Internet users': '#3E5BA9', 'Vulnerable employment': '#C2502A'}
for g, s in tr.groupby('series'):
    ax.plot(s.year, s.value, color=cols[g], lw=1.8)
    ax.text(s.year.iloc[-1] + 0.4, s.value.iloc[-1], f'{g}\n{s.value.iloc[-1]:.0f}% ({s.year.iloc[-1]})', fontsize=7.2, va='center', color=cols[g])
    v10 = s[s.year == 2010].value.iloc[0]
    ax.scatter([2010], [v10], color=cols[g], s=14, zorder=3)
    ax.annotate(f'{v10:.0f}% in 2010', (2010, v10), xytext=(0, 7 if g == 'Internet users' else -12), textcoords='offset points',
                fontsize=6.8, color=cols[g], ha='center')
ax.set_xlim(2000, 2030.5); ax.set_ylim(0, 100); ax.set_ylabel('% of population (internet) / % of employment', color=rc.MUTE, fontsize=7.2)
ax.grid(axis='y', color=rc.LINE, lw=0.5); ax.set_axisbelow(True); ax.set_xticks(range(2000, 2026, 5))
fig.tight_layout(); rc.save(fig, tr, 'figs/f03-ssa-trend')
si = tr[tr.series == 'Internet users'].set_index('year').value; sv = tr[tr.series == 'Vulnerable employment'].set_index('year').value
note('SSA internet 2000/2010/2015/2020/latest', [round(si.get(y, float('nan')), 1) for y in (2000, 2010, 2015, 2020)] + [int(si.index.max()), round(si.iloc[-1], 1)])
note('SSA vulnerable 2000/2010/latest', [round(sv[2000], 1), round(sv[2010], 1), int(sv.index.max()), round(sv.iloc[-1], 1)])
w = netall[netall.iso3 == 'WLD'].sort_values('year'); note('World internet latest', [int(w.year.iloc[-1]), round(w.value.iloc[-1], 1)])
wv = vul_all[vul_all.iso3 == 'WLD'].sort_values('year'); note('World vulnerable latest', [int(wv.year.iloc[-1]), round(wv.value.iloc[-1], 1)])
register('Figure 4', 'f03-ssa-trend', 'IT.NET.USER.ZS and SL.EMP.VULN.ZS (modelled ILO estimate)', '% of population; % of total employment',
         f'{int(tr.year.min())}–{int(tr.year.max())}', 'Sub-Saharan Africa aggregate (SSF)', WDI,
         'https://data.worldbank.org/indicator/IT.NET.USER.ZS; https://data.worldbank.org/indicator/SL.EMP.VULN.ZS', tr)

# ---------------------------------------------------------------- 4. scatter: internet use vs vulnerable employment, latest
vul = latest(load('SL.EMP.VULN.ZS'))
sc = netl[['iso3', 'country', 'value', 'year']].rename(columns={'value': 'internet', 'year': 'internet_year'}).merge(
    vul[['iso3', 'value', 'year']].rename(columns={'value': 'vulnerable', 'year': 'vulnerable_year'}), on='iso3')
rc.scatter(sc, 'internet', 'vulnerable', 'figs/f04-internet-vulnerable', highlight=FOCUS | {'ETH', 'MAR', 'ZAF'},
           xlabel='Individuals using the internet (% of population), latest year', ylabel='Vulnerable employment (% of total employment)', fit=True)
import numpy as np
r = np.corrcoef(sc.internet, sc.vulnerable)[0, 1]
note('Scatter: countries', len(sc)); note('Scatter: correlation', round(r, 2))
hi = sc[sc.internet >= 50]; note('Scatter: countries with internet >=50%', len(hi))
note('Scatter: of which vulnerable >=50%', hi[hi.vulnerable >= 50][['country', 'internet', 'vulnerable']].round(1).values.tolist())
register('Figure 5', 'f04-internet-vulnerable', 'IT.NET.USER.ZS; SL.EMP.VULN.ZS (modelled ILO estimate)', '% of population; % of total employment',
         f'internet {yrange(sc.rename(columns={"internet_year": "year"}))}; vulnerable {yrange(sc.rename(columns={"vulnerable_year": "year"}))}',
         f'{len(sc)} African countries', WDI, 'https://data.worldbank.org/indicator/SL.EMP.VULN.ZS', sc)

# ---------------------------------------------------------------- 5. informal employment, non-agricultural
inf = latest(load('SL.ISV.IFRM.NA.ZS'))
rc.hbar(inf, 'value', 'figs/f05-informal-employment', highlight=FOCUS, xmax=105, unit='%', height_per=0.2)
note('Informal employment: countries', len(inf)); note('Informal employment: years', yrange(inf))
note('Informal employment: median', round(inf.value.median(), 1)); note('Informal employment: above 75%', int((inf.value > 75).sum()))
note('Informal employment: list', inf.sort_values('value')[['country', 'year', 'value']].round(1).values.tolist())
register('Figure 6', 'f05-informal-employment', 'Informal employment (SL.ISV.IFRM.NA.ZS)', '% of total non-agricultural employment',
         yrange(inf), f'{len(inf)} African countries with data', 'World Bank, Gender Statistics database (ILO-based)',
         'https://databank.worldbank.org/source/gender-statistics', inf)

# ---------------------------------------------------------------- 6. mobile subscriptions vs internet users
mob = latest(load('IT.CEL.SETS.P2'))
mg = mob[['iso3', 'country', 'value', 'year']].rename(columns={'value': 'mobile', 'year': 'mobile_year'}).merge(
    netl[['iso3', 'value', 'year']].rename(columns={'value': 'internet', 'year': 'internet_year'}), on='iso3')
mg['gap'] = mg.mobile - mg.internet
dumbbell2(mg, 'internet', 'mobile', 'figs/f06-mobile-vs-internet', a_name='Internet users per 100 people',
            b_name='Mobile subscriptions per 100 people', a_col='#3E5BA9', b_col='#B9B6AE', highlight=FOCUS, sort_by='mobile',
            xlabel='Per 100 people')
note('Mobile vs internet: countries', len(mg)); note('Mobile subs median', round(mg.mobile.median(), 1))
note('Mobile subs >=100', int((mg.mobile >= 100).sum())); note('Mobile gap median', round(mg.gap.median(), 1))
note('Mobile subs below internet', mg[mg.gap < 0][['country', 'mobile', 'internet']].round(1).values.tolist())
for c in sorted(FOCUS): note(f'Mobile/internet {c}', mg[mg.iso3 == c][['mobile', 'internet']].round(1).values.tolist())
note('Mobile years', yrange(mg.rename(columns={'mobile_year': 'year'})))
bb = latest(load('IT.NET.BBND.P2')); bball = load('IT.NET.BBND.P2', africa=False)
note('Fixed broadband median Africa', round(bb.value.median(), 2)); note('Fixed broadband below 1', int((bb.value < 1).sum()))
note('Fixed broadband n/years', [len(bb), yrange(bb)])
for c in ['SSF', 'WLD']:
    x = bball[bball.iso3 == c].sort_values('year'); note(f'Fixed broadband {c}', [int(x.year.iloc[-1]), round(x.value.iloc[-1], 1)])
mall = load('IT.CEL.SETS.P2', africa=False)
for c in ['SSF', 'WLD']:
    x = mall[mall.iso3 == c].sort_values('year'); note(f'Mobile subs {c}', [int(x.year.iloc[-1]), round(x.value.iloc[-1], 1)])
for c in sorted(FOCUS): note(f'Fixed broadband {c}', bb[bb.iso3 == c][['year', 'value']].round(1).values.tolist())
register('Figure 7', 'f06-mobile-vs-internet', 'IT.CEL.SETS.P2; IT.NET.USER.ZS', 'per 100 people; % of population',
         f'mobile {yrange(mg.rename(columns={"mobile_year": "year"}))}; internet {yrange(netl)}', f'{len(mg)} African countries', WDI,
         'https://data.worldbank.org/indicator/IT.CEL.SETS.P2', mg)

# ---------------------------------------------------------------- 7. account ownership 2011 vs latest; mobile money accounts
acc = load('FX.OWN.TOTL.ZS')
a11 = acc[acc.year == 2011][['iso3', 'country', 'value']].rename(columns={'value': 'v2011'})
accl = latest(acc, since=2021)
am = a11.merge(accl[['iso3', 'value', 'year']].rename(columns={'value': 'latest', 'year': 'latest_year'}), on='iso3')
mm = latest(load('mobileaccount.t.d'), since=2021)
am = am.merge(mm[['iso3', 'value']].rename(columns={'value': 'mobile_money'}), on='iso3', how='left')
rc.dumbbell(am, 'v2011', 'latest', 'figs/f07-account-ownership', a_name='2011', b_name='Latest (2024)', unit='%',
            highlight=FOCUS, xlabel='Adults with an account at a financial institution or mobile money provider (% of ages 15+)')
am['change'] = am.latest - am.v2011
note('Accounts: countries', len(am)); note('Accounts: years latest', yrange(am.rename(columns={'latest_year': 'year'})))
note('Accounts: median 2011/latest', [round(am.v2011.median(), 1), round(am.latest.median(), 1)])
note('Accounts: largest gains', am.nlargest(4, 'change')[['country', 'v2011', 'latest']].round(1).values.tolist())
for c in sorted(FOCUS): note(f'Accounts {c}', am[am.iso3 == c][['v2011', 'latest', 'latest_year', 'mobile_money']].round(1).values.tolist())
note('Mobile money accounts: n/years', [len(mm), yrange(mm)]); note('Mobile money: top', mm.nlargest(5, 'value')[['country', 'year', 'value']].round(1).values.tolist())
note('Mobile money: >=50%', int((mm.value >= 50).sum())); note('Mobile money: median', round(mm.value.median(), 1))
for c in sorted(FOCUS): note(f'Mobile money {c}', mm[mm.iso3 == c][['year', 'value']].round(1).values.tolist())
accall = load('FX.OWN.TOTL.ZS', africa=False)
for c in ['SSF', 'WLD']:
    x = accall[accall.iso3 == c].sort_values('year'); note(f'Accounts {c}', [(int(y), round(v, 1)) for y, v in zip(x.year, x.value)])
register('Figure 8', 'f07-account-ownership', 'FX.OWN.TOTL.ZS (Global Findex); mobileaccount.t.d', '% of population ages 15+',
         '2011 and latest year 2021–2024', f'{len(am)} African countries', f'{WDI}; World Bank Global Findex Database',
         'https://data.worldbank.org/indicator/FX.OWN.TOTL.ZS', am)

# ---------------------------------------------------------------- 8. gender gap in internet use
fe = latest(load('IT.NET.USER.FE.ZS')); ma = latest(load('IT.NET.USER.MA.ZS'))
gg = fe[['iso3', 'country', 'value', 'year']].rename(columns={'value': 'female'}).merge(
    ma[['iso3', 'value', 'year']].rename(columns={'value': 'male', 'year': 'male_year'}), on='iso3')
gg = gg[(gg.year == gg.male_year) & (gg.year >= 2018)].copy(); gg['gap'] = gg.male - gg.female
gg['country'] = gg.country + ' (' + gg.year.astype(str) + ')'
# not charted in the final study (length); data kept for the text statement in Section 4
gg.to_csv('figs/t-gender-gap.csv', index=False)
note('Gender: countries', len(gg)); note('Gender: years', yrange(gg)); note('Gender: men higher in', int((gg.gap > 0).sum()))
note('Gender: median gap', round(gg.gap.median(), 1)); note('Gender: largest gaps', gg.nlargest(4, 'gap')[['country', 'female', 'male', 'gap']].round(1).values.tolist())
note('Gender: smallest/negative', gg.nsmallest(3, 'gap')[['country', 'female', 'male', 'gap']].round(1).values.tolist())
for c in sorted(FOCUS): note(f'Gender {c}', gg[gg.iso3 == c][['country', 'female', 'male']].round(1).values.tolist())
register('Text gender gap', 't-gender-gap', 'IT.NET.USER.FE.ZS; IT.NET.USER.MA.ZS', '% of female / male population', yrange(gg),
         f'{len(gg)} African countries with both series for the same year since 2018', WDI,
         'https://data.worldbank.org/indicator/IT.NET.USER.FE.ZS', gg)

# ---------------------------------------------------------------- 9. firms using email vs having a website (Enterprise Surveys)
web = load('IC.FRM.INNOV.T5'); eml = load('IC.FRM.INNOV.T6')
we = web.merge(eml[['iso3', 'year', 'value']].rename(columns={'value': 'email'}), on=['iso3', 'year']).rename(columns={'value': 'website'})
we = we.sort_values('year').groupby('iso3').tail(1)
we = we[we.year >= 2013].copy(); we['country'] = we.country + ' (' + we.year.astype(str) + ')'
rc.dumbbell(we, 'website', 'email', 'figs/f09-firms-email-website', a_name='Firms with own website', b_name='Firms using email with clients or suppliers',
            a_col='#D9A441', b_col='#3E5BA9', unit='%', highlight=FOCUS, xlabel='% of formal firms (Enterprise Surveys, latest survey year)')
note('ES: countries', len(we)); note('ES: years', yrange(we)); note('ES: median email/website', [round(we.email.median(), 1), round(we.website.median(), 1)])
note('ES: email > website in', int((we.email > we.website).sum())); note('ES: website >=50', int((we.website >= 50).sum()))
note('ES: email lowest', we.nsmallest(3, 'email')[['country', 'email', 'website']].round(1).values.tolist())
note('ES: email highest', we.nlargest(3, 'email')[['country', 'email', 'website']].round(1).values.tolist())
for c in sorted(FOCUS): note(f'ES {c}', we[we.iso3 == c][['country', 'email', 'website']].round(1).values.tolist())
register('Figure 10', 'f09-firms-email-website', 'IC.FRM.INNOV.T6 (email); IC.FRM.INNOV.T5 (website)', '% of firms', yrange(we),
         f'{len(we)} African countries surveyed since 2013', 'World Bank, Enterprise Surveys (API source 13)', 'https://www.enterprisesurveys.org', we)

# ---------------------------------------------------------------- 10. formal firms competing against informal firms
cm = latest(load('IC.FRM.CMPU.ZS'), since=2013)
cm['country'] = cm.country + ' (' + cm.year.astype(str) + ')'
hbar2(cm, 'value', 'figs/f10-informal-competition', highlight=FOCUS, xmax=110, unit='%')
note('Competition: countries', len(cm)); note('Competition: years', yrange(cm)); note('Competition: median', round(cm.value.median(), 1))
note('Competition: >=50%', int((cm.value >= 50).sum())); note('Competition: lowest', cm.nsmallest(3, 'value')[['country', 'value']].round(1).values.tolist())
note('Competition: highest', cm.nlargest(3, 'value')[['country', 'value']].round(1).values.tolist())
for c in sorted(FOCUS): note(f'Competition {c}', cm[cm.iso3 == c][['country', 'value']].round(1).values.tolist())
cmall = load('IC.FRM.CMPU.ZS', africa=False)
for c in ['SSF', 'WLD']:
    x = cmall[cmall.iso3 == c].sort_values('year'); note(f'Competition {c}', [int(x.year.iloc[-1]), round(x.value.iloc[-1], 1)])
register('Figure 11', 'f10-informal-competition', 'Firms competing against unregistered or informal firms (IC.FRM.CMPU.ZS)', '% of firms', yrange(cm),
         f'{len(cm)} African countries surveyed since 2013', f'{WDI} (Enterprise Surveys)', 'https://data.worldbank.org/indicator/IC.FRM.CMPU.ZS', cm)

# ---------------------------------------------------------------- 11. youth NEET
ne = latest(load('SL.UEM.NEET.ZS'), since=2015)
ne.to_csv('figs/t-youth-neet.csv', index=False)
note('NEET: countries', len(ne)); note('NEET: years', yrange(ne)); note('NEET: median', round(ne.value.median(), 1))
note('NEET: >=25%', int((ne.value >= 25).sum()))
for c in sorted(FOCUS): note(f'NEET {c}', ne[ne.iso3 == c][['year', 'value']].round(1).values.tolist())
register('Text and fact strips', 't-youth-neet', 'Youth not in education, employment or training (SL.UEM.NEET.ZS)', '% of youth population', yrange(ne),
         f'{len(ne)} African countries with data since 2015', WDI, 'https://data.worldbank.org/indicator/SL.UEM.NEET.ZS', ne)

# ---------------------------------------------------------------- extra numbers for tiles and strips
ict = latest(load('BX.GSR.CCIS.ZS'), since=2020)
for c in sorted(FOCUS): note(f'ICT service exports {c}', ict[ict.iso3 == c][['year', 'value']].round(1).values.tolist())
vul_l = vul
for c in sorted(FOCUS): note(f'Vulnerable {c}', vul_l[vul_l.iso3 == c][['year', 'value']].round(1).values.tolist())

# figure numbers as they appear in main.tex (Figure 1 is the TikZ framework)
FIGNO = {'f01-internet-users': 2, 'f11-internet-map': 3, 'f02-internet-change': 4, 'f06-mobile-vs-internet': 5, 'f07-account-ownership': 6,
         'f03-ssa-trend': 7, 'f04-internet-vulnerable': 8, 'f05-informal-employment': 9,
         'f09-firms-email-website': 10, 'f10-informal-competition': 11}
# website file numbers are kept as first published (the map, added later, is fig-11), so existing web files are not renamed
WEBNO = {'f01-internet-users': 2, 'f02-internet-change': 3, 'f06-mobile-vs-internet': 4, 'f07-account-ownership': 5,
         'f03-ssa-trend': 6, 'f04-internet-vulnerable': 7, 'f05-informal-employment': 8,
         'f09-firms-email-website': 9, 'f10-informal-competition': 10, 'f11-internet-map': 11}
for s in SOURCES:
    if s['file'] in FIGNO: s['figure'] = f"Figure {FIGNO[s['file']]}"
SHEETS = {s['figure']: SHEETS_BY_FILE[s['file']] for s in SOURCES}
open('figs/numbers.txt', 'w').write('\n'.join(f'{a}: {b}' for a, b in NUM) + '\n')

# ---------------------------------------------------------------- data package
os.makedirs('data', exist_ok=True)
readme = pd.DataFrame({'README': [
    'Data package for RITA Study No. 03: Connected but informal. Digital technology, firm capabilities and jobs in Africa (Avenyo, Ndubuisi and Kempers, 2026).',
    'One sheet per chart with the exact data plotted; the Sources sheet lists variable, unit, years, geography, source, URL and access date.',
    'All series were downloaded from the World Bank API (api.worldbank.org) in December 2026 by fetch_data.py and charted by make_figs.py.',
    'Latest available year differs by country; the year is given in each row. Countries without data are omitted, never imputed.',
    'Vulnerable employment is a modelled ILO estimate; Enterprise Survey indicators refer to formal firms with five or more employees.']})
with pd.ExcelWriter(f'data/{SLUG}-data.xlsx') as xw:
    readme.to_excel(xw, sheet_name='README', index=False)
    pd.DataFrame(SOURCES).to_excel(xw, sheet_name='Sources', index=False)
    for fig, d in sorted(SHEETS.items(), key=lambda kv: (not kv[0].startswith('Figure'), int(kv[0].split()[-1]) if kv[0].startswith('Figure') else 0)):
        d.to_excel(xw, sheet_name=fig.replace('Figure ', 'Fig ')[:31], index=False)

# ---------------------------------------------------------------- website copies
os.makedirs(WEB, exist_ok=True)
for s in SOURCES:
    if not s['figure'].startswith('Figure'): continue
    n = WEBNO.get(s['file'], s['figure'].split()[-1]); base = s['file'].split('-', 1)[1]
    shutil.copy(f"figs/{s['file']}.png", os.path.join(WEB, f'fig-{int(n):02d}-{base}.png'))
print('done')
