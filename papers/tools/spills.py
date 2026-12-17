# list short chapter-end spill pages: page frac < T and next page starts a chapter; print chapter number owning the spill
import pdfplumber,re,sys,os
T=float(sys.argv[2]) if len(sys.argv)>2 else 0.2
pdf=pdfplumber.open(sys.argv[1]); out=[]
txt=[(p.extract_text() or '') for p in pdf.pages]
import subprocess
g=subprocess.run(['python3',os.path.join(os.path.dirname(os.path.abspath(__file__)),'gaps.py'),sys.argv[1],str(T)],capture_output=True,text=True).stdout.split()
for item in g:
    m=re.match(r'p(\d+):([\d.]+)',item)
    if not m: continue
    pg=int(m.group(1))
    if pg>=len(txt): continue
    nxt=txt[pg]  # next page (0-based index pg)
    if not re.search(r'^CHAPTER \d\d',nxt,re.M): continue
    # owning chapter: last CHAPTER marker at or before this page
    ch=None
    for i in range(pg-1,-1,-1):
        mm=re.search(r'^CHAPTER (\d\d)',txt[i],re.M)
        if mm: ch=int(mm.group(1)); break
    out.append(f'{pg}:{m.group(2)}:ch{ch}')
print(' '.join(out))
