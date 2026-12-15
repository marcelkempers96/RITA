import json,glob,sys
sys.path.insert(0,'../shared'); import ritachart as rc
import pandas as pd
def load(ind):
    f=glob.glob(f'data/raw/{ind}_*.json')[0]; j=json.load(open(f))
    rows=[dict(iso3=r['countryiso3code'],country=rc.SHORT.get(r['country']['value'],r['country']['value']),year=int(r['date']),value=r['value']) for r in j[1] if r['value'] is not None]
    return pd.DataFrame(rows)
for ind in ['IT.NET.USER.FE.ZS','IT.CEL.SETS.P2','IT.NET.BBND.P2','SL.UEM.NEET.ZS','BX.GSR.CCIS.ZS','IC.FRM.CMPU.ZS','mobileaccount.t.d','IC.FRM.INNOV.T5','IC.FRM.INNOV.T6']:
    d=load(ind); a=d[d.iso3.isin(rc.AFRICA)]
    print(ind,'n=',len(a),'years',a.year.min(),a.year.max(), 'median',round(a.value.median(),1))
    print('  ', a.sort_values('value').iloc[[0,1,-2,-1]][['country','year','value']].values.tolist())
    for c in ['SSF','WLD','ZAF','GHA','KEN','NGA','SEN','RWA']:
        x=d[d.iso3==c]
        if len(x): print('   ',c,x.year.iloc[0],round(x.value.iloc[0],1))
print('=====')
for ind in ['IT.NET.USER.ZS','FX.OWN.TOTL.ZS','SL.EMP.VULN.ZS']:
    d=load(ind); a=d[d.iso3.isin(rc.AFRICA)]
    lat=a.sort_values('year').groupby('iso3').tail(1)
    print(ind,'countries',a.iso3.nunique(),'latest years',lat.year.value_counts().to_dict(),'median latest',round(lat.value.median(),1))
    print('  low/high', lat.sort_values('value').iloc[[0,1,2,-3,-2,-1]][['country','year','value']].values.tolist())
    for c in ['SSF','WLD','ZAF','GHA','KEN','NGA','SEN','RWA','ETH']:
        x=d[d.iso3==c].sort_values('year')
        if len(x): print('   ',c,[(int(y),round(v,1)) for y,v in zip(x.year,x.value) if y in (2000,2005,2010,2011,2014,2015,2017,2020,2021,2022,2023,2024,2025)])
