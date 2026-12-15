"""Charts and data package for RITA White Paper No. 03,
'Sun, wind and hydrogen: which green energy industries can Africa build?'

Run from this folder:  python3 make_figs.py
Data: Our World in Data energy dataset (Ember and Energy Institute series) and World Bank WDI, via ../shared/ritachart.py.
Outputs: figs/fig-XX-*.pdf|png|csv, data/<slug>-data.xlsx, and a printed summary of the numbers quoted in the text.
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
import ritachart as rc
import pandas as pd
import matplotlib.pyplot as plt
rc.MAXH = 5.3  # shorter tall charts so they share a page with text

SLUG = 'sun-wind-and-hydrogen-africas-green-energy-industries'
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('figs', exist_ok=True); os.makedirs('data', exist_ok=True)
ACCESS = time.strftime('%d %B %Y')
FOCUS = {'ZAF', 'MAR', 'EGY', 'KEN', 'NAM', 'NGA'}
COMP_OWID = {'China': 'CHN', 'India': 'IND', 'Brazil': 'BRA', 'Vietnam': 'VNM', 'World': 'WLD'}
COMP_WB = ['CHN', 'IND', 'BRA', 'VNM', 'WLD']
OWID_URL = 'https://github.com/owid/energy-data'
SHEETS, SOURCES = {}, []
SUMMARY = []

def hbar2(df, value, out, label='country', highlight=(), xmax=None, unit='', fmt='{:.0f}', ref=None):
    """Ranked horizontal bars split into two side-by-side panels (ranks 1..k left, k+1..n right),
    same x scale, so that long country lists stay legible at half height."""
    d = df.dropna(subset=[value]).sort_values(value, ascending=False).copy()
    d['region'] = d['iso3'].map(rc.region); n = len(d); k = (n + 1) // 2
    xm = xmax or d[value].max() * 1.15; hl = set(highlight)
    rowh = 0.135; fig_h = 0.75 + k * rowh
    fig, axes = plt.subplots(1, 2, figsize=(rc.W, fig_h))
    for ax, part in zip(axes, [d.iloc[:k], d.iloc[k:]]):
        m = len(part); y = [k - 1 - i for i in range(m)]
        cols = [rc.REGION_COLOURS[r] if (not hl or i in hl) else rc.tint(rc.REGION_COLOURS[r]) for r, i in zip(part['region'], part['iso3'])]
        ax.barh(y, part[value], color=cols, height=0.72)
        ax.set_yticks(y); ax.set_yticklabels(part[label], fontsize=6.9)
        for t, i in zip(ax.get_yticklabels(), part['iso3']):
            if i in hl: t.set_fontweight('bold')
        for yi, v in zip(y, part[value]):
            ax.text(v + xm * 0.012, yi, fmt.format(v + 1e-9) + unit, va='center', ha='left', fontsize=6.5, color=rc.INK)
        ax.set_xlim(0, xm); ax.set_ylim(-0.6, k - 0.4); ax.spines['left'].set_visible(False)
        ax.tick_params(axis='x', labelsize=6.6)
        if ref:
            ax.axvline(ref[0], color=rc.MUTE, lw=0.7, ls=(0, (3, 2)))
    if ref: axes[0].text(ref[0], k - 0.35, ' ' + ref[1], fontsize=6.4, color=rc.MUTE, va='bottom', family=rc.MONO)
    rc._legend(fig, [r for r in rc.REGION_COLOURS if r in set(d['region'])], y=1.0)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.42 / fig_h), w_pad=1.2)
    rc.save(fig, d, out)

def note(s):
    SUMMARY.append(s); print(s)

def register(fig, title, variable, unit, years, geo, source, url, data):
    SHEETS[fig] = data.reset_index(drop=True)
    SOURCES.append(dict(figure=fig, title=title, variable=variable, unit=unit, years=years, geography=geo,
                        source=source, url=url, accessed=ACCESS))

# ------------------------------------------------------------------ OWID energy
e = rc.owid_energy()
e = e[e.year <= 2024].copy()          # common cut-off: 2024 is the latest year for most African countries
e['iso3'] = e['iso_code'].replace({'OWID_WRL': 'WLD'})
e.loc[e.country.isin(COMP_OWID), 'iso3'] = e.loc[e.country.isin(COMP_OWID), 'country'].map(COMP_OWID)
e['sw_twh'] = e['solar_electricity'] + e['wind_electricity']
e['sw_share'] = e['solar_share_elec'] + e['wind_share_elec']
e['country'] = e['country'].replace({'Democratic Republic of Congo': 'DR Congo', 'Cote d\'Ivoire': 'Côte d\'Ivoire',
                                     'Central African Republic': 'CAR', 'Equatorial Guinea': 'Eq. Guinea', 'Cape Verde': 'Cabo Verde', 'Sao Tome and Principe': 'São Tomé & Príncipe'})
af = e[e.iso3.isin(rc.AFRICA)]

def latest(df, col):
    d = df.dropna(subset=[col]).sort_values('year').groupby('iso3').tail(1)
    return d[['iso3', 'country', 'year', col]]

# Fig 1: Africa's solar and wind generation over time
A = e[e.country == 'Africa'].set_index('year')
ts = pd.concat([
    pd.DataFrame({'year': A.loc[2005:2024].index, 'series': 'Solar', 'iso3': 'SOL', 'twh': A.loc[2005:2024, 'solar_electricity'].values}),
    pd.DataFrame({'year': A.loc[2005:2024].index, 'series': 'Wind', 'iso3': 'WIN', 'twh': A.loc[2005:2024, 'wind_electricity'].values})])
fig, ax = plt.subplots(figsize=(rc.W, 2.7))
cols = {'Solar': rc.REGION_COLOURS['Southern Africa'], 'Wind': rc.REGION_COLOURS['East Africa']}
for s, d in ts.groupby('series'):
    ax.plot(d.year, d.twh, color=cols[s], lw=1.8)
    ax.text(2024.3, d.twh.iloc[-1], f'{s} {d.twh.iloc[-1] + 1e-9:.1f} TWh', color=cols[s], fontsize=7.4, va='center', fontweight='bold')
ax.axvline(2015, color=rc.MUTE, lw=0.6, ls=(0, (3, 2)))
ax.text(2015.2, 37, '2015', fontsize=6.6, color=rc.MUTE, family=rc.MONO, va='top')
ax.set_xlim(2005, 2027.8); ax.set_xticks([2005, 2010, 2015, 2020, 2024]); ax.spines['bottom'].set_bounds(2005, 2024); ax.set_ylim(0, 40); ax.set_ylabel('TWh per year', color=rc.MUTE, fontsize=7.5)
ax.grid(axis='y', color=rc.LINE, lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(); rc.save(fig, ts, 'figs/fig-01-africa-solar-wind-generation')
s15, s24 = A.loc[2015, 'solar_electricity'], A.loc[2024, 'solar_electricity']
w15, w24 = A.loc[2015, 'wind_electricity'], A.loc[2024, 'wind_electricity']
W = e[e.country == 'World'].set_index('year')
note(f'F1 Africa solar 2015 {s15} 2024 {s24} x{s24/s15:.1f}; wind 2015 {w15} 2024 {w24} x{w24/w15:.1f}')
note(f'F1 Africa share of world solar 2024 {100*s24/W.loc[2024,"solar_electricity"]:.2f}%, wind {100*w24/W.loc[2024,"wind_electricity"]:.2f}%')
note(f'F1 Africa solar+wind share of electricity 2015 {A.loc[2015,"solar_share_elec"]+A.loc[2015,"wind_share_elec"]:.2f}% 2024 {A.loc[2024,"solar_share_elec"]+A.loc[2024,"wind_share_elec"]:.2f}%; world 2024 {W.loc[2024,"solar_share_elec"]+W.loc[2024,"wind_share_elec"]:.2f}%')
note(f'F1 Africa fossil share elec 2015 {A.loc[2015,"fossil_share_elec"]:.1f} 2024 {A.loc[2024,"fossil_share_elec"]:.1f}; generation 2015 {A.loc[2015,"electricity_generation"]} 2024 {A.loc[2024,"electricity_generation"]}')
register('fig-01', "Africa's solar and wind electricity generation, 2005-2024", 'solar_electricity, wind_electricity (Africa aggregate)',
         'TWh', '2005-2024', 'Africa (OWID aggregate)', 'Our World in Data energy dataset, based on Ember and Energy Institute', OWID_URL, ts)

# Fig 2: wind + solar share of electricity, latest year
sw = latest(af, 'sw_share')
comp = e[e.country.isin(COMP_OWID) & (e.year == 2024)][['iso3', 'country', 'year', 'sw_share']]
d2 = pd.concat([sw, comp])
hbar2(d2, 'sw_share', 'figs/fig-02-wind-solar-share', highlight=FOCUS | set(COMP_WB), unit='%', fmt='{:.1f}', xmax=42,
        ref=(float(comp[comp.iso3 == 'WLD'].sw_share.iloc[0]), 'WORLD'))
note(f'F2 n_africa={len(sw)} years={sw.year.value_counts().to_dict()}; >10%: {int((sw.sw_share>10).sum())}; <1%: {int((sw.sw_share<1).sum())}; median {sw.sw_share.median():.2f}')
note('F2 top: ' + ', '.join(f'{r.country} {r.sw_share:.1f}' for r in sw.sort_values('sw_share', ascending=False).head(12).itertuples()))
register('fig-02', 'Wind and solar share of electricity generation, latest year', 'solar_share_elec + wind_share_elec', '% of generation',
         'latest year to 2024', f'{len(sw)} African countries + China, India, Brazil, Vietnam, World', 'Our World in Data energy dataset (Ember, Energy Institute)', OWID_URL, d2)

# Map: wind + solar share of electricity, latest year (same data and year rule as Fig 2)
import ritamap as rm
swm = latest(af, 'sw_share')
MAP_BINS = [0, 1, 5, 10, 20, 30, 40]
rm.africa_map(dict(zip(swm.iso3, swm.sw_share)), 'figs/fig-map-wind-solar-share', MAP_BINS, ['#E3F2EC', '#BFE3D3', '#8DCCB3', '#56AE8E', '#2A876A', '#0B5A44'],
              'WIND AND SOLAR, LATEST YEAR (% OF GENERATION)', lambda v: f'{v:.1f}%', 'NO DATA (WESTERN SAHARA)', focus=FOCUS,
              labels={'MAR': (-12, 36, 'right'), 'EGY': (37, 32, 'left'), 'NGA': (2, -3, 'right'), 'KEN': (50, 3), 'NAM': (6, -22, 'right'), 'ZAF': (40, -33)},
              names={'ZAF': 'South Africa', 'MAR': 'Morocco'}, data=swm)
note(f'MAP n={len(swm)} years={swm.year.value_counts().to_dict()} older={swm[swm.year < 2024][["iso3", "year"]].values.tolist()} missing={sorted(set(rc.AFRICA) - set(swm.iso3))}')
note(f'MAP bins {MAP_BINS} counts {rm.bin_counts(dict(zip(swm.iso3, swm.sw_share)), MAP_BINS)}')
note('MAP focus ' + ', '.join(f'{r.iso3} {r.sw_share:.1f}' for r in swm[swm.iso3.isin(FOCUS)].itertuples()))
note('MAP gulf/south ' + ', '.join(f'{r.iso3} {r.sw_share:.1f}' for r in swm[swm.iso3.isin(['CIV', 'GHA', 'TGO', 'BEN', 'NGA', 'CMR', 'GNQ', 'GAB', 'BWA', 'ZWE', 'ZMB', 'MWI', 'MOZ'])].itertuples()))
register('fig-map', 'Map: wind and solar share of electricity generation, latest year', 'solar_share_elec + wind_share_elec; country polygons Natural Earth 1:50m admin-0',
         '% of generation', 'latest year to 2024', f'{len(swm)} African countries (Somaliland drawn with Somalia; Western Sahara no data)',
         'Our World in Data energy dataset (Ember, Energy Institute); Natural Earth', OWID_URL, swm)

# Fig 3: dumbbell 2015 vs 2024 for the 20 African countries with the highest 2024 share
a15 = af[af.year == 2015][['iso3', 'sw_share']].rename(columns={'sw_share': 'y2015'})
a24 = af[af.year == 2024][['iso3', 'country', 'sw_share']].rename(columns={'sw_share': 'y2024'})
d3 = a24.merge(a15, on='iso3').dropna().sort_values('y2024', ascending=False).head(20)
rc.dumbbell(d3, 'y2015', 'y2024', 'figs/fig-03-wind-solar-share-change', a_name='2015', b_name='2024', unit='%', fmt='{:.1f}',
            highlight=FOCUS, a_col='#B9B6AE', b_col=rc.REGION_COLOURS['Southern Africa'], xlabel='Wind and solar share of electricity generation (%)')
note('F3 ' + ', '.join(f'{r.country} {r.y2015:.1f}->{r.y2024:.1f}' for r in d3.itertuples()))
register('fig-03', 'Wind and solar share of electricity, 2015 and 2024', 'solar_share_elec + wind_share_elec', '% of generation', '2015, 2024',
         '20 African countries with the highest 2024 share', 'Our World in Data energy dataset (Ember, Energy Institute)', OWID_URL, d3)

# Fig 4: concentration of Africa's wind and solar generation, 2024
g = af[af.year == 2024][['iso3', 'country', 'sw_twh']].dropna().sort_values('sw_twh', ascending=False)
tot = g.sw_twh.sum()
parts = [(f'{r.country}  {r.sw_twh:.1f} TWh ({100*r.sw_twh/tot:.0f}%)', r.sw_twh) for r in g.head(3).itertuples()]
rest = g.sw_twh.iloc[3:].sum(); parts.append((f'Other {len(g)-3} countries  {rest:.1f} TWh ({100*rest/tot:.0f}%)', rest))
rc.donut(parts, 'figs/fig-04-wind-solar-concentration', centre=f'{tot:.0f} TWh', centre_sub='wind + solar 2024',
         colours=[rc.REGION_COLOURS['Southern Africa'], rc.REGION_COLOURS['North Africa'], '#9C7BB0', '#DCDAD4'], size=2.0)
note(f'F4 total {tot:.2f} TWh, n={len(g)}; top3 {100*g.sw_twh.head(3).sum()/tot:.1f}%; top5 {100*g.sw_twh.head(5).sum()/tot:.1f}%')
register('fig-04', "Concentration of Africa's wind and solar generation, 2024", 'solar_electricity + wind_electricity', 'TWh', '2024',
         f'{len(g)} African countries', 'Our World in Data energy dataset (Ember, Energy Institute)', OWID_URL, g)

# ------------------------------------------------------------------ World Bank WDI
def wbl(ind, comps=True, since=None):
    d = rc.wb(ind, rc.AFRICA + (COMP_WB if comps else []), mrnev=1)
    if since: d = d[d.year >= since]
    return d

WB = 'World Bank, World Development Indicators'
# Fig 5: access to electricity
d5 = wbl('EG.ELC.ACCS.ZS', comps=False)
hbar2(d5, 'value', 'figs/fig-05-electricity-access', highlight=FOCUS, xmax=112, unit='%')
note(f'F5 access n={len(d5)} years={d5.year.value_counts().to_dict()} median {d5.value.median():.1f}; <50%: {int((d5.value<50).sum())}; min {d5.loc[d5.value.idxmin(),"country"]} {d5.value.min():.1f}')
note('F5 focus: ' + ', '.join(f'{r.country} {r.value:.1f}' for r in d5[d5.iso3.isin(FOCUS)].itertuples()))
register('fig-05', 'Access to electricity', 'EG.ELC.ACCS.ZS', '% of population', ', '.join(map(str, sorted(d5.year.unique()))),
         f'{len(d5)} African countries', WB, 'https://data.worldbank.org/indicator/EG.ELC.ACCS.ZS', d5)

# Fig 6: electricity generation per person (OWID)
pc = latest(af, 'per_capita_electricity'); pc = pc[pc.per_capita_electricity > 0]
pcc = e[e.country.isin(COMP_OWID) & (e.year == 2024)][['iso3', 'country', 'year', 'per_capita_electricity']]
d6 = pd.concat([pc, pcc])
hbar2(d6, 'per_capita_electricity', 'figs/fig-06-electricity-per-person', highlight=FOCUS | set(COMP_WB), fmt='{:,.0f}', xmax=8000)
note(f'F6 n_af={len(pc)} median {pc.per_capita_electricity.median():.0f}; <500: {int((pc.per_capita_electricity<500).sum())}; Africa agg 2024 {A.loc[2024,"per_capita_electricity"]:.0f} (2015 {A.loc[2015,"per_capita_electricity"]:.0f}); world {W.loc[2024,"per_capita_electricity"]:.0f}')
note('F6 comps: ' + ', '.join(f'{r.country} {r.per_capita_electricity:.0f}' for r in pcc.itertuples()))
register('fig-06', 'Electricity generation per person, latest year', 'per_capita_electricity', 'kWh per person', 'latest year to 2024',
         f'{len(pc)} African countries + comparators', 'Our World in Data energy dataset (Ember, Energy Institute; population from UN)', OWID_URL, d6)

# Fig 7: share of firms experiencing electrical outages (enterprise surveys since 2015)
d7 = wbl('IC.ELC.OUTG.ZS', comps=False, since=2015)
hbar2(d7, 'value', 'figs/fig-07-firms-facing-outages', highlight=FOCUS, unit='%', fmt='{:.0f}', xmax=110)
note(f'F7 n={len(d7)} years={d7.year.value_counts().sort_index().to_dict()} median {d7.value.median():.1f}; >=75%: {int((d7.value>=75).sum())}; >=50%: {int((d7.value>=50).sum())}; min {d7.loc[d7.value.idxmin(),"country"]} {d7.value.min():.1f}; max {d7.loc[d7.value.idxmax(),"country"]} {d7.value.max():.1f}')
note('F7 focus: ' + ', '.join(f'{r.country} {r.value:.1f} ({r.year})' for r in d7[d7.iso3.isin(FOCUS)].itertuples()))
register('fig-07', 'Firms experiencing electrical outages', 'IC.ELC.OUTG.ZS', '% of firms', 'latest survey 2015 or later',
         f'{len(d7)} African countries', WB + ' (Enterprise Surveys)', 'https://data.worldbank.org/indicator/IC.ELC.OUTG.ZS', d7)

# Fig 8: lending interest rates (latest since 2020)
d8 = wbl('FR.INR.LEND', since=2020)
d8 = d8[d8.iso3 != 'WLD']
hbar2(d8, 'value', 'figs/fig-08-lending-rates', highlight=FOCUS | set(COMP_WB), unit='%', fmt='{:.1f}')
afr8 = d8[d8.iso3.isin(rc.AFRICA)]
note(f'F8 n_af={len(afr8)} years={afr8.year.value_counts().sort_index().to_dict()} median {afr8.value.median():.1f}; >15%: {int((afr8.value>15).sum())}')
note('F8 comps/focus: ' + ', '.join(f'{r.country} {r.value:.1f} ({r.year})' for r in d8[d8.iso3.isin(FOCUS | set(COMP_WB))].itertuples()))
register('fig-08', 'Lending interest rate', 'FR.INR.LEND', '% per year', 'latest year 2020 or later', f'{len(afr8)} African countries + comparators',
         WB + ' (IMF International Financial Statistics)', 'https://data.worldbank.org/indicator/FR.INR.LEND', d8)

# Fig 9: medium- and high-tech share of manufacturing value added
d9 = wbl('NV.MNF.TECH.ZS.UN')
hbar2(d9, 'value', 'figs/fig-09-medium-high-tech-manufacturing', highlight=FOCUS | set(COMP_WB), unit='%', fmt='{:.0f}', xmax=62)
afr9 = d9[d9.iso3.isin(rc.AFRICA)]
note(f'F9 n_af={len(afr9)} years={afr9.year.value_counts().to_dict()} median {afr9.value.median():.1f}; >=30: {int((afr9.value>=30).sum())}')
note('F9 comps/focus/top: ' + ', '.join(f'{r.country} {r.value:.1f}' for r in d9.sort_values('value', ascending=False).head(8).itertuples()) + ' | ' +
     ', '.join(f'{r.country} {r.value:.1f}' for r in d9[d9.iso3.isin(FOCUS | set(COMP_WB))].itertuples()))
register('fig-09', 'Medium- and high-tech share of manufacturing value added', 'NV.MNF.TECH.ZS.UN', '% of manufacturing value added',
         'latest year', f'{len(afr9)} African countries + comparators', WB + ' (UNIDO CIP)', 'https://data.worldbank.org/indicator/NV.MNF.TECH.ZS.UN', d9)

# Fig 10: fertiliser use per hectare
d10 = wbl('AG.CON.FERT.ZS')
hbar2(d10, 'value', 'figs/fig-10-fertiliser-use', highlight=FOCUS | set(COMP_WB), fmt='{:.0f}', xmax=680)
afr10 = d10[d10.iso3.isin(rc.AFRICA)]
note(f'F10 n_af={len(afr10)} years={afr10.year.value_counts().to_dict()} median {afr10.value.median():.1f}; <20: {int((afr10.value<20).sum())}')
note('F10 comps/focus: ' + ', '.join(f'{r.country} {r.value:.1f}' for r in d10[d10.iso3.isin(FOCUS | set(COMP_WB))].itertuples()))
register('fig-10', 'Fertiliser consumption per hectare of arable land', 'AG.CON.FERT.ZS', 'kg per hectare of arable land', 'latest year',
         f'{len(afr10)} African countries + comparators', WB + ' (FAO)', 'https://data.worldbank.org/indicator/AG.CON.FERT.ZS', d10)
fp = rc.wb('AG.CON.FERT.PT.ZS', rc.AFRICA, mrnev=1); fp = fp[fp.year >= 2020]
note('F10b fert consumption % of production (>=2020): ' + ', '.join(f'{r.country} {r.value:.0f} ({r.year})' for r in fp.sort_values('value').itertuples()))
SHEETS['fig-10b'] = fp.reset_index(drop=True)
SOURCES.append(dict(figure='fig-10b (key numbers box)', title='Fertiliser consumption as % of fertiliser production', variable='AG.CON.FERT.PT.ZS',
                    unit='% of production', years='latest year 2020 or later', geography=f'{len(fp)} African countries', source=WB + ' (FAO)',
                    url='https://data.worldbank.org/indicator/AG.CON.FERT.PT.ZS', accessed=ACCESS))

# Fig 11: fuel imports as share of merchandise imports (latest since 2020)
d11 = wbl('TM.VAL.FUEL.ZS.UN', comps=False, since=2020)
hbar2(d11, 'value', 'figs/fig-11-fuel-imports', highlight=FOCUS, unit='%', fmt='{:.0f}', xmax=48)
note(f'F11 n={len(d11)} years={d11.year.value_counts().sort_index().to_dict()} median {d11.value.median():.1f}; >=20: {int((d11.value>=20).sum())}')
note('F11 focus/top: ' + ', '.join(f'{r.country} {r.value:.1f} ({r.year})' for r in d11[d11.iso3.isin(FOCUS)].itertuples()) + ' | top ' +
     ', '.join(f'{r.country} {r.value:.1f}' for r in d11.sort_values('value', ascending=False).head(6).itertuples()))
register('fig-11', 'Fuel imports as a share of merchandise imports', 'TM.VAL.FUEL.ZS.UN', '% of merchandise imports', 'latest year 2020 or later',
         f'{len(d11)} African countries', WB + ' (UN Comtrade via WITS)', 'https://data.worldbank.org/indicator/TM.VAL.FUEL.ZS.UN', d11)

# ------------------------------------------------------------------ fact strips for focus countries
def val(df, iso, col='value'):
    r = df[df.iso3 == iso]
    return (float(r[col].iloc[0]), int(r['year'].iloc[0])) if len(r) else (None, None)
facts = []
for iso in ['ZAF', 'MAR', 'EGY', 'KEN', 'NAM', 'NGA']:
    facts.append(dict(iso3=iso, country=sw[sw.iso3 == iso].country.iloc[0],
                      sw_share=val(sw, iso, 'sw_share'), access=val(d5, iso), kwh_pc=val(pc, iso, 'per_capita_electricity'),
                      outage_firms=val(d7, iso), lending=val(d8, iso), mht=val(d9, iso), fert=val(d10, iso), fuel_imp=val(d11, iso)))
ff = pd.DataFrame(facts); note('FACTS\n' + ff.to_string())
SHEETS['fact-strips'] = ff.astype(str)

# ------------------------------------------------------------------ data package
with pd.ExcelWriter(f'data/{SLUG}-data.xlsx') as xw:
    pd.DataFrame({'README': [
        "RITA White Paper No. 03: Sun, wind and hydrogen: which green energy industries can Africa build? (December 2026)",
        'Authors: Gideon Ndubuisi, Elvis Korku Avenyo and Marcel Kempers. Research Institute for Transitions in Africa (ritafrica.org).',
        'This workbook holds the data behind every chart, stat tile, fact strip and key-numbers box in the paper.',
        'Sheet "Sources" lists each figure with variable, unit, years, geography, source, URL and access date.',
        'One sheet per figure holds the exact values plotted. Values are as published by the source; nothing is estimated or interpolated.',
        'Country coverage differs by indicator; countries without data are left out. "Latest year" means the most recent non-missing year.',
        'OWID energy series are cut at 2024, the latest year available for most African countries at access.',
        'Rebuild: python3 make_figs.py in the paper folder (uses ../shared/ritachart.py).']}).to_excel(xw, sheet_name='README', index=False)
    pd.DataFrame(SOURCES).to_excel(xw, sheet_name='Sources', index=False)
    for k, v in SHEETS.items():
        v.to_excel(xw, sheet_name=k[:31], index=False)
open('figs/summary.txt', 'w').write('\n'.join(SUMMARY))
print('done')
