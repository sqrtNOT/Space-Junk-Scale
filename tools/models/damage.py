"""Break an intact part: tear it along jagged lines, bend it, crumple it. Works on loose triangles.

Positions are scaled so the longest side is 1 and the middle is 0. Steps, in order, from a job's "damage" list:
  {"tear": [nx,ny,nz], "at": d, "jag": size, "fine": shortest edge}      drop everything beyond the plane x.n = d, along a ragged edge
  {"bend": [nx,ny,nz], "at": d, "about": [ax,ay,az], "deg": angle, "soft": length}     fold what lies beyond it
  {"crumple": size, "scale": length}              push the surface about at random
"""
import numpy as np

unit = lambda v: np.array(v, float) / np.linalg.norm(v)


def noise(p, seed):
    """Smooth 3D value noise, -1 to 1."""
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0
    for c in np.ndindex(2, 2, 2):
        q = i + c
        h = np.sin(q[..., 0] * 127.1 + q[..., 1] * 311.7 + q[..., 2] * 74.7 + seed * 53.3) * 43758.5453
        w = np.prod(np.where(np.array(c) == 1, f, 1 - f), -1)
        out = out + w * (2 * (h - np.floor(h)) - 1)
    return out


def split(p, n, tag, mark):
    """Halve every marked edge. The choice depends on the edge alone, so neighbours stay joined."""
    a, b = p, p[:, [1, 2, 0]]
    m = mark(a, b); k = m.sum(1)
    mid, nm = (a + b) / 2, n + n[:, [1, 2, 0]]
    nm = nm / np.maximum(np.linalg.norm(nm, axis=-1, keepdims=True), 1e-9)
    P, N, T = [p[k == 0]], [n[k == 0]], [tag[k == 0]]

    def put(sel, *corners):                                         # corner i: 0-2 a vertex, 3-5 the middle of edge i-3
        vp, vn = np.concatenate([p[sel], mid[sel]], 1), np.concatenate([n[sel], nm[sel]], 1)
        P.append(vp[:, corners]); N.append(vn[:, corners]); T.append(tag[sel])
    s = k == 3
    for c in ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)):
        put(s, *c)
    for e in range(3):
        i, j, l = e, (e + 1) % 3, (e + 2) % 3
        s = (k == 1) & m[:, e]
        put(s, i, 3 + e, l); put(s, 3 + e, j, l)
        s = (k == 2) & ~m[:, e]                                     # edges j and l are cut
        put(s, l, 3 + l, 3 + j); put(s, i, j, 3 + j); put(s, i, 3 + j, 3 + l)
    return np.concatenate(P), np.concatenate(N), np.concatenate(T)


def refine(p, n, tag, size, near):
    for _ in range(12):
        c = len(p)
        p, n, tag = split(p, n, tag, lambda a, b: (np.linalg.norm(a - b, axis=-1) > size) & near(a, b))
        if len(p) == c:
            return p, n, tag
    return p, n, tag


def clip(p, n, tag, f):
    """Keep the part of every triangle where f < 0."""
    v = f(p); inside = v < 0; k = inside.sum(1)
    P, N, T = [p[k == 3]], [n[k == 3]], [tag[k == 3]]
    for e in range(3):
        o = [e, (e + 1) % 3, (e + 2) % 3]
        for want in (1, 2):
            s = (k == want) & (inside[:, e] == (want == 1)) & (inside[:, o[1]] == inside[:, o[2]])
            if not s.any():
                continue
            q, m, w = p[s][:, o], n[s][:, o], v[s][:, o]
            cut = lambda i, j, arr: arr[:, i] + (arr[:, j] - arr[:, i]) * (w[:, i] / (w[:, i] - w[:, j]))[:, None]
            for arr, out in ((q, P), (m, N)):
                x, y = cut(0, 1, arr), cut(0, 2, arr)
                out += [np.stack([arr[:, 0], x, y], 1)] if want == 1 else [np.stack([x, arr[:, 1], arr[:, 2]], 1), np.stack([x, arr[:, 2], y], 1)]
            T.extend([tag[s]] * want)
    return np.concatenate(P), np.concatenate(N), np.concatenate(T)


def warp(p, n, g):
    """Move points with g and turn the normals to match."""
    h = 1e-4; t = np.cross(n, np.where(np.abs(n[..., :1]) < .8, [1., 0, 0], [0, 1., 0])); t /= np.linalg.norm(t, axis=-1, keepdims=True)
    b = np.cross(n, t); q = g(p)
    m = np.cross(g(p + t * h) - q, g(p + b * h) - q)
    return q, m / np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-12)


def damage(p, n, tag, steps, seed=1):
    lo, hi = p.min((0, 1)), p.max((0, 1)); mid, big = (lo + hi) / 2, (hi - lo).max()
    p = (p - mid) / big
    for s in steps:
        seed += 1
        if "tear" in s:
            d, j = unit(s["tear"]), s.get("jag", .05)
            tri = lambda x: 2 * np.abs(2 * (x - np.floor(x + .5))) - 1                   # zigzag, for torn metal
            f = lambda x: x @ d - s["at"] - j * (noise(x * 5, seed) * 1.6 + .5 * noise(x * 17, seed + 9) + .35 * tri(noise(x * 9, seed + 5) * 3))

            def near(a, b):                                         # only edges at or beside the ragged line need cutting up
                u, v, l = f(a), f(b), np.linalg.norm(a - b, axis=-1)
                return (u * v < 0) | (np.minimum(np.abs(u), np.abs(v)) < l * .5) & (np.abs((a + b) @ d / 2 - s["at"]) < l / 2 + j * 2.6)
            p, n, tag = refine(p, n, tag, s.get("fine", max(j * .4, .015)), near)
            p, n, tag = clip(p, n, tag, f)
        if "bend" in s:
            d, a, w = unit(s["bend"]), unit(s["about"]), s.get("soft", .15); top = np.radians(s["deg"]); at = s["at"]
            p, n, tag = refine(p, n, tag, max(w / 4, .03), lambda x, y: (np.maximum(x @ d, y @ d) > at) & (np.minimum(x @ d, y @ d) < at + w))

            def g(x):                                               # a smooth curve of length w, straight after it
                u = x @ d - at; c = np.clip(u, 0, w); th = top * c / w; r = w / top; rest = u - c
                e = np.cross(a, d)
                off = np.where(u > 0, 1., 0.)[..., None]
                y = (x @ e)[..., None]; base = x - (x @ d)[..., None] * d - y * e
                D = np.cos(th)[..., None] * d + np.sin(th)[..., None] * e; E = -np.sin(th)[..., None] * d + np.cos(th)[..., None] * e
                line = at * d + r * (np.sin(th)[..., None] * d + (1 - np.cos(th))[..., None] * e) + rest[..., None] * D
                return np.where(off > 0, base + line + y * E, x)
            p, n = warp(p, n, g)
        if "crumple" in s:
            k, L = s["crumple"], s["scale"]
            p, n, tag = refine(p, n, tag, L * .45, lambda a, b: np.ones(a.shape[:-1], bool))
            p, n = warp(p, n, lambda x: x + k * np.stack([noise(x / L + 7 * i, seed + i) for i in range(3)], -1))
    return p * big, n, tag
