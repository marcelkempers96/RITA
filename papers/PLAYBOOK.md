# How the RITA white papers and studies are made

This is the playbook behind the seven RITA publications (White Papers 01 to 04, Studies 01 to 03): the house
style, the page design, how the charts, maps and illustrations are made, the writing and citation rules, and the
checks every PDF passes before it goes on ritafrica.org and into Drive. Hand it to anyone (or any AI assistant)
who has to make the next one.

Everything lives in the repository `marcelkempers96/RITA`, folder `papers/`.

---

## 1. The idea in one paragraph

A RITA paper reads like a well-designed policy report, not a journal manuscript. Every chapter opens on a new
page with a short title, a lighter second line, a small story illustration and an "In short" box. The argument is
carried by original charts in a consistent report style, each with a headline that states the finding. Key data
are bold, everything else is calm. Nothing is truncated or hyphenated in a title, no page is left half empty, no
chapter ends with three lines on an otherwise blank page, and every number can be traced to a named public source.

---

## 2. Folder structure

```
papers/
  shared/
    rita-paper.sty        the whole design system (fonts, colours, cover, chapter pages, boxes, charts, citations)
    rita-coverart.tex     the line-art scene on each cover (one per paper)
    rita-icons.tex        chapter-illustration machinery and styles
    icons/<key>.tex       the chapter illustrations for each paper (learning, minerals, energy, builds, scars, twowheel, digital)
    ritachart.py          chart kit: World Bank / Our World in Data fetchers and report-style charts
    ritamap.py            map kit: Africa choropleths, circles, roads, rails, ports, cities
    fonts/                IBM Plex Sans, Mono and Serif (open licence)
  tools/                  build and layout-check scripts (section 9)
  <paper-slug>/
    main.tex              the paper
    refs.bib              references
    make_figs.py          rebuilds every chart from public data
    figs/                 each chart as PDF (for print) + PNG (for the web) + the CSV behind it
    data/                 data package
    meta.json             title, number, kind, programme, slug
    web.md, references.txt  the website version
```

A paper starts with:

```latex
\documentclass[11pt,a4paper]{article}
\usepackage{../shared/rita-paper}
\addbibresource{refs.bib}
\ritasetup{coverart=energy, kind=White Paper, number=03, programme=EN, date=December 2026,
  title={...}, subtitle={...}, authors={the research team at RITA}, slug=..., short={...}}
\begin{document}
\ritacover
\ritaabstract{abstract}{keywords}{JEL codes}
\begin{ritakeymessages} ... \end{ritakeymessages}
\ritaicon{energy-01}
\section{Introduction}
\ritatakeaway{\item ... \item ...}
...
\printbibliography
\end{document}
```

Build: `latexmk -lualatex main.tex` (LuaLaTeX + biber, so the real IBM Plex fonts are used).

---

## 3. Visual identity

**Fonts.** IBM Plex Sans for everything (the same as the website), IBM Plex Mono for small uppercase labels
("CHAPTER 05", "IN SHORT", chart kickers, sources), IBM Plex Serif Italic for interview quotations.

**Page.** A4, 26 mm top and bottom, 27 mm left and right, 11 pt text, line spacing 1.18, no paragraph indent,
a small space between paragraphs, left-aligned headings. Running header: "RITA WHITE PAPER NO. 03" in mono on the
left, the RITA logo on the right. Footer: short title in mono on the left, page number on the right.

**Colour per programme.** Each paper takes the colour of its programme; boxes, rules, numbers and illustrations
follow it automatically.

| Programme | Colour | Papers |
|---|---|---|
| Green industrialisation (IND) | malachite `#1D6B55` | WP01, WP04 |
| Transition minerals (MIN) | laterite `#C2502A` | WP02 |
| Energy and industry (EN) | sun `#E2A93B` | WP03, S01 |
| Innovation, firms and work (INN) | ink `#111110` (S02 uses blue `#4A6C8C`) | S02, S03 |

Derived colours: a dark version for small text and numbers, a pale tint (about 11%) for box backgrounds, and a
"second-part" colour for title decks that is lighter than black but still passes contrast (for sun it is darkened,
because plain yellow on white is unreadable).

---

## 4. The front of the book

1. **Cover**: full-bleed programme colour, logo, "WHITE PAPER 03", the title (28 pt, never hyphenated), the
   subtitle, "Written by the research team at RITA", and a line-art scene drawn in TikZ for that paper
   (`rita-coverart.tex`: thin lines, one filled accent shape, a ground line, a few small dots).
2. **Inside cover**: suggested citation, About RITA, disclaimer, licence.
3. **Credits** page: publication, programme, data and charts, design. The author line appears here once.
4. **Contents** on one page: every entry is a link. Chapter titles bold with their second part lighter; Study 02
   lists chapters only so it fits.
5. **Abstract** page: title, subtitle, abstract (font steps down automatically if it is long), keywords, JEL codes.
6. **Key messages** page: five numbered messages, each a bold headline of a few words, one or two plain
   sentences, two or three bullet facts, and optionally a small visual (donut or pair of bars).

Rule: say "Written by the research team at RITA" on the cover and in the credits only. Repeating it on every
front page reads as padding. Individual researchers are not named as authors; their published work is cited.

---

## 5. Chapter pages

Every `\section` starts on a new page (`\clearpage` is built in) and looks like this:

```
CHAPTER 05                                      [ illustration ]
The data
Deployment rose, the conditions lag
──────────────────────────────────────────────── (programme colour rule)
| IN SHORT                                       (pale tinted box, coloured bar on the left)
| • Deployment is fast but concentrated in South Africa, Egypt and Morocco.
| • ...
```

**Titles are short, with a lighter second part.** Write `\section{The data\ritasub{deployment rose, the
conditions lag}}`. On the chapter page the second part becomes a deck on its own line (first letter capitalised
automatically); in the contents and in subsection headings it follows a colon in the lighter colour. Shorten
titles hard: "Technology by technology: what can realistically be captured" became **Technologies** /
*what Africa can capture*. Literature reviews are "Literature", frameworks "Framework", and the second line says
what is specific.

**Titles are never hyphenated or truncated** (hyphenation is switched off in every title, cover and chart
headline). Numbers in chapter titles and chart headlines are set in the programme's dark colour with
`\ritanum{16}`.

**"In short" box** (`\ritatakeaway`): one to three bullets, one sentence each, larger type than the body. Name
things, do not count them: "concentrated in South Africa, Egypt and Morocco", not "concentrated in three
countries". No bold inside the box. Use only facts from that chapter.

**Chapter illustrations** (`\ritaicon{energy-05}` just before `\section`). Each chapter has its own small scene,
drawn in TikZ in the same style as its cover, that tells the chapter's story rather than showing a generic icon:

- "Barriers: what holds the switch back": three bikes queue at a single charging post under a large clock.
- "The repair economy": a roadside mechanic reaches with a spanner for a padlocked battery he cannot open.
- "Couplings: the income feedback loop": a clock, a coin stack and a spanner chase each other round a loop.
- "Productive scars": two factories under the same power cuts; the one with a generator stays whole, the other
  wears a stitched scar.
- "Policy implications" (WP04): a person crosses a river on five stepping stones, one per policy move.

Drawing rules (`shared/rita-icons.tex`): a 50 x 34 mm box with a ground line; main lines 0.6 pt with round caps
(`sl`), faint details at 45% (`slfaint`), exactly one tinted fill shape (`slacc`), white-filled outlines where
shapes overlap (`slw`), three to six small sky dots, people as simple dignified figures without faces, no text
except at most a tiny number or symbol. Define each scene as
`\expandafter\newcommand\csname rita@sc@<key>-NN\endcsname{...}` (a hyphen cannot appear in a plain command
name). Always render a gallery of all scenes and look at it before using them.

---

## 6. Charts

Charts are made in Python with `shared/ritachart.py` (matplotlib), one `make_figs.py` per paper, so every chart
can be rebuilt from public data. Each chart is saved as PDF (print), PNG (web) and the CSV behind it.

**Chart style** (the "report style"):
- IBM Plex Sans labels, IBM Plex Mono uppercase legends, no grid, light axis, direct value labels on the marks.
- African countries coloured by region (East, Southern, Central, West, North Africa); comparators (Asia, Latin
  America, Europe, World) in their own colours. Key countries in full colour and bold, the rest as pale tints.
- Chart types: horizontal bars, lines with end labels, scatter with labelled points and fit, dumbbells (then vs
  now, A vs B), columns, donuts, small multiples, and maps.

**Chart frame in the PDF** (`\ritachart`): every chart has
1. a mono kicker ("DEPLOYMENT"),
2. a **headline that states the finding** with the number coloured ("Africa's solar generation rose
   elevenfold in nine years and overtook wind in 2023"), never "Figure 3: Solar generation",
3. a standfirst saying what is plotted, units and years, sometimes "How to read this chart" lines,
4. the chart,
5. a note on the measure and a **"Source:"** line naming the dataset,
6. a thin rule.

**Maps** (`shared/ritamap.py`): Lambert equal-area Africa with Natural Earth borders; choropleths with binned
legends and "no data" grey, proportional circles, roads, rail, ports, airports and the largest cities, focus
countries outlined and labelled.

**Placement.** Charts are floats placed next to the paragraph that first refers to them (`[tbp]`, never `[H]`,
which leaves half-empty pages). Float settings in the style let a page hold up to four floats and let text fill
the rest. Full-page charts and tables start at the top of the page.

**Facing spread.** When a chart and a table must be read together (Study 02, Figure 20 and Table 3), the figure
goes on an even page and the table on the next odd page. Check with the page numbers in `main.aux` and move the
float block a paragraph earlier or later until it lands.

---

## 7. Other building blocks

| Macro | What it makes |
|---|---|
| `\begin{ritastats}{4} \ritastat{11×}{solar generation 2015--2024}{text}{colour}` | a row of big-number tiles |
| `\begin{ritasums}[Title]{l r r}{note}` | a sand-coloured "key numbers and the sums behind them" table |
| `\begin{ritafacts} \ritafact{Population}{55.3m}` | a country fact strip |
| `\ritaquote{...}` | an interview quotation in IBM Plex Serif Italic, with curly quotes |
| `\ritaphotostwo`, `\ritaphotosthree`, `\ritaphotoone` | photo rows at a chapter opening, small italic captions, "Photos: RITA, Nairobi, 2026" |
| `\ritadonut`, `\ritapair` | small visuals beside key messages |

Photos go at the start of a chapter, right after the "In short" box (never stranded at the top of a later page),
cropped in advance to a fixed aspect ratio so they are never distorted. Faces and number plates of bystanders are
blurred where needed. A small partner logo (for example TU Delft) may sit in the kicker of a chapter that draws on
that partner's work.

---

## 8. Writing rules

**Voice.** Measured, evidence-forward academic prose for policymakers: each paragraph opens with its claim,
then the evidence, then the consequence. UK spelling. No em-dashes. No throat-clearing openers. Grade every claim
to its evidence ("suggests", "is consistent with"); the evidence is often descriptive, and the paper says so.

**Emphasis.**
- **Bold** the one or two key data points a reader scans for in each paragraph, together with who they belong to:
  "**Namibia (36.6%), Djibouti (35.0%) and Cabo Verde (30.8%)** lead". Also bold a core concept the first time it
  is introduced. Never bold citations, figure references or whole sentences; at most about three bold spans per
  paragraph.
- *Italics* for a term when it is defined or contrasted (*capture*, not *deployment*), local words used as terms
  (*boda boda*, *fundis*, *Jua Kali*), titles of policies and reports (*National Electric Mobility Policy*), and
  occasional stress on one contrasting word.
- Quotations use `\ritaquote` and keep the speaker code, e.g. (C.Elec).

**Citations.** Numbered in order of first use: [1], [3, 4, 5], [2, Section 6.3.1]. Organisations stay as author
and year so readers recognise them: (World Bank, 2026), (IEA, 2021), (CleanTechnica, 2025, 2026). Long names are
shortened with `shortauthor = {{IEA}}` in the .bib. A named author in the sentence reads "Kempers [2] shows".
The bibliography is numbered and uses initials. Implementation: biblatex `numeric-comp` with custom cite
commands in `rita-paper.sty`; an author written `{{...}}` in the .bib (no given name) is treated as an
organisation.

**Sources and checks.**
- Every number in text, boxes and charts traces to a named public source (World Bank WDI and Enterprise Surveys,
  Our World in Data / Ember / Energy Institute, IEA, national statistics, peer-reviewed work).
- Company claims (for example a firm's own fleet numbers) are labelled as claims unless independently confirmed.
- Confidential client material is never used: only publicly sourced values, no client names, no client-branded
  photos. Unpublished manuscripts are not cited.

---

## 9. Layout quality: the checks every PDF passes

The difference between "nice" and "professional" is mostly here. After every change, rebuild and run
`bash papers/tools/buildall.sh` (all papers in parallel), which reports per paper:

| Check | Target | Tool |
|---|---|---|
| LaTeX errors | 0 | `grep -c '^! ' main.log` |
| Overfull boxes (text running into margins) | 0 | `grep -c 'Overfull \\vbox' main.log` |
| Undefined references or citations | 0 | `grep -c undefined main.log` |
| Text touching the footer | 0 pages | `tools/bottom.sh main.pdf` |
| Short spill pages (a chapter ending with a few lines on a new page) | none | `tools/spills.py main.pdf 0.25` |
| Half-empty pages in mid-chapter | none | `tools/gaps.py main.pdf 0.22` |
| Contents on one page | yes | check the page after "SELECT ANY ENTRY" is the abstract |
| Facing spreads where required | even/odd | page numbers in `main.aux` |

How the usual problems are fixed:
- **Half-empty page before a chart**: the chart was pinned with `[H]`; use `[tbp]` and let it float.
- **A chapter spills three to six lines onto a blank page**: trim redundancy in that chapter's last paragraphs
  (cut words, never facts, numbers or citations), because TeX carries the final lines over. Tightening line
  spacing does not work when a whole paragraph moves.
- **A hyphenated or broken title**: hyphenation is off in titles; if a title still breaks badly, shorten it.
- **Photos alone at the top of a page**: move them to the chapter opening, after the "In short" box.
- **Text in the footer zone**: usually a float or a box too tall; shorten or let it float.

Finally, look at the pages. Render contact sheets (`pdftoppm -r 50` and paste pages into one image) and check
every chapter opening, chart page and box by eye, on a phone as well, because that is how most people first see it.

---

## 10. Publishing

1. Rebuild all papers and pass every check in section 9.
2. `python3 papers/tools/integrate.py <slug>` for each paper: copies the PDF to `public/white-papers/<slug>.pdf`
   and updates `src/content/studies/<slug>.json` from `meta.json`, `web.md` and `references.txt`.
3. `npx astro check` (0 errors) and `npm run build`.
4. Commit and push; Cloudflare Workers Builds deploys ritafrica.org automatically. Wait for the "Workers" check
   to report success.
5. Upload the new PDFs to the Drive folder with fixed names ("RITA White Paper 03 - Sun, wind and hydrogen.pdf",
   "RITA Study 02 - Powering Africa's two-wheeler economy.pdf", ...), then move the previous versions to the trash
   so only the latest versions remain.

---

## 11. Working with an AI assistant on this

What worked well:
- Give feedback with phone screenshots and a sentence ("this page is half empty", "titles should never be
  truncated", "name the three countries"). Each piece of feedback became a rule in this playbook.
- Ask for a gallery or contact sheet before anything goes into all seven papers (the illustrations were approved
  this way).
- Let the assistant split work per paper across parallel helpers, with one written brief per task and the
  layout checks as the definition of done.
- Keep the non-negotiables explicit: no confidential client data, no unpublished manuscripts, no individual
  author names, UK spelling, no em-dashes, every number sourced.
