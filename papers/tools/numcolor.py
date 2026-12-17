import re,sys,glob
NUM=re.compile(r'(?<![\w\\{$.,-])((?:\\\$)?\d+(?:,\d{3})*(?:\.\d+)?(?:\\%| per cent|\s?\\?\$?\\times\$?)?)(?![\w}])')
def colour(t):
    if '\\ritanum' in t: return t
    out=[];last=0
    # skip math segments
    parts=re.split(r'(\$[^$]*\$)',t)
    res=''
    for p in parts:
        if p.startswith('$') and p.endswith('$') and len(p)>1: res+=p; continue
        def rep(m):
            v=m.group(1)
            if re.fullmatch(r'(19|20)\d\d',v): return v
            return '\\ritanum{'+v+'}'
        res+=NUM.sub(rep,p)
    return res
def group_end(s,k):
    d=0
    while True:
        c=s[k]
        if c=='\\': k+=2; continue
        if c=='{': d+=1
        elif c=='}':
            d-=1
            if d==0: return k
        k+=1
n=0
for f in sys.argv[1:]:
    s=open(f).read(); out=[]; i=0
    pat=re.compile(r'\\ritachart(\[[^\]]*\])?\{|\\(sub)?section\*?\{')
    while True:
        m=pat.search(s,i)
        if not m: out.append(s[i:]); break
        out.append(s[i:m.start()])
        if m.group(0).startswith('\\ritachart'):
            k=m.end()-1; e1=group_end(s,k)  # kicker
            k2=e1+1; e2=group_end(s,k2)
            head=s[k2+1:e2]; new=colour(head); n+=new!=head
            out.append(s[m.start():k2+1]+new+'}'); i=e2+1
        else:
            k=m.end()-1; e=group_end(s,k); t=s[k+1:e]; new=colour(t); n+=new!=t
            out.append(s[m.start():k+1]+new+'}'); i=e+1
    open(f,'w').write(''.join(out))
print('changed',n)
