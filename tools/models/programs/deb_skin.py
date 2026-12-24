"""A piece of a rocket's outer wall, written by hand: painted outside, primer and stiffening ribs inside. Millimetres."""
import math
import sand3d as s3d

R, H, SPAN = 1850, 2500, 64                                         # radius, height, degrees
WHITE, BLACK, RED, PRIMER, RIB = "#dcdbd5", "#17181a", "#b3261e", "#7f9a63", "#93ad76"


def arc(name, r, t, z, h, color, a0=-SPAN / 2, a1=SPAN / 2, step=2.5):
    """A curved strip of wall: thickness t inwards from radius r."""
    n = max(1, round((a1 - a0) / step))
    at = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts = [(q * math.cos(a) - R, q * math.sin(a)) for q, way in ((r, at), (r - t, at[::-1])) for a in way]
    b = s3d.at(s3d.extrude(name, s3d.poly(pts), h), z=z)
    s3d.material(b, "painted_metal", color=color)
    return b


def skin():
    parts = [arc("paint", R, 12, 0, 1450, WHITE), arc("band", R, 12, 1450, 420, BLACK), arc("paint", R, 12, 1870, 630, WHITE),
             arc("primer", R - 13, 12, 0, H, PRIMER), arc("stripe", R + 5, 5, 350, 900, RED, -5, 1)]
    for i in range(9):                                              # rings; the end ones are heavier
        end = i in (0, 8)
        parts.append(arc("ring", R - 25, 130 if end else 62, (H - 50) * i / 8, 50 if end else 16, RIB, step=4))
    for i in range(11):
        a = -SPAN / 2 + SPAN * i / 10
        parts.append(arc("stringer", R - 25, 62, 0, H, RIB, a - .25, a + .25))
    return s3d.assembly("rocket_skin", *parts)


skin()
