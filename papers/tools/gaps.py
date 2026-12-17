import sys, re, pdfplumber
# flags pages whose content (text, images, vector) ends well above the body bottom
pdf=pdfplumber.open(sys.argv[1]); thr=float(sys.argv[2]) if len(sys.argv)>2 else 0.72
TOP,BOT=95,770
pages=pdf.pages; out=[]
for i,p in enumerate(pages):
    if i<3: continue
    ys=[w['bottom'] for w in p.extract_words() if TOP<w['top']<785]
    ys+=[o['bottom'] for o in p.images+p.rects+p.curves+p.lines if o['top']>TOP-10 and o['bottom']<785]
    b=max(ys) if ys else TOP
    frac=(b-TOP)/(BOT-TOP)
    if frac<thr:
        nxt=pages[i+1].extract_text() or '' if i+1<len(pages) else ''
        lines=[l for l in nxt.splitlines()[1:4]]
        chap=any((re.match(r'^\d+\.\s+[A-Z]',l) or re.match(r'^CHAPTER \d\d',l)) or l.strip() in ('References','Notes','Credits','Contents') for l in lines)
        out.append(f"p{i+1}:{frac:.2f}{' (chapter end)' if chap else ' MID'}")
print(' '.join(out))
