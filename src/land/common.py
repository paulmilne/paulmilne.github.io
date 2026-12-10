"""Shared loaders for the "Land" series. Reads data/raw/ (see get_data.sh). Every loader returns tidy pandas objects."""
import json, numpy as np, pandas as pd
import python_calamine as pc
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection

R = 'data/raw/'
UK_AREA_HA = 24_249_500     # UK land area used by the MOD land holdings bulletin (UN figure), hectares
ENG_AREA_HA = 13_046_170    # England total land area in the MHCLG land use statistics 2022 (Table P400b), hectares


def save(name, res):
    def conv(o):
        if isinstance(o, np.integer): return int(o)
        if isinstance(o, np.floating): return float(o)
        raise TypeError(type(o))
    json.dump(res, open(name, 'w'), indent=1, default=conv)
    for k, v in res.items(): print(f'{k}: {v}')


def sheet(fname, name):
    return pc.CalamineWorkbook.from_path(R + fname).get_sheet_by_name(name).to_python()


def num(x):
    try: return float(x)
    except (TypeError, ValueError): return np.nan


def year_rows(rows, header_row, first, last, label_col=0):
    """A block of rows whose columns are years (header_row) into a DataFrame indexed by year, one column per row label."""
    yrs = [int(float(y)) if isinstance(y, (int, float)) or str(y).replace('.0', '').isdigit() else None for y in rows[header_row]]
    out = {}
    for r in rows[first:last + 1]:
        lab = str(r[label_col]).strip()
        out[lab] = {y: num(v) for y, v in zip(yrs, r) if y}
    return pd.DataFrame(out)


# ---------------------------------------------------------------- land use, England 2022 (MHCLG Table P400b, hectares)
P400_COLS = {2: 'Community buildings', 3: 'Leisure and recreational buildings', 5: 'Defence', 6: 'Industry', 7: 'Offices',
             8: 'Retail', 9: 'Storage and warehousing', 11: 'Landfill and waste disposal', 12: 'Minerals and mining',
             14: 'Institutional and communal accommodation', 15: 'Residential buildings', 17: 'Roads',
             18: 'Other transport', 19: 'Utilities', 21: 'Unidentified buildings', 22: 'Unidentified man-made surface',
             23: 'Unidentified structures', 27: 'Developed total', 29: 'Agricultural buildings', 30: 'Agricultural land',
             32: 'Forestry and woodland', 33: 'Natural land', 34: 'Rough grassland', 35: 'Water', 37: 'Outdoor recreation',
             38: 'Residential gardens', 39: 'Undeveloped land', 41: 'Non-developed total', 43: 'Vacant', 45: 'Total'}


def land_use_2022():
    """Land area by use, England, regions and local authorities, April 2022 (hectares). Index: ONS code."""
    rows = sheet('land_use_stock_2022.ods', 'P400b')
    recs = []
    for r in rows[7:]:
        if not str(r[0]).startswith('E'): continue
        d = {'code': r[0], 'name': r[1]}
        d.update({v: num(r[k]) for k, v in P400_COLS.items()})
        recs.append(d)
    return pd.DataFrame(recs).set_index('code').fillna(0)


# ---------------------------------------------------------------- boundaries
def lad_shapes(fname):
    """Local authority polygons (lon/lat) from an ONS BUC GeoJSON: {code: [ring arrays]}."""
    g = json.load(open(R + fname)); out = {}
    for f in g['features']:
        p = f['properties']; code = next(v for k, v in p.items() if k.upper().endswith('CD') and str(v)[:1] in 'ENSW')
        geom = f['geometry']; polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        out[code] = [np.array(poly[0]) for poly in polys]
    return out


def choropleth(ax, shapes, values, cmap, norm, codes_prefix='E', edge='white', lw=.15):
    """Fill each local authority by value; codes with no value are drawn grey. Uses a simple lat-correction projection."""
    patches, cols = [], []
    for code, rings in shapes.items():
        if not code.startswith(codes_prefix): continue
        v = values.get(code, np.nan)
        for ring in rings:
            xy = ring.copy(); xy[:, 0] = xy[:, 0] * np.cos(np.radians(53))
            patches.append(Polygon(xy, closed=True)); cols.append(v)
    cols = np.array(cols, dtype=float)
    fc = [cmap(norm(v)) if np.isfinite(v) else (.85, .85, .85, 1) for v in cols]
    ax.add_collection(PatchCollection(patches, facecolor=fc, edgecolor=edge, linewidth=lw))
    ax.autoscale_view(); ax.set_aspect('equal'); ax.axis('off')
