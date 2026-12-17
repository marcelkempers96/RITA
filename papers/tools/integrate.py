# Copy each finished paper's PDF into public/ and create/update its JSON from web.md, references.txt, meta.json.
import json, os, shutil, sys
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
for slug in sys.argv[1:]:
    src=f'{R}/papers/{slug}'; jf=f'{R}/src/content/studies/{slug}.json'
    m=json.load(open(f'{src}/meta.json'))
    d=json.load(open(jf)) if os.path.exists(jf) else {'status': 'draft'}
    for k in ('title','number','kind','programme','authors','date','basedOn','abstract','keyFindings','keywords'):
        if m.get(k) not in (None, '', []): d[k]=m[k]
    if isinstance(d.get('number'), str): d['number']=int(d['number'])
    os.makedirs(f'{R}/public/white-papers', exist_ok=True)
    shutil.copy(f'{src}/main.pdf', f'{R}/public/white-papers/{slug}.pdf')
    d['pdf']=f'/white-papers/{slug}.pdf'
    d['body']=open(f'{src}/web.md').read().strip()
    d['references']=[l.strip() for l in open(f'{src}/references.txt') if l.strip()]
    d.setdefault('status','draft')
    order=['title','number','kind','programme','authors','date','keywords','abstract','keyFindings','body','references','basedOn','pdf','status']
    d={**{k:d[k] for k in order if k in d}, **{k:v for k,v in d.items() if k not in order}}
    json.dump(d, open(jf,'w'), ensure_ascii=False, indent=2)
    print(slug, d.get('number'), len(d['body'].split()), 'words web,', len(d['references']), 'refs, status', d['status'])
