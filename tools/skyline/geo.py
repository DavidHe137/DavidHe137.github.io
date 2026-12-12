"""Skyline geo frame helpers. Reads tools/skyline/geo.json (single source of truth).

    from geo import GEO, to_world, from_world, navd_to_y
    x, z = to_world(lat, lon)          # world metres (x right, z toward camera; outside is -Z)
    y = navd_to_y(navd88_metres)
"""
import json, math, os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo.json")))
LAT0 = GEO["anchor"]["lat"]; LON0 = GEO["anchor"]["lon"]
KY = GEO["projection"]["m_per_deg_lat"]; KX = GEO["projection"]["m_per_deg_lon"]
B = math.radians(GEO["bearing_neg_z_deg"]); CB, SB = math.cos(B), math.sin(B)
Y_OFF = GEO["vertical"]["y_offset"]
FT = 0.3048


def en(lat, lon):
    return (lon - LON0) * KX, (lat - LAT0) * KY


def en_to_world(e, n):
    return e * CB - n * SB, -(e * SB + n * CB)


def to_world(lat, lon):
    return en_to_world(*en(lat, lon))


def from_world(x, z):
    e = x * CB - z * SB; n = -x * SB - z * CB
    return LAT0 + n / KY, LON0 + e / KX


def navd_to_y(m):
    return m + Y_OFF


def bearing_of(lat, lon, frm=(-0.875, -0.87)):
    """Compass bearing (deg) from a world xz point (default: window centre) to lat/lon."""
    x, z = to_world(lat, lon)
    dx, dz = x - frm[0], z - frm[1]
    # world: -z is bearing B; +x is bearing B+90
    return (GEO["bearing_neg_z_deg"] + math.degrees(math.atan2(dx, -dz))) % 360


if __name__ == "__main__":
    for nm, la, lo in [("BB Bk tower", 40.70410, -73.99436), ("BB Mn tower", 40.70727, -73.99834),
                       ("MB Bk tower", 40.70511, -73.98944), ("MB Mn tower", 40.70881, -73.99149)]:
        x, z = to_world(la, lo)
        print(f"{nm:12s} x={x:8.1f} z={z:8.1f} bearing={bearing_of(la, lo):6.1f} dist={math.hypot(x+0.875, z+0.87):6.0f}")
    print(from_world(0, 0), to_world(*from_world(123.0, -456.0)))
