"""Fetch every series used in this paper into data/raw/ (World Bank API). Run once; make_figs.py reads the cache."""
import json, os, sys, time, urllib.request
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'raw'); os.makedirs(RAW, exist_ok=True)
SERIES = [  # (source id or None, indicator, query)
    (None, 'IT.NET.USER.ZS', 'date=2000:2025'),
    (None, 'IT.NET.USER.FE.ZS', 'mrnev=1'),
    (None, 'IT.NET.USER.MA.ZS', 'mrnev=1'),
    (None, 'IT.CEL.SETS.P2', 'mrnev=1'),
    (None, 'IT.NET.BBND.P2', 'mrnev=1'),
    (None, 'FX.OWN.TOTL.ZS', 'date=2011:2025'),
    (None, 'SL.EMP.VULN.ZS', 'date=2000:2025'),
    (14, 'SL.ISV.IFRM.NA.ZS', 'mrnev=1'),
    (86, 'JI.EMP.IFRM.ZS', 'mrnev=1'),
    (86, 'JI.EMP.IFRM.YG.ZS', 'mrnev=1'),
    (None, 'SL.EMP.SELF.ZS', 'mrnev=1'),
    (None, 'SL.UEM.NEET.ZS', 'mrnev=1'),
    (None, 'BX.GSR.CCIS.ZS', 'mrnev=1'),
    (None, 'IC.FRM.CMPU.ZS', 'mrnev=1'),
    (28, 'mobileaccount.t.d', 'mrnev=1'),
    (13, 'IC.FRM.INNOV.T5', 'mrnev=1'),
    (13, 'IC.FRM.INNOV.T6', 'mrnev=1'),
]
def fetch(src, ind, q):
    p = os.path.join(RAW, f'{ind}_{q.replace("=", "-").replace(":", "-")}.json')
    if os.path.exists(p) and os.path.getsize(p) > 400: print('cached', ind); return
    url = f'https://api.worldbank.org/v2/country/all/indicator/{ind}?format=json&per_page=20000&{q}' + (f'&source={src}' if src else '')
    for i in range(5):
        try:
            data = urllib.request.urlopen(url, timeout=300).read(); json.loads(data)
            open(p, 'wb').write(data); print('ok', ind, len(data)); return
        except Exception as e:
            print('retry', ind, e); time.sleep(5 * (i + 1))
    print('FAILED', ind)
only = sys.argv[1:]
for s in SERIES:
    if not only or s[1] in only: fetch(*s)
