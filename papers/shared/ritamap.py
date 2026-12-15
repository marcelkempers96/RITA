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
