"""RITA choropleth maps of Africa (shared by the papers' make_figs.py; import as rm).

Country polygons: Natural Earth 1:50m admin-0 countries (public domain), cached in ../data/cache.
Projection: Lambert azimuthal equal-area centred on 18E, 1N. Somaliland is drawn with Somalia (as in World Bank data);
Western Sahara is drawn without data. Small island states get a marker so that their colour is visible.
Machinery taken from Study 02 (bounded leapfrogging), section 3b, generalised.
"""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Rectangle
import ritachart as rc

NE_URL = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson'
_NE = None
LON0, LAT0 = np.radians(18.0), np.radians(1.0)
ISLANDS = {'CPV', 'COM', 'MUS', 'SYC', 'STP'}
NODATA = '#E4E2DC'


def ne():
    global _NE
    if _NE is None: _NE = json.loads(rc._get(NE_URL, 'ne_50m_admin_0_countries.geojson'))
    return _NE


def laea(lon, lat):
    lam, phi = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    k = np.sqrt(2 / (1 + np.sin(LAT0) * np.sin(phi) + np.cos(LAT0) * np.cos(phi) * np.cos(lam - LON0)))
    return k * np.cos(phi) * np.sin(lam - LON0), k * (np.cos(LAT0) * np.sin(phi) - np.sin(LAT0) * np.cos(phi) * np.cos(lam - LON0))


def feat_iso(p):
    if p['ADM0_A3'] == 'SOL': return 'SOM'   # Somaliland is shown with Somalia, as in the World Bank data
    return p['ISO_A3_EH']


def feat_path(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    verts, codes = [], []
    for poly in polys:
        for ring in poly:
            r = np.array(ring); x, y = laea(r[:, 0], r[:, 1])
            verts += list(zip(x, y)); codes += [MPath.MOVETO] + [MPath.LINETO] * (len(r) - 2) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


def in_view(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    pts = np.vstack([np.array(p[0]) for p in polys])
    return ((pts[:, 0] > -40) & (pts[:, 0] < 75) & (pts[:, 1] > -45) & (pts[:, 1] < 48)).any()


def bin_counts(values, bins):
    """Countries per colour class, using the same rule as the map (lower bin edge exclusive except the first)."""
    v = pd.Series([x for x in values.values() if x is not None and not pd.isna(x)], dtype=float)
    return pd.cut(v, bins, include_lowest=True).value_counts().sort_index().tolist()


def africa_map(values, out, bins, colours, legend_title, value_fmt, note_missing, focus=(), labels=None, names=None, suffix=None, data=None):
    """Binned choropleth of Africa.
    values: dict iso3 -> value; bins: class edges (len(colours) + 1); focus: iso3 outlined in ink;
    labels: dict iso3 -> (lon, lat) or (lon, lat, ha) of the label box (leader line to the country's label point;
            ha defaults to 'left' when the box is east of the country, else 'right');
    names: dict iso3 -> display name for labels (default: Natural Earth short name);
    suffix: dict iso3 -> text after the value (for example a survey year);
    data: optional DataFrame saved as the chart CSV (default: iso3, value)."""
    labels, names, suffix = labels or {}, names or {}, suffix or {}
    gl, gt = np.meshgrid(np.linspace(-26, 61, 60), np.linspace(-36, 38, 60)); gx, gy = laea(gl, gt)
    X0, X1, Y0, Y1 = gx.min(), gx.max(), gy.min(), gy.max()
    fig, ax = plt.subplots(figsize=(rc.W, min(4.7, rc.W * (Y1 - Y0) / (X1 - X0))))
    ax.set_position([0, 0, 1, 1])
    ax.set_facecolor('#F3F6F7')

    def colour(v):
        if v is None or pd.isna(v): return None
        for lo, hi, c in zip(bins[:-1], bins[1:], colours):
            if v <= hi: return c
        return colours[-1]
    cents, ne_names = {}, {}
    for f in ne()['features']:
        p, g = f['properties'], f['geometry']
        if g is None or not in_view(g): continue
        iso = feat_iso(p); path = feat_path(g)
        if iso in rc.AFRICA or p['ADM0_A3'] == 'SAH':
            c = colour(values.get(iso))
            if c is None:
                ax.add_patch(PathPatch(path, facecolor=NODATA, edgecolor='white', lw=0.45, hatch='////', zorder=2))
            else:
                ax.add_patch(PathPatch(path, facecolor=c, edgecolor='white', lw=0.45, zorder=2))
            ax.add_patch(PathPatch(path, facecolor='none', edgecolor='#8D8A83', lw=0.25, zorder=2.5))
            if iso in focus: ax.add_patch(PathPatch(path, facecolor='none', edgecolor=rc.INK, lw=1.3, zorder=4))
            if p['ADM0_A3'] != 'SOL':
                lx, ly = laea(p['LABEL_X'], p['LABEL_Y']); cents[iso] = (lx, ly); ne_names[iso] = p['NAME']
        else:
            ax.add_patch(PathPatch(path, facecolor='#E7E5E0', edgecolor='white', lw=0.4, zorder=1))
    for iso in ISLANDS:   # small island states: a marker so that their colour is visible
        c = colour(values.get(iso)); x, y = cents[iso]
        ax.scatter([x], [y], s=46, facecolor=c or NODATA, edgecolor=rc.INK, lw=0.6, zorder=5, hatch=None if c else '////')
    for iso, pos in labels.items():
        lon, lat = pos[:2]; tx, ty = laea(lon, lat); x, y = cents[iso]; v = values.get(iso)
        ha = pos[2] if len(pos) > 2 else ('left' if tx > x else 'right')
        txt = value_fmt(v) if v is not None and not pd.isna(v) else 'no data'
        ax.annotate(f'{names.get(iso, ne_names[iso])}  {txt}{suffix.get(iso, "")}', (x, y), xytext=(tx, ty), textcoords='data',
                    fontsize=7.4, fontweight='bold', color=rc.INK, ha=ha, va='center', zorder=6,
                    bbox=dict(facecolor='white', edgecolor='none', pad=0.8, alpha=0.9),
                    arrowprops=dict(arrowstyle='-', color=rc.INK, lw=0.6, shrinkA=0, shrinkB=1))
    ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='datalim'); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_visible(False)
    # legend: binned colour bar in the South Atlantic
    lax = ax.inset_axes([0.03, 0.06, 0.34, 0.05])
    for i, c in enumerate(colours): lax.add_patch(Rectangle((i, 0), 1, 1, facecolor=c, edgecolor='white', lw=0.6))
    lax.set_xlim(0, len(colours)); lax.set_ylim(0, 1); lax.set_yticks([])
    lax.set_xticks(range(len(bins))); lax.set_xticklabels([f'{b:g}' for b in bins], fontsize=6.6); lax.tick_params(length=2, pad=1.5)
    for s_ in lax.spines.values(): s_.set_visible(False)
    lax.set_title(legend_title, loc='left', family=rc.MONO, fontsize=6.2, color=rc.MUTE, pad=3)
    nax = ax.inset_axes([0.03, 0.005, 0.34, 0.03]); nax.add_patch(Rectangle((0, 0), 0.07, 1, facecolor=NODATA, hatch='////', edgecolor='white'))
    nax.text(0.1, 0.5, note_missing, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); nax.set_xlim(0, 1); nax.set_ylim(0, 1); nax.axis('off')
    if data is None: data = pd.DataFrame([{'iso3': k, 'value': v} for k, v in values.items()])
    rc.save(fig, data, out)


# ---------------------------------------------------------------- wave 2: transport layers and proportional circles
NE10_URL = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{}.geojson'
_NE10 = {}
VIEW = (-26, 61, -36, 38)   # lon/lat window used for layers (same as the map frame)


def ne10(name):
    """Natural Earth 1:10m layer (ne_10m_ports, ne_10m_airports, ne_10m_railroads), cached in ../data/cache."""
    if name not in _NE10: _NE10[name] = json.loads(rc._get(NE10_URL.format(name), name + '.geojson'))
    return _NE10[name]


def _rings(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    for poly in polys:
        for ring in poly: yield ring


def landlocked():
    """African countries without a coastline, derived from the Natural Earth 1:50m topology: a country is landlocked
    when every vertex of its outline is shared with a neighbour (no vertex lies on the coast). Returns a sorted ISO3 list."""
    from collections import Counter
    feats = [f for f in ne()['features'] if f['geometry']]
    cnt = Counter((round(x, 6), round(y, 6)) for f in feats for r in _rings(f['geometry']) for x, y in r[:-1])
    out = []
    for f in feats:
        iso = feat_iso(f['properties'])
        if iso not in rc.AFRICA or f['properties']['ADM0_A3'] == 'SOL': continue
        if all(cnt[(round(x, 6), round(y, 6))] > 1 for r in _rings(f['geometry']) for x, y in r[:-1]): out.append(iso)
    return sorted(out)


def country_of(lon, lat):
    """ISO3 of the Natural Earth 1:50m country containing the point, or of the nearest outline vertex (coastal points
    often fall just outside the generalised 1:50m coastline)."""
    best, bd = None, 1e9
    for f in ne()['features']:
        g = f['geometry']
        if g is None: continue
        iso = feat_iso(f['properties']) if f['properties']['ADM0_A3'] != 'SAH' else 'ESH'
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:   # exterior rings only (a hole, such as Lesotho inside South Africa, is not part of the country)
            a = np.asarray(poly[0])
            if MPath(a).contains_point((lon, lat)) and not any(MPath(np.asarray(h)).contains_point((lon, lat)) for h in poly[1:]): return iso
            d = ((a[:, 0] - lon) ** 2 + (a[:, 1] - lat) ** 2).min()
            if d < bd: best, bd = iso, d
    return best


def points(layer, max_rank, africa_only=True):
    """Point layer (ports or airports) as a DataFrame: name, lon, lat, scalerank, iso3, plus type/iata where present;
    only features with scalerank <= max_rank inside the map window and, by default, in an African country."""
    rows = []
    for f in ne10(layer)['features']:
        p = f['properties']; lon, lat = f['geometry']['coordinates'][:2]
        if p['scalerank'] > max_rank or not (VIEW[0] < lon < VIEW[1] and VIEW[2] < lat < VIEW[3]): continue
        rows.append(dict(name=p['name'], lon=lon, lat=lat, scalerank=p['scalerank'], type=p.get('type'), iata=p.get('iata_code'),
                         natlscale=p.get('natlscale')))
    df = pd.DataFrame(rows).drop_duplicates(subset=['name', 'lon', 'lat'])
    df['iso3'] = [country_of(x, y) for x, y in zip(df.lon, df.lat)]
    return df[df.iso3.isin(rc.AFRICA)].reset_index(drop=True) if africa_only else df.reset_index(drop=True)


def railways():
    """Natural Earth 1:10m railways on the African continent, as a list of (lon, lat) arrays."""
    out = []
    for f in ne10('ne_10m_railroads')['features']:
        if f['properties'].get('continent') != 'Africa' or f['geometry'] is None: continue
        g = f['geometry']; parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
        out += [np.asarray(p) for p in parts if len(p) > 1]
    return out


def africa_circles_map(values, out, at, legend_title, circle_legend, value_fmt, unit_scale, note_missing,
                       shade=(), shade_label=None, lines=None, line_label=None, dots=None, dot_label=None,
                       labels=None, names=None, suffix=None, place_labels=None, circle_colour='#2F6B57', data=None,
                       max_size=1100):
    """Proportional-circle map of Africa on a light base.
    values: iso3 -> national total; at: iso3 -> (lon, lat) where the circle is drawn; circle area proportional to value;
    unit_scale: value per legend unit (for example 1e6 for millions); circle_legend: legend values (in data units);
    shade: iso3 drawn in a distinct tint with a dark outline (shade_label in the legend);
    lines: list of (lon, lat) arrays drawn as thin dark lines (line_label); dots: DataFrame lon/lat drawn as small markers (dot_label);
    labels: iso3 -> (lon, lat[, ha]) label box for a country, with value, leader line to its circle (or label point if no circle);
    place_labels: list of (text, lon, lat, tx_lon, tx_lat[, ha]) plain place labels with a leader line (for ports or airports)."""
    labels, names, suffix, place_labels = labels or {}, names or {}, suffix or {}, place_labels or []
    gl, gt = np.meshgrid(np.linspace(-26, 61, 60), np.linspace(-36, 38, 60)); gx, gy = laea(gl, gt)
    X0, X1, Y0, Y1 = gx.min(), gx.max(), gy.min(), gy.max()
    fig, ax = plt.subplots(figsize=(rc.W, min(4.7, rc.W * (Y1 - Y0) / (X1 - X0))))
    ax.set_position([0, 0, 1, 1]); ax.set_facecolor('#F3F6F7')
    SHADE = '#EBD9BF'
    cents, ne_names = {}, {}
    for f in ne()['features']:
        p, g = f['properties'], f['geometry']
        if g is None or not in_view(g): continue
        iso = feat_iso(p); path = feat_path(g)
        if iso in rc.AFRICA or p['ADM0_A3'] == 'SAH':
            ax.add_patch(PathPatch(path, facecolor=SHADE if iso in shade else '#F8F7F4', edgecolor='#A9A59C', lw=0.35, zorder=2))
            if p['ADM0_A3'] != 'SOL':
                lx, ly = laea(p['LABEL_X'], p['LABEL_Y']); cents[iso] = (lx, ly); ne_names[iso] = p['NAME']
        else:
            ax.add_patch(PathPatch(path, facecolor='#E7E5E0', edgecolor='white', lw=0.4, zorder=1))
    for f in ne()['features']:   # outline of the shaded group on top
        p, g = f['properties'], f['geometry']
        if g is not None and feat_iso(p) in shade and in_view(g):
            ax.add_patch(PathPatch(feat_path(g), facecolor='none', edgecolor='#8A5A2B', lw=0.8, zorder=2.6))
    for ln in lines or []:
        x, y = laea(ln[:, 0], ln[:, 1]); ax.plot(x, y, color='#2B2A27', lw=0.45, zorder=3, solid_capstyle='round')
    if dots is not None and len(dots):
        x, y = laea(dots.lon.values, dots.lat.values)
        ax.scatter(x, y, s=7, marker='o', facecolor='white', edgecolor=rc.INK, lw=0.55, zorder=4.5)
    k = max_size / max(values.values())
    circ = {}
    for iso, v in sorted(values.items(), key=lambda kv: -kv[1]):
        if v is None or pd.isna(v) or v <= 0: continue
        x, y = laea(*at[iso]); circ[iso] = (x, y)
        ax.scatter([x], [y], s=v * k, facecolor=circle_colour, alpha=0.55, edgecolor=circle_colour, lw=0.8, zorder=5)
    for iso, pos in labels.items():
        lon, lat = pos[:2]; tx, ty = laea(lon, lat); x, y = circ.get(iso, cents[iso]); v = values.get(iso)
        ha = pos[2] if len(pos) > 2 else ('left' if tx > x else 'right')
        txt = f'  {value_fmt(v)}' if v is not None and not pd.isna(v) and v > 0 else ''   # no circle: name only
        ax.annotate(f'{names.get(iso, ne_names[iso])}{txt}{suffix.get(iso, "")}', (x, y), xytext=(tx, ty), textcoords='data',
                    fontsize=7.4, fontweight='bold', color=rc.INK, ha=ha, va='center', zorder=7,
                    bbox=dict(facecolor='white', edgecolor='none', pad=0.8, alpha=0.9),
                    arrowprops=dict(arrowstyle='-', color=rc.INK, lw=0.6, shrinkA=0, shrinkB=1))
    for pl in place_labels:
        text, lon, lat, tlon, tlat = pl[:5]; x, y = laea(lon, lat); tx, ty = laea(tlon, tlat)
        ha = pl[5] if len(pl) > 5 else ('left' if tx > x else 'right')
        ax.annotate(text, (x, y), xytext=(tx, ty), textcoords='data', fontsize=6.6, fontstyle='italic', color='#3B3A36', ha=ha, va='center',
                    zorder=6.5, bbox=dict(facecolor='white', edgecolor='none', pad=0.5, alpha=0.8),
                    arrowprops=dict(arrowstyle='-', color='#5A5852', lw=0.45, shrinkA=0, shrinkB=1.5))
    ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='datalim'); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_visible(False)
    # legend panel in the South Atlantic: circle sizes, then layer keys
    lax = ax.inset_axes([0.02, 0.02, 0.36, 0.30]); lax.set_xlim(0, 1); lax.set_ylim(0, 1); lax.axis('off')
    lax.text(0.0, 0.97, legend_title, family=rc.MONO, fontsize=6.2, color=rc.MUTE, va='top')
    xs = np.linspace(0.12, 0.72, len(circle_legend))
    for xi, cv in zip(xs, circle_legend):
        lax.scatter([xi], [0.66], s=cv * k, facecolor=circle_colour, alpha=0.55, edgecolor=circle_colour, lw=0.8)
        lax.text(xi, 0.44, f'{cv / unit_scale:g}', ha='center', va='center', fontsize=6.6, color=rc.INK)
    yk = 0.31
    if shade:
        lax.add_patch(Rectangle((0.0, yk - 0.035), 0.06, 0.07, facecolor=SHADE, edgecolor='#8A5A2B', lw=0.8))
        lax.text(0.09, yk, shade_label, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); yk -= 0.1
    if lines:
        lax.plot([0.0, 0.06], [yk, yk], color='#2B2A27', lw=0.8); lax.text(0.09, yk, line_label, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); yk -= 0.1
    if dots is not None:
        lax.scatter([0.03], [yk], s=7, facecolor='white', edgecolor=rc.INK, lw=0.55)
        lax.text(0.09, yk, dot_label, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); yk -= 0.1
    if note_missing: lax.text(0.0, yk, note_missing, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center')
    if data is None: data = pd.DataFrame([{'iso3': k_, 'value': v} for k_, v in values.items()])
    rc.save(fig, data, out)


def rail_networks(tol=0.02):
    """Connected networks of the Natural Earth railway layer (segments whose end lies within tol degrees of another
    segment's vertex are joined). Returns a function (lon, lat) -> (network id, distance in degrees to the nearest rail vertex)."""
    from collections import defaultdict
    L = railways(); par = list(range(len(L)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    V = np.vstack(L); owner = np.concatenate([[i] * len(l) for i, l in enumerate(L)]); grid = defaultdict(list)
    for k, (x, y) in enumerate(V): grid[(int(x // tol), int(y // tol))].append(k)
    for i, l in enumerate(L):
        for e in (l[0], l[-1]):
            cx, cy = int(e[0] // tol), int(e[1] // tol)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for k in grid.get((cx + dx, cy + dy), []):
                        if np.hypot(*(V[k] - e)) < tol:
                            a, b = find(i), find(owner[k])
                            if a != b: par[a] = b
    def net(lon, lat):
        d = np.hypot(V[:, 0] - lon, V[:, 1] - lat); j = int(d.argmin()); return int(find(owner[j])), round(float(d[j]), 3)
    return net


def coast_point(iso, lon, lat):
    """The coastal vertex of a country's Natural Earth 1:50m outline (a vertex not shared with a neighbour) nearest to (lon, lat)."""
    from collections import Counter
    feats = [f for f in ne()['features'] if f['geometry']]
    cnt = Counter((round(x, 6), round(y, 6)) for f in feats for r in _rings(f['geometry']) for x, y in r[:-1])
    pts = np.array([(x, y) for f in feats if feat_iso(f['properties']) == iso for r in _rings(f['geometry']) for x, y in r[:-1]
                    if cnt[(round(x, 6), round(y, 6))] == 1])
    j = int(np.hypot(pts[:, 0] - lon, pts[:, 1] - lat).argmin()); return float(pts[j, 0]), float(pts[j, 1])


def largest_cities():
    """iso3 -> (name, lon, lat) of each country's most populous place (pop_max) in Natural Earth 1:50m populated places."""
    js = json.loads(rc._get(NE10_URL.format('ne_50m_populated_places_simple'), 'ne_50m_populated_places_simple.geojson'))
    best = {}
    for f in js['features']:
        p = f['properties']; iso = 'SOM' if p['adm0_a3'] == 'SOL' else p['adm0_a3']
        if iso not in best or p['pop_max'] > best[iso][0]: best[iso] = (p['pop_max'], p['name'], *f['geometry']['coordinates'][:2])
    return {k: v[1:] for k, v in best.items()}


def hub_airports(max_rank=10):
    """One airport per African country: among the country's Natural Earth airports (scalerank <= max_rank), the 'major' ones
    if any, else all; of these, the one nearest the country's most populous place. Returns a DataFrame indexed by iso3."""
    a = points('ne_10m_airports', max_rank); cities = largest_cities(); rows = []
    for iso, g in a.groupby('iso3'):
        m = g[g.type.fillna('').str.contains('major')]; g = m if len(m) else g
        if iso in cities:
            _, cx, cy = cities[iso]; g = g.assign(d=np.hypot(g.lon - cx, g.lat - cy)).sort_values('d')
        else:
            g = g.sort_values('scalerank')
        r = g.iloc[0]; rows.append(dict(iso3=iso, name=r['name'], iata=r['iata'], lon=r['lon'], lat=r['lat'], city=cities.get(iso, ('',))[0]))
    return pd.DataFrame(rows).set_index('iso3')


# ---------------------------------------------------------------- wave 3: road network over a choropleth (Study 02)
ROAD_MAIN, ROAD_OTHER = 4, 10   # Natural Earth roads: scalerank <= 4 drawn as principal roads, 5-10 as other roads


def roads(max_rank=ROAD_OTHER):
    """Natural Earth 1:10m roads with continent == 'Africa' and scalerank <= max_rank, as a list of
    (lon/lat array, scalerank, type). In Africa the layer's `type` is only 'Major Highway', 'Road' or 'Unknown'."""
    out = []
    for f in ne10('ne_10m_roads')['features']:
        p, g = f['properties'], f['geometry']
        if p.get('continent') != 'Africa' or g is None or p['scalerank'] > max_rank: continue
        parts = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
        out += [(np.asarray(q)[:, :2], p['scalerank'], p['type']) for q in parts if len(q) > 1]
    return out


def _country_paths():
    """iso3 -> list of (exterior ring Path, [hole Paths]) in lon/lat, Natural Earth 1:50m (Somaliland with Somalia)."""
    out = {}
    for f in ne()['features']:
        g = f['geometry']
        if g is None: continue
        iso = feat_iso(f['properties']) if f['properties']['ADM0_A3'] != 'SAH' else 'ESH'
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        out.setdefault(iso, []).extend((MPath(np.asarray(p[0])), [MPath(np.asarray(h)) for h in p[1:]]) for p in polys)
    return out


def line_km_by_country(lines):
    """Great-circle length (km) of line segments per country, each segment assigned to the country containing its
    midpoint (Natural Earth 1:50m outlines; segments whose midpoint falls in no country are counted under ''). 
    lines: list of (lon/lat array, key) -> DataFrame iso3, key, km."""
    segs = []
    for a, key in lines:
        lon1, lat1, lon2, lat2 = np.radians(a[:-1, 0]), np.radians(a[:-1, 1]), np.radians(a[1:, 0]), np.radians(a[1:, 1])
        h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
        km = 2 * 6371.0088 * np.arcsin(np.sqrt(h))
        segs.append(pd.DataFrame(dict(mx=(a[:-1, 0] + a[1:, 0]) / 2, my=(a[:-1, 1] + a[1:, 1]) / 2, km=km, key=key)))
    s = pd.concat(segs, ignore_index=True); s['iso3'] = ''
    xy = s[['mx', 'my']].values
    for iso, parts in _country_paths().items():
        todo = (s.iso3 == '').values
        if not todo.any(): break
        inside = np.zeros(len(s), bool)
        for ext, holes in parts:
            m = ext.contains_points(xy[todo])
            for hp in holes: m &= ~hp.contains_points(xy[todo])
            inside[np.where(todo)[0][m]] = True
        s.loc[inside, 'iso3'] = iso
    return s.groupby(['iso3', 'key'], as_index=False).km.sum()


def lighten(c, f):
    """Blend a hex colour with white (f = share of white)."""
    import matplotlib.colors as mc
    r = np.array(mc.to_rgb(c)); return mc.to_hex(r + (1 - r) * f)


FOCUS_EDGE = '#B5452A'   # focus outline on road maps: red, so that it is not read as a road


def roads_choropleth_map(values, out, bins, colours, legend_title, note_missing, view=VIEW, focus=(), labels=None,
                         label_text=None, road_layers=(), cities=None, city_labels=None, ports=None, fade=0.35,
                         size=None, legend_box=(0.03, 0.03, 0.36, 0.25), focus_label='FOCUS COUNTRY', data=None):
    """Choropleth (colours lightened by `fade` so that lines on top stay legible) with road layers, cities and ports.
    view: (lon0, lon1, lat0, lat1) window, Lambert azimuthal equal-area (centre as africa_map);
    road_layers: list of (lines [lon/lat arrays], colour, width, legend label);
    cities: DataFrame name, lon, lat, pop (circle area proportional to pop); city_labels: list of (text, lon, lat, tx_lon, tx_lat[, ha]);
    ports: DataFrame name, lon, lat (drawn as anchor-like square markers);
    labels: iso3 -> (lon, lat[, ha]) country label box with leader line; label_text: iso3 -> label text."""
    labels, label_text, city_labels = labels or {}, label_text or {}, city_labels or []
    cols = [lighten(c, fade) for c in colours]
    gl, gt = np.meshgrid(np.linspace(view[0], view[1], 60), np.linspace(view[2], view[3], 60)); gx, gy = laea(gl, gt)
    X0, X1, Y0, Y1 = gx.min(), gx.max(), gy.min(), gy.max()
    fig, ax = plt.subplots(figsize=size or (rc.W, min(4.7, rc.W * (Y1 - Y0) / (X1 - X0))))
    ax.set_position([0, 0, 1, 1]); ax.set_facecolor('#F3F6F7')

    def colour(v):
        if v is None or pd.isna(v): return None
        for hi, c in zip(bins[1:], cols):
            if v <= hi: return c
        return cols[-1]
    cents = {}
    for f in ne()['features']:
        p, g = f['properties'], f['geometry']
        if g is None or not in_view(g): continue
        iso = feat_iso(p); path = feat_path(g)
        if iso in rc.AFRICA or p['ADM0_A3'] == 'SAH':
            c = colour(values.get(iso))
            ax.add_patch(PathPatch(path, facecolor=c or NODATA, edgecolor='white', lw=0.6, hatch=None if c else '////', zorder=2))
            ax.add_patch(PathPatch(path, facecolor='none', edgecolor='#8D8A83', lw=0.3, zorder=2.5))
            if iso in focus: ax.add_patch(PathPatch(path, facecolor='none', edgecolor=FOCUS_EDGE, lw=1.3, zorder=4.2))
            if p['ADM0_A3'] != 'SOL': cents[iso] = laea(p['LABEL_X'], p['LABEL_Y'])
        else:
            ax.add_patch(PathPatch(path, facecolor='#E7E5E0', edgecolor='white', lw=0.4, zorder=1))
    from matplotlib.collections import LineCollection
    tol = 0.0015 * (X1 - X0)   # drop vertices closer than this to the last kept one (invisible at print size; keeps the PDF small)
    for lines, c, w, _ in road_layers:
        segs = []
        for ln in lines:
            x, y = laea(ln[:, 0], ln[:, 1]); keep = [0]
            for i in range(1, len(x) - 1):
                if np.hypot(x[i] - x[keep[-1]], y[i] - y[keep[-1]]) >= tol: keep.append(i)
            keep.append(len(x) - 1); segs.append(np.column_stack([x[keep], y[keep]]))
        ax.add_collection(LineCollection(segs, colors=c, linewidths=w, zorder=3 + w / 10, capstyle='round', joinstyle='round'))
    kc = None
    if cities is not None and len(cities):
        kc = 160 / cities['pop'].max(); x, y = laea(cities.lon.values, cities.lat.values)
        ax.scatter(x, y, s=cities['pop'].values * kc + 4, facecolor='white', edgecolor=rc.INK, lw=0.7, zorder=5, alpha=0.95)
    if ports is not None and len(ports):
        x, y = laea(ports.lon.values, ports.lat.values)
        ax.scatter(x, y, s=26, marker='s', facecolor='#2F5F8A', edgecolor='white', lw=0.7, zorder=5.5)
    for iso, pos in labels.items():
        tx, ty = laea(*pos[:2]); x, y = cents[iso]; ha = pos[2] if len(pos) > 2 else ('left' if tx > x else 'right')
        ax.annotate(label_text.get(iso, iso), (x, y), xytext=(tx, ty), textcoords='data', fontsize=7.2, fontweight='bold', color=rc.INK,
                    ha=ha, va='center', zorder=7, linespacing=1.15, bbox=dict(facecolor='white', edgecolor='none', pad=0.9, alpha=0.92),
                    arrowprops=dict(arrowstyle='-', color=rc.INK, lw=0.6, shrinkA=0, shrinkB=1))
    for pl in city_labels:
        text, lon, lat, tlon, tlat = pl[:5]; x, y = laea(lon, lat); tx, ty = laea(tlon, tlat)
        ha = pl[5] if len(pl) > 5 else ('left' if tx > x else 'right')
        ax.annotate(text, (x, y), xytext=(tx, ty), textcoords='data', fontsize=6.7, fontstyle='italic', color='#2B2A27', ha=ha, va='center',
                    zorder=6.5, bbox=dict(facecolor='white', edgecolor='none', pad=0.4, alpha=0.8),
                    arrowprops=dict(arrowstyle='-', color='#5A5852', lw=0.45, shrinkA=0, shrinkB=1.5) if (tx, ty) != (x, y) else None)
    ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='datalim'); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_visible(False)
    # legend panel, bottom left: colour bar, then layer keys
    lax = ax.inset_axes(list(legend_box)); lax.set_xlim(0, 1); lax.set_ylim(0, 1); lax.axis('off')
    lax.add_patch(Rectangle((-0.03, -0.03), 1.04, 1.06, facecolor='white', edgecolor='none', alpha=0.85))
    lax.text(0.0, 0.97, legend_title, family=rc.MONO, fontsize=6.2, color=rc.MUTE, va='top')
    n = len(cols); w_ = 0.94 / n
    for i, c in enumerate(cols): lax.add_patch(Rectangle((i * w_, 0.70), w_, 0.12, facecolor=c, edgecolor='white', lw=0.6))
    for i, b in enumerate(bins): lax.text(i * w_, 0.64, f'{b:g}', ha='center', va='top', fontsize=6.4, color=rc.INK)
    nrow = len(road_layers) + bool(focus) + (cities is not None and len(cities) > 0) + (ports is not None and len(ports) > 0) + bool(note_missing)
    yk, st = 0.46, min(0.13, 0.46 / max(nrow, 1))
    for _, c, w, lab in road_layers:
        lax.plot([0.0, 0.07], [yk, yk], color=c, lw=w * 1.2); lax.text(0.10, yk, lab, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); yk -= st
    if focus:
        lax.add_patch(Rectangle((0.0, yk - st * 0.35), 0.07, st * 0.7, facecolor='none', edgecolor=FOCUS_EDGE, lw=1.3))
        lax.text(0.10, yk, focus_label, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); yk -= st
    if kc is not None:
        lax.scatter([0.035], [yk], s=1e6 * kc + 4, facecolor='white', edgecolor=rc.INK, lw=0.7)
        lax.text(0.10, yk, 'CITY, AREA BY POPULATION (1 MILLION)', fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); yk -= st
    if ports is not None and len(ports):
        lax.scatter([0.035], [yk], s=26, marker='s', facecolor='#2F5F8A', edgecolor='white', lw=0.7)
        lax.text(0.10, yk, 'SEAPORT', fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center'); yk -= st
    if note_missing:
        lax.add_patch(Rectangle((0.0, yk - st * 0.35), 0.07, st * 0.7, facecolor=NODATA, hatch='////', edgecolor='white'))
        lax.text(0.10, yk, note_missing, fontsize=6.0, family=rc.MONO, color=rc.MUTE, va='center')
    if data is None: data = pd.DataFrame([{'iso3': k, 'value': v} for k, v in values.items()])
    rc.save(fig, data, out)
