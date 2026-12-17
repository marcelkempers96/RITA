# RITA white papers and studies (LaTeX sources)

Each folder is one paper: `main.tex`, `refs.bib`, `figs/` (charts as PDF + PNG + the CSV behind each), `data/` (data package),
`web.md` (website text), `references.txt`, `meta.json`.

Build a paper (needs TeX Live with LuaLaTeX and biber):

    cd papers/<slug> && latexmk -lualatex main.tex

Charts: `python3 make_figs.py` in the paper folder, using `shared/ritachart.py` (World Bank WDI and Our World in Data
fetchers, RITA report-style charts). Fonts: IBM Plex (SIL Open Font Licence), bundled in `shared/fonts/`.
The finished PDF is copied to `public/white-papers/<slug>.pdf` and the paper's JSON in `src/content/studies/` is updated
from `web.md`, `references.txt` and `meta.json`.

How the papers are designed, written and checked: see `PLAYBOOK.md`. Build and layout checks: `bash papers/tools/buildall.sh`.
