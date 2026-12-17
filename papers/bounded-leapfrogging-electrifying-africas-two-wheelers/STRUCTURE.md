# RITA Study 02: Powering Africa's two-wheeler economy
## Structure guide for reworking

*Electric motorcycles, informal work and the green mobility transition: evidence from Kenya*

This document describes the whole study: its argument, its page structure, every chapter, figure, table, photo and box, where each comes from in the source files, and the rules that keep the layout clean. Use it alongside the PDF (79 pages, December 2026 draft) to rework the study without breaking it.

| | |
|---|---|
| Series | RITA Study No. 02 (studies run S01 to S03, white papers WP01 to WP04) |
| Programme | Innovation (INN); theme colour slate blue `#4A6C8C` |
| Status | Draft, December 2026 |
| Length | 79 pages: 6 front pages, 14 chapters (pp. 7 to 68), notes, references and back matter |
| Credit | "Written by the research team at RITA"; cited as RITA Research Team (2026). Individual authors are not named as authors |
| Web | ritafrica.org/research/white-papers/review/bounded-leapfrogging-electrifying-africas-two-wheelers/ ; PDF at /white-papers/bounded-leapfrogging-electrifying-africas-two-wheelers.pdf |
| Evidence | 23 semi-structured interviews in Nairobi (five weeks, early 2026), 330 coded extracts, documents and field observation, plus public data for 54 African countries |

---

## 1. The argument in one page

**Question.** Which mechanisms keep Kenya's petrol boda boda system in place, and which of them can a single electric-motorcycle firm move?

**Puzzle.** Electric motorcycles are cheaper to run (about $0.84 against $4.40 per 100 km in Kenya) and riders who switch would not go back, yet most of Kenya's 1.8 million riders still ride petrol.

**Key distinction (chapter 5).** A *constraint* is a barrier that investment removes. *Lock-in* is a barrier whose effects loop back through another domain and reproduce the incumbent's advantage, and that the affected actor cannot break alone.

**Framework (chapter 6).** Four layers:
1. *Domains*: technological, economic, social, individual, institutional and epistemic. They locate the petrol system's advantage.
2. *Couplings*: links between domains. They show which barriers reinforce each other.
3. *Hardness*: whether niche action can move a barrier (soft) or not (hard).
4. *Navigation moves*: what a firm does. It can **bypass**, **repurpose** or **weaken** the incumbent system.

**Findings.**
- There are 21 barriers in six domains. Charging scarcity ranks first: it has the maximum salience of 10/10 and is the only barrier raised by all six stakeholder groups.
- The binding coupling runs through the rider's daily income, forming an **income feedback loop**. Battery waits cost 9 to 12 hours a week, so earnings fall while instalments of KES 530 to 850 a day stay due. Arrears then delay repairs, which keeps the motorcycle off the road.
- Repair is a separate front. Mechanics are willing to work on electric motorcycles but are excluded from electric knowledge (chapter 9).
- The case firm uses 16 strategies: six bypass, five repurpose and five weaken moves. They work best where the move matches the hardness of the barrier.
- Spiro (chapter 12) shows what scale achieves across borders, and what it leaves in place.

**Conclusion.** The pathway is **bounded leapfrogging**: Kenya leaps where barriers are soft (mobile-money finance, peer learning) and must build where they are hard (charging density, downtime-protected finance, mechanic training, institutions).

**Five key messages** (front matter, also in `meta.json` as keyFindings):

| # | Message | Proof points |
|---|---|---|
| 1 | Charging is the anchor barrier | 10/10 salience across all six groups; 9 to 12 working hours lost a week; KES 1,000 to 2,000 per long wait |
| 2 | Daily income locks the barriers together | Repayments of KES 530 to 850 a day; 13 of 30 links between domains are strong |
| 3 | Electric pays to run but costs more to buy | Energy for 80 to 100 km costs KES 80 electric against KES 525 petrol; purchase price is 2.7 times higher; 66% of financed riders earn more |
| 4 | Firm strategies work when matched to the barrier | 16 strategies; strong ratings cluster on mobile-money finance and soft barriers |
| 5 | Leap where soft, build where hard | Electric share of new registrations was 7.1% in 2024 and 15.3% in 2025; the national target is 30% by 2027 |

---

## 2. Files

All paths are relative to `papers/bounded-leapfrogging-electrifying-africas-two-wheelers/` in the RITA repository.

| File | What it is |
|---|---|
| `main.tex` | The whole text (about 930 lines): setup, front matter, the 14 chapters, figures, tables and boxes |
| `refs.bib` | 120 references. biblatex numeric, so citations print as [1]; corporate authors such as the World Bank and IEA print as (World Bank, 2026) |
| `make_figs.py` | Regenerates every data chart in `figs/` (PDF for print, PNG for the web, CSV with the plotted data) |
| `data/...-data.xlsx` | One workbook with the data behind all charts |
| `figs/` | 22 charts (`fig-*.pdf/png/csv`), 11 photos (`photo-*.jpg`), `logo-tudelft.png` and `numbers.*` |
| `meta.json` | Title, subtitle, abstract, the five key findings and the keywords, used by the website |
| `web.md` | Web summary shown on the review page |
| `references.txt` | Plain-text reference list for the website |
| `../shared/rita-paper.sty` | House style shared by all seven papers: cover, fonts, chapter openers, boxes, chart frame, colours |
| `../shared/icons/twowheel.tex` | The 14 chapter-opener illustrations for this study (TikZ line art) |
| `../PLAYBOOK.md` | The full design, chart and writing rulebook for all RITA papers |
| `../tools/` | Build and layout-check scripts (`buildall.sh`, `spills.py`, `gaps.py`, `bottom.sh`, `integrate.py`) |

---

## 3. Page plan

| Pages | Content | Source in `main.tex` |
|---|---|---|
| 1 | Cover: title, subtitle, line-art cover drawing (`coverart=twowheel`), "Written by the research team at RITA" | `\ritasetup{...}` (lines 1 to 25) |
| 2 | Inside cover: how to cite, licence | generated from `\ritasetup` |
| 3 | Contents: clickable, chapter titles with a lighter second part | automatic; `tocdepth` 1 |
| 4 | Abstract and keywords | `\ritaabstract` |
| 5 to 6 | Key messages: five cards, each with a headline, a sentence and two or three proof points; cards 3 and 5 carry a number pair | `ritakeymessages` (lines 30 to 48) |
| 7 to 68 | Chapters 1 to 14 (outline below) | `\section` ... |
| after 68 | Notes on data, credits ("Written by" row), references, back cover | end of `main.tex` and the style file |

**How every chapter opens.** Each chapter starts on a new page with:
- a mono kicker ("CHAPTER 08");
- a two-part title, where the second part (after `\ritasub{}`) is set in a lighter shade of the theme colour;
- a 52 mm line illustration on the right, chosen by the `\ritaicon{twowheel-NN}` line just before the `\section`;
- a rule.

Most chapters then show an **"In short"** box: one to three bullets in a larger font, plain text with no bold, naming things rather than counting them. Chapters 1 and 14 have no box.

**How every chart is framed.** `\ritachart[placement]{short title}{headline}{how to read}{file}{note}{source}{label}`
- The headline is a full sentence stating the finding. Numbers in it are coloured with `\ritanum{}`.
- Under the chart come a "how to read" line, a note on data quirks, and the source.

---

## 4. Chapter-by-chapter outline

Page numbers are those of the December 2026 build. Figure and table numbers follow the PDF. "In short" bullets are separated by " / ".


### Chapter 1. Introduction: a viable technology that has not yet won (starts p. 7)
- Opener illustration `twowheel-01`: an electric motorcycle parked beside petrol motorcycles
- Photo pair (ch1): Nairobi rooftops; an electric bus assembled in Kenya.
- Row of four stat tiles
- Figure 1 (p. 8), `fig:kenyareg`, *Kenya: electric motorcycle registrations*: **Electric motorcycles went from 366 to 25,277 new registrations a year between 2022 and 2025**. File `figs/fig-kenya-registrations`. Source: Kenya National Bureau of Statistics (KNBS) Economic Survey 2025, Kenya Revenue Authority (KRA) and CleanTechnica (2026), as compiled in (MSc thesis, TU Delft 2026), Sections 4.1.2, 4.3.2 and 4.4.1; data 2021 to 2025.

### Chapter 2. Africa's two-wheelers: the continental picture (starts p. 9)
- Opener illustration `twowheel-02`: a power line that stops at one lit house
- In short: Kenya raised electricity access from 19 to 77 per cent between 2010 and 2024, yet 14 African countries, among them Chad, Niger and Malawi, remain below 50 per cent. / Rural access trails urban access by a median of 41 percentage points, so grid-based charging is largely confined to towns. / Ethiopia, Uganda and Kenya generate more than 90 per cent of their power from renewables; Kenya pairs this with 98 per cent urban access.
- **2.1 Electricity access: rising, but unevenly**
- Figure 2 (p. 11), `fig:access`, *Electricity access, 2010 and 2024*: **Rwanda and Kenya made Africa's two largest gains in electricity access between 2010 and 2024**. File `figs/fig-access-2010-2024`. Source: World Bank, World Development Indicators, EG.ELC.ACCS.ZS and SP.POP.TOTL, including the Sub-Saharan Africa and World aggregates (World Bank 2026); 2010 and 2024.
- Figure 3 (p. 12), `fig:urbanrural`, *Urban and rural access*: **In 20 of 51 African countries at least 90 per cent of city dwellers have electricity; rural access trails by a median of 41 percentage points**. File `figs/fig-urban-rural-access`. Source: World Bank, World Development Indicators, EG.ELC.ACCS.UR.ZS and EG.ELC.ACCS.RU.ZS, including the Sub-Saharan Africa and World aggregates (World Bank 2026); United Nations Sustainable Development Goal target 7.1; 2024.
- Figure 4 (p. 17), `fig:gdpaccess`, *Income and access*: **Access rises with income, but Rwanda and Kenya sit 18 and 11 percentage points above the line**. File `figs/fig-gdp-access`. Source: World Bank, World Development Indicators, NY.GDP.PCAP.KD and EG.ELC.ACCS.ZS (World Bank 2026); 2024.
- Key-numbers box (sand-coloured table with the exact values behind the charts above)
- **2.2 Clean power for charging**
- Figure 5 (p. 18), `fig:mapaccess`, *Map: electricity access, 2024*: **North Africa, South Africa and several island states have near-universal access; seven countries in a belt from Niger and Chad to Malawi remain below 25 per cent**. File `figs/fig-map-access`. Source: World Bank, World Development Indicators, EG.ELC.ACCS.ZS (World Bank 2026); country boundaries from Natural Earth, 1:50m (Natural Earth 2026); 2024.
- Figure 6 (p. 19), `fig:maprenew`, *Map: renewable electricity, 2024*: **Hydro and geothermal make grids in East and Central Africa among the continent's cleanest; much of North Africa and the Sahel generates less than a tenth of its power from renewables**. File `figs/fig-map-renewables`. Source: Our World in Data energy dataset, based on Ember and the Energy Institute (Our World in Data 2026); country boundaries from Natural Earth, 1:50m (Natural Earth 2026); 2024.
- Figure 7 (p. 20), `fig:renew`, *Clean power for charging*: **Ethiopia, Uganda and Kenya generate more than 90 per cent of their electricity from renewables; Africa as a whole generates 25 per cent**. File `figs/fig-renewable-electricity`. Source: Our World in Data energy dataset, based on Ember and the Energy Institute (Our World in Data 2026); latest year 2024.
- Figure 8 (p. 21), `fig:mix`, *Electricity mix of the focus countries*: **Kenya's grid runs on geothermal, hydro and wind; its electricity emits 85 grams of CO2 per kWh, against 544 grams for Africa as a whole**. File `figs/fig-electricity-mix`. Source: Our World in Data energy dataset, based on Ember and the Energy Institute (Our World in Data 2026); data for 2024.
- Key-numbers box (sand-coloured table with the exact values behind the charts above)
- **2.3 Roads and cities: where riders work**
- Figure 9 (p. 22), `fig:maproads`, *Map: roads and electricity access*: **A quarter of the principal roads in the Natural Earth layer run through the 14 African countries where fewer than half the people have electricity**. File `figs/fig-map-roads-access`. Source: Natural Earth, 1:10m roads and 1:50m countries, version 5 (Natural Earth 2026); World Bank, World Development Indicators, EG.ELC.ACCS.ZS (World Bank 2026); access 2024.
- Figure 10 (p. 23), `fig:maproadsea`, *Map: East Africa's roads and rural access*: **East Africa's main roads join cities where 78 to 98 per cent of people have electricity; in the same five countries 34 to 67 per cent of rural people do**. File `figs/fig-map-roads-east-africa`. Source: Natural Earth, 1:10m roads, populated places and ports, and 1:50m countries, version 5 (Natural Earth 2026); World Bank, World Development Indicators, EG.ELC.ACCS.RU.ZS and EG.ELC.ACCS.UR.ZS (World Bank 2026); access 2024.
- Figure 11 (p. 24), `fig:urbangrowth`, *Urban growth*: **Rwanda, Tanzania, Uganda and Ethiopia have some of Africa's fastest-growing urban populations, at 4.6 to 5.6 per cent a year**. File `figs/fig-urban-growth`. Source: World Bank, World Development Indicators, SP.URB.TOTL.IN.ZS and SP.URB.GROW, based on the UN World Urbanization Prospects (World Bank 2026); 2000 and 2025.
- **2.4 Running costs, power supply and sales**
- Figure 12 (p. 25), `fig:mktenergy`, *Running costs across markets*: **In 21 African markets, electricity for 100 kilometres costs between 6 and 33 per cent of the petrol; Kenya's saving of $3.56 is the third largest**. File `figs/fig-mkt-energy-cost`. Source: GlobalPetrolPrices.com, gasoline retail prices and business electricity prices (GlobalPetrolPrices.com 2026); Kenya: petrol USD 1.736 a litre (9 November 2026), electricity USD 0.168 per kWh (1 March 2026).
- Key-numbers box (sand-coloured table with the exact values behind the charts above)
- Figure 13 (p. 26), `fig:mktpower`, *Power for charging*: **Kenya is one of only two African markets, with Cameroon, where at least 70 per cent of people have electricity and at least 70 per cent of it is renewable**. File `figs/fig-mkt-readiness`. Source: World Bank, World Development Indicators, EG.ELC.ACCS.ZS (World Bank 2026); Our World in Data energy dataset, based on Ember and the Energy Institute (Our World in Data 2026).
- Figure 14 (p. 27), `fig:mktoutages`, *Reliability of supply*: **Firms in Kenya reported about four power cuts a month in 2018, against 33 in Nigeria and 28 in Benin**. File `figs/fig-mkt-outages`. Source: World Bank Enterprise Surveys (World Bank 2022); surveys 2013 to 2020.
- Figure 15 (p. 28), `fig:mktshare`, *Electric share of sales*: **One in seven new motorcycles in Kenya was electric in 2025; only Uganda, at about one in five, reports a higher share**. File `figs/fig-mkt-share`. Source: As for Figure 16; Rwanda (MarqStats 2026); data 2024 and 2025.
- Figure 16 (p. 29), `fig:mktoutlook`, *Electric two-wheeler sales, published and illustrative*: **Kenya and Uganda already sell 25,000 to 30,000 electric two-wheelers a year; on the base S-curve Kenya would reach about 91,000 in 2030**. File `figs/fig-mkt-outlook`. Source: Kenya: EMAK, KNBS and NTSA via CleanTechnica (Remeredzai 2024; CleanTechnica 2025; CleanTechnica 2026); Uganda: (fundsforNGOs News 2026), IEA via (Chambers 2026), total from (MarqStats 2026); South Africa: AMID via (Creamer Media Engineering News 2025) and (TimesLIVE 2025); Egypt and Nigeria: (MarqStats 2026; MarqStats 2026); data 2022 to 2025.
- Key-numbers box (sand-coloured table with the exact values behind the charts above)
- **2.5 Why East Africa, and why Kenya**

### Chapter 3. Kenya: the boda boda regime and the case (starts p. 31)
- Opener illustration `twowheel-03`: a boda boda stage with a petrol pump
- Photo pair (ch3): a boda boda stage; motorcycles carrying water.
- In short: Kenya's boda boda sector runs informally on stages, SACCOs, roadside repair, fuel credit and daily-repayment finance, all built around petrol. / A mostly renewable grid and a policy target of 30 per cent electric motorcycles by 2027 make the persistence of petrol more puzzling, not less. / The case firm sells through pay-as-you-go finance and works with retailers, fuel stations, the national utility, mobile money and rider cooperatives.
- **3.1 Kenya's boda boda regime**
- **3.2 Case study: a Nairobi electric-motorcycle maker** (small TU Delft logo top right: the case comes from the thesis)

### Chapter 4. Literature: from path dependence to leapfrogging (starts p. 33)
- Opener illustration `twowheel-04`: a typewriter keyboard leaping to a mobile phone
- In short: Path dependence and carbon lock-in explain why technologies persist, from a keyboard layout to fossil-fuel systems, while the leapfrogging debate, from Korean firms to African mobile money, asks whether latecomers can skip stages. / None offers a test for when a barrier is lock-in, and all treat leapfrogging as all or nothing.

### Chapter 5. Constraint or lock-in: a pivotal distinction (starts p. 35)
- Opener illustration `twowheel-05`: a stone that can be lifted, next to a locked loop
- In short: A barrier is lock-in only when its effects loop back through another domain to strengthen it, and the affected actor cannot break the loop. / A shortage of swap stations becomes lock-in for a rider repaying about KES 530 a day, as lost fares turn into arrears, delayed repairs and doubts at the stage. / Otherwise it is a constraint that investment removes, as better sealing deals with rainy-season water ingress.
- Figure 17 (p. 36), `fig:worked`: The same shortage read as a constraint (A) and as lock-in (B). In panel A the consequence of scarce stations ends when investment arrives; in panel B it travels through income, repayment and reputatio
- Table 1 (p. 36): Constraint and lock-in compared

### Chapter 6. Framework: domains, couplings, hardness and navigation (starts p. 37)
- Opener illustration `twowheel-06`: hard and soft blocks
- Figure 18 (p. 38), `fig:framework`: Analytical framework. Domains locate the incumbent's advantage, couplings identify which barriers are self-reinforcing, hardness indicates whether niche action can move them, and navigation moves clas

### Chapter 7. Research design: interviews, documents and observation (starts p. 39)
- Opener illustration `twowheel-07`: a researcher talking with a rider
- Table 2 (p. 39): Interview sample and coded evidence
- Figure 19 (p. 40), `fig:extracts`, *Evidence base*: **Riders supply 216 of the 330 coded extracts, and technological and economic material accounts for 180**. File `figs/fig-extracts`. Source: (MSc thesis, TU Delft 2026), Table 5.2; interviews in Nairobi, early 2026.

### Chapter 8. Barriers: what holds the switch back (starts p. 41)
- Opener illustration `twowheel-08`: three motorcycles queuing at one charging post, with a clock
- In short: Charging scarcity tops 21 barriers and is the only one raised by all six stakeholder groups, from riders and mechanics to the financier and the policy expert. / Upfront cost, costly repairs and petrol's 4,934 fuel stations make technological and economic barriers the most salient and the hardest. / Habits, range anxiety and myths about electric yield once riders have tried it.
- Row of four stat tiles
- **8.1 Technological: charging as the anchor barrier**
- Key-numbers box (sand-coloured table with the exact values behind the charts above)
- **8.2 Economic: upfront cost and the price of repairs**
- Figure 20 (p. 43), `fig:economics`, *Rider economics*: **An electric motorcycle costs 2.7 times as much to buy as a new petrol one, but about a sixth as much to fuel**. File `figs/fig-rider-economics`. Source: (MSc thesis, TU Delft 2026), Sections 5.2.2.1 and 6.1.3, from interviews, the case firm's published figures and Energy and Petroleum Regulatory Authority (EPRA) pump prices; 2025 to 2026.
- Key-numbers box (sand-coloured table with the exact values behind the charts above)
- Figure 21 (p. 44), `fig:salience`, *Barrier salience*: **Charging scarcity is the only barrier to reach the maximum score; technological and economic barriers take six of the top ten places**. File `figs/fig-salience`. Source: (MSc thesis, TU Delft 2026), Table 5.3; 23 interviews and 330 coded extracts, Nairobi, early 2026.
- Table 3 (p. 45), `tab:domains`, on the page facing Figure 21: Barriers, salience and hardness by lock-in domain
- **8.3 Social and individual: real but secondary**
- **8.4 Institutional: enabling absence**
- **8.5 Epistemic: exclusion rather than resistance**

### Chapter 9. The repair economy: willing mechanics, closed machines (starts p. 47)
- Opener illustration `twowheel-09`: a mechanic and a padlocked battery
- Photo trio (ch9, first on the chapter page): roadside repair; an electric workshop; a roadside workshop near a stage.
- In short: Kenya's roadside mechanics are willing but locked out of electric repair, although one already does 40 per cent of his work on electric motorcycles. / Closed motors and batteries, absent training and parts such as a KES 60,000 replacement motor keep repair with the manufacturer. / Opening repair to independent mechanics would put the petrol system's densest service network to the electric transition's use.
- Row of four stat tiles

### Chapter 10. Couplings: the income feedback loop (starts p. 50)
- Opener illustration `twowheel-10`: a clock, coins and a spanner on one loop
- In short: Battery waits, instalments of KES 530 to 850 a day and repairs held back until arrears are cleared form an income feedback loop that no single rider can break. / Word of mouth and rider clubs can tighten the loop, because each new rider lengthens the queue when charging capacity lags behind the fleet.
- Figure 22 (p. 51), `fig:loop`: The income feedback loop and its counterpart. On the left, charging scarcity couples with daily repayments and repair access in a loop that no individual rider can break; on the right, experience and 
- Figure 23 (p. 51), `fig:coupling`, *Couplings between domains*: **Technological and economic barriers reinforce each other in both directions; 13 of 30 links between domains are rated strong**. File `figs/fig-coupling`. Source: (MSc thesis, TU Delft 2026), Table 5.5.

### Chapter 11. Firm strategies: what one company can and cannot do (starts p. 53)
- Opener illustration `twowheel-11`: a charger under a fuel canopy
- Wide photo (ch11): a platform fleet of electric motorcycles.
- In short: The case firm's moves work best where they ride on an existing system, such as M-Pesa mobile money, or on a real cost advantage, such as lower running costs. / Charging density, downtime-tolerant finance and adapted regulation need investment and coordination beyond any one company.
- Figure 24 (p. 55), `fig:alignment` (TikZ, drawn in main.tex): the 16 strategies placed by move and by domain, domains ordered hard to soft.
- Table 4 (p. 54): The case firm's 16 navigation strategies, targeted domains and assessed effectiveness
- Figure 25 (p. 56), `fig:ratings`, *Strategy effectiveness*: **Seven of the case firm's 16 strategies are rated strong; repurpose moves have the fewest strong ratings, one of five**. File `figs/fig-strategy-ratings`. Source: (MSc thesis, TU Delft 2026), Tables 6.2 and 7.1.

### Chapter 12. Spiro: scaling across borders (starts p. 57)
- Opener illustration `twowheel-12`: a Spiro swap cabinet at a border
- Photo pair (ch12, first on the chapter page): a battery-swap station in Ruaka; a sheet-metal charging hub.
- In short: Spiro has turned battery swapping into a multi-country network of a scale no other African firm reports: by its own count, 160,000 motorcycles and 60 million swaps by November 2026, in seven to eight countries. / Swapping, battery rental and state deals in Rwanda, Kenya and Uganda bypass the hard technological and economic barriers, but the same moves create new couplings: riders depend on one closed network, one price and one firm's balance sheet. / Scale moves the barriers; it does not dissolve lock-in. Where stations thin out, as in Tororo in eastern Uganda, the income loop described in Section 10 reappears.
- **12.1 Origins and footprint**
- Key-numbers box (sand-coloured table with the exact values behind the charts above)
- Figure 26 (p. 60), `fig:spiromap`, *Map: Spiro's footprint*: **Spiro has launched in eight African countries since 2022; six run at scale**. File `figs/fig-spiro-map`. Source: Company releases and press reports (Infrahub Africa; CleanTechnica 2023; CleanTechnica 2023; Spiro 2024; Bloomberg 2024; Spiro 2025; CleanTechnica 2025; Zawya 2026; Disrupt Africa 2026); country boundaries from Natural Earth, 1:50m (Natural Earth 2026).
- **12.2 Scale and money**
- **12.3 The model: what swapping bypasses**
- **12.4 What scale leaves in place**
- **12.5 What the case adds**

### Chapter 13. Discussion: bounded leapfrogging (starts p. 64)
- Opener illustration `twowheel-13`: a rider clears a low hurdle, then meets a high wall
- In short: Kenya leaps where barriers are soft, through finance paid over mobile money and confidence spread by peers. / It must build where they are hard: charging density, downtime-protected finance, mechanic training and institutions. / Unlike mobile base stations, charging networks pay off only above a density at which waiting stops eating into fares, so bounded leapfrogging locates the leap rather than assuming it.
- **13.1 Locating the leap**
- **13.2 Links to the literatures**
- **13.3 Scope: how far the pathway travels**

### Chapter 14. Conclusion: policy and further research (starts p. 66)
- Opener illustration `twowheel-14`: a rider heading towards the sunrise, with chargers still to come
- **14.1 Conclusion**
- Row of four stat tiles
- **14.2 What to focus on**
- **14.3 Policy implications**
- Table 5 (p. 68): Implications by actor and the barrier each addresses
- **14.4 Limitations and further research**

---

## 5. Inventory at a glance

| Element | Count | Where |
|---|---|---|
| Chapters | 14 | ch2 (continental data) is the longest at 22 pages, with 15 charts |
| Data charts (`\ritachart`) | 22 | Figures 1 to 16, 19 to 21, 23, 25 and 26; all made by `make_figs.py` |
| Diagrams drawn in TikZ | 4 | Figure 17 (constraint vs lock-in), 18 (framework), 22 (income loop) and 24 (strategy alignment) |
| Maps | 5 | Figures 5, 6, 9 and 10 (Africa and East Africa, Natural Earth plus World Bank data) and 26 (Spiro footprint) |
| Tables | 5 | 1 constraint vs lock-in; 2 interview sample; 3 barriers by domain; 4 the 16 strategies; 5 implications by actor |
| Key-numbers boxes (`ritasums`) | 7 | four in ch2, two in ch8, one in ch12 |
| Stat-tile rows (`ritastats`) | 4 | ch1, ch8, ch9, ch14 |
| Photos | 10 | ch1 (2), ch3 (2), ch9 (3), ch11 (1), ch12 (2); `figs/` holds one spare |
| Quotes | about 50 | `\ritaquote{...}` (Plex Serif italic), each tagged with a respondent code such as (C.Elec) |
| References | 120 | `refs.bib` |

**Respondent codes.** Each quote ends with a letter plus a group: Elec (electric rider), ICE (petrol rider), Mech (mechanic), Fin (financier), Firm (case-firm staff). Table 2 lists the full sample, including the policy expert.

---

## 6. Rules that must survive a rework

**Content and confidentiality**
- The case firm is always "a Nairobi electric-motorcycle maker" or "the case firm" and is **never named**. Do not add company-branded photos or the firm's commercial data, such as prices it quotes to partners, market shares, targets or internal scores. Market charts use public sources only: World Bank, IEA, national statistics and published press figures.
- Spiro is named. It is public and is covered from press releases and news.
- Credit stays as "the research team at RITA". The underlying MSc thesis (TU Delft, 2026, REmagine Master Thesis Award) is cited as a source, not as authorship.
- Every number in the text, a chart or a box needs a source. Where sources disagree, say so in the chart note (see Figure 1).
- Spiro's own figure of "160,000 motorcycles" is company-reported. The latest independent figure found is 135,000. Keep it attributed ("by its own count").

**Writing**
- UK spelling. No em-dashes.
- Short paragraphs that open with the claim.
- Results paragraphs follow "The evidence does not show X. It does show Y."
- Bold marks the key data only, for example **charging scarcity** or **KES 60,000**. Italics mark terms and local words (*boda boda*, *fundis*, *Jua Kali*).
- "In short" boxes contain no bold.

**Layout**
- Chapter titles must never be truncated or hyphenated. Keep each part of a title short. The part after the colon goes in `\ritasub{}`.
- No page may carry only a few lines at a chapter end. Check with `../tools/spills.py`.
- No text may run into the footer. Check with `../tools/bottom.sh`.
- Photos come first on a chapter's first page (ch9, ch12). Never start a full page with a photo.
- **Facing spread:**
  - Figure 21 (barrier salience) must be on an even page (now 44).
  - Table 3 (barriers by domain) must be on the next odd page (now 45), so the reader sees both at once.
  - Check after any edit in chapters 1 to 8: `grep -E 'newlabel\{(fig:salience|tab:domains)\}' main.aux`.
- Charts sit where they are first referenced, with `[t]` or `[p]` placement. Full-page charts use `[p]`.

---

## 7. How to rebuild

```bash
cd papers/bounded-leapfrogging-electrifying-africas-two-wheelers
python3 make_figs.py                       # only if data or chart code changed
latexmk -lualatex -interaction=nonstopmode -silent main.tex
python3 ../tools/spills.py main.pdf        # short chapter-end pages
bash ../tools/bottom.sh main.pdf           # text in the footer
grep -E 'newlabel\{(fig:salience|tab:domains)\}' main.aux   # spread 44/45
```

- Requirements: TeX Live with LuaLaTeX and biber; IBM Plex fonts; Python 3 with matplotlib, pandas and geopandas for the maps.
- `../tools/buildall.sh` builds all seven papers and prints errors, overfull boxes, page counts, footer hits and spills.
- To publish on the website, run `python3 ../tools/integrate.py <slug>` from the repo root. It copies the PDF to `public/white-papers/` and refreshes the site entry from `meta.json`, `web.md` and `references.txt`. Then commit and push; the site deploys automatically.

---

## 8. Suggested places to rework

These are open points, not decisions.

1. **Chapter 2 is long** (22 pages, 15 charts), ahead of the Kenyan story.
   - It could become a "continental picture" annex.
   - Alternatively, it could keep 5 or 6 charts in the body: access, renewables, running costs, electric share and the outlook.
2. **News outlets as sources.** CleanTechnica, Bloomberg and similar outlets are cited for market and Spiro figures. Decide whether they stay numbered citations or move into chart source lines only.
3. **Spiro figures** move fast. Re-check the counts of motorcycles, swaps and countries, and the funding, before publication. Chapter 12 is dated "as reported by 16 December 2026".
4. **Illustrative outlook (Figure 16)** is a RITA S-curve scenario, not a forecast. Keep that label if it is reworked.
5. **Literature and Framework (chapters 4 to 6)** are compact. A journal version would expand these and could fold chapters 4 and 5 into one theory chapter.
6. **Policy (14.3, Table 5)** is written for public actors and development finance. It contains no recommendations for any single company; keep it that way.
