"""A small kit for building spacecraft out of plain shapes, in metres.

z points away from Earth, y is the direction of flight and x is across it. A material is (colour, kind of surface):
kind 0 is paint, 1 bare metal, 2 crinkled foil, 3 solar cells. The page's shader makes each shine its own way.
"""
import contextlib
import numpy as np

WHITE, OFF, GREY, DARK, BLACK = ("#eceae4", 0), ("#d2d1cb", 0), ("#8f9498", 0), ("#3a3e43", 0), ("#17181b", 0)
SILVER, STEEL, GUN, COPPER = ("#c9ccd0", 1), ("#8d9297", 1), ("#55585d", 1), ("#8a5a3c", 1)
FOIL, SILVERFOIL, BLACKFOIL, AMBER = ("#d9a441", 2), ("#c4c8ce", 2), ("#34353a", 2), ("#b8701f", 2)
CELL, NAVY, BRONZE, BLUE = ("#1c3566", 3), ("#141d3a", 3), ("#7a4a22", 3), ("#2f5aa0", 3)
unit = lambda v: np.array(v, float) / np.linalg.norm(v)


def turn(rx=0, ry=0, rz=0):
    x, y, z = np.radians([rx, ry, rz]); c, s = np.cos, np.sin
    X = np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]])
    Y = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]])
    Z = np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]])
    return Z @ Y @ X


class Model:
    def __init__(self):
        self.p, self.n, self.c, self.s = [], [], [], []
        self.R, self.T = np.eye(3), np.zeros(3)

    @contextlib.contextmanager
    def at(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, flip=None):
        """Everything built inside sits at x, y, z, turned about x, then y, then z. flip mirrors one axis first."""
        old = self.R, self.T
        self.T = self.T + self.R @ np.array([x, y, z], float); self.R = self.R @ turn(rx, ry, rz)
        if flip is not None:
            m = np.eye(3); m[flip, flip] = -1; self.R = self.R @ m
        yield self
        self.R, self.T = old

    def tris(self, p, n, mat):
        p, n = np.asarray(p, float), np.asarray(n, float)
        if np.linalg.det(self.R) < 0:
            p, n = p[:, ::-1], n[:, ::-1]
        col = np.array([int(mat[0][i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
        self.p.append(p @ self.R.T + self.T); self.n.append(n @ self.R.T)
        self.c.append(np.tile(col, (len(p), 1))); self.s.append(np.full(len(p), mat[1]))

    def quad(self, a, b, c, d, mat):
        a, b, c, d = (np.array(v, float) for v in (a, b, c, d)); n = np.cross(b - a, d - a)
        if np.linalg.norm(n) < 1e-12:
            n = np.cross(c - b, d - b)
        n = np.tile(unit(n), (2, 3, 1)); self.tris([[a, b, c], [a, c, d]], n, mat)

    def box(self, w, l, h, mat, x=0, y=0, z=0, top=None, bottom=None, taper=(1, 1)):
        """w along x, l along y, h along z, centred. taper shrinks the +z end."""
        X, Y, Z = w / 2, l / 2, h / 2; u, v = X * taper[0], Y * taper[1]
        c = np.array([[-X, -Y, -Z], [X, -Y, -Z], [X, Y, -Z], [-X, Y, -Z], [-u, -v, Z], [u, -v, Z], [u, v, Z], [-u, v, Z]]) + [x, y, z]
        for f, m in (((0, 3, 2, 1), bottom), ((4, 5, 6, 7), top), ((0, 1, 5, 4), None), ((1, 2, 6, 5), None), ((2, 3, 7, 6), None), ((3, 0, 4, 7), None)):
            self.quad(*c[list(f)], m or mat)

    def revolve(self, prof, mat, seg=32, sharp=28, arc=360):
        """Turn a line of (radius, z) points about z. Go up the outside. Corners over `sharp` degrees stay crisp.
        mat may be a list with one material per piece of the line."""
        prof = [np.array(q, float) for q in prof]; a = np.radians(np.linspace(0, arc, seg + 1)); C, S = np.cos(a), np.sin(a)
        d = [unit(q - p) if np.linalg.norm(q - p) > 1e-9 else np.array([0, 1.]) for p, q in zip(prof, prof[1:])]
        N = [np.array([v[1], -v[0]]) for v in d]
        for i in range(len(d)):
            n0 = N[i]; n1 = N[i]
            if i and N[i - 1] @ N[i] > np.cos(np.radians(sharp)): n0 = unit(N[i - 1] + N[i])
            if i + 1 < len(d) and N[i + 1] @ N[i] > np.cos(np.radians(sharp)): n1 = unit(N[i + 1] + N[i])
            ring = lambda q: np.stack([q[0] * C, q[0] * S, np.full(seg + 1, q[1])], 1)
            A, B, NA, NB = ring(prof[i]), ring(prof[i + 1]), ring(n0), ring(n1); j = np.arange(seg); k = j + 1
            t = [np.stack([A[j], A[k], B[k]], 1)] if prof[i][0] > 1e-9 else []; m = [np.stack([NA[j], NA[k], NB[k]], 1)] if t else []
            if prof[i + 1][0] > 1e-9: t.append(np.stack([A[j], B[k], B[j]], 1)); m.append(np.stack([NA[j], NB[k], NB[j]], 1))
            if t: self.tris(np.concatenate(t), np.concatenate(m), mat[i] if isinstance(mat, list) else mat)

    def cyl(self, r, h, mat, seg=24, r2=None, cap=None, z=0):
        """A closed cylinder (or cone, with r2 at the top) centred on z."""
        r2 = r if r2 is None else r2
        self.revolve([(0, z - h / 2), (r, z - h / 2), (r2, z + h / 2), (0, z + h / 2)], [cap or mat, mat, cap or mat], seg)

    def ball(self, r, mat, seg=20, squash=1, frm=-90, to=90):
        a = np.radians(np.linspace(frm, to, max(4, int(seg * (to - frm) / 360)) + 1))
        self.revolve([(max(r * np.cos(v), 0) if abs(np.cos(v)) > 1e-6 else 0, r * squash * np.sin(v)) for v in a], mat, seg, sharp=60)

    def rod(self, a, b, r, mat, seg=6, r2=None, ends=True):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L
        u = unit(np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0])); old = self.R, self.T
        self.T = self.T + self.R @ ((a + b) / 2); self.R = self.R @ np.stack([u, np.cross(d, u), d], 1)
        if ends: self.cyl(r, L, mat, seg, r2)
        else: self.revolve([(r, -L / 2), (r, L / 2)], mat, seg)
        self.R, self.T = old

    def path(self, pts, r, mat, seg=6):
        for a, b in zip(pts, pts[1:]):
            self.rod(a, b, r, mat, seg)

    def ring(self, r, thick, mat, seg=32, side=6, z=0):
        a = np.radians(np.linspace(0, 360, side + 1)); self.revolve([(r + thick * np.cos(v), z + thick * np.sin(v)) for v in a], mat, seg, sharp=90)

    def dish(self, r, depth, mat, back=None, seg=28, feed=None, feedmat=SILVER, struts=3, rim=None):
        """A reflector opening towards +z, its lowest point at 0."""
        q = np.linspace(0, 1, 8); t = r * .012
        self.revolve([(r * v, depth * v * v) for v in q[::-1]], mat, seg, 60)
        self.revolve([(r * v, depth * v * v - t) for v in q], back or mat, seg, 60)
        self.ring(r, r * .018, rim or back or mat, seg, 4, depth)
        if feed:
            for i in range(struts):
                a = 2 * np.pi * (i + .25) / struts
                self.rod((r * .85 * np.cos(a), r * .85 * np.sin(a), depth * .72), (r * .05 * np.cos(a), r * .05 * np.sin(a), feed), r * .014, feedmat, 5)
            self.cyl(r * .09, r * .22, feedmat, 12, r * .06, z=feed)

    def solar(self, w, l, nx, ny, cell=CELL, back=OFF, frame=SILVER, t=.03, gap=.06, edge=.03, both=False):
        """A flat panel facing +z, w along x and l along y, with nx by ny cells on a frame."""
        self.box(w, l, t, frame, bottom=back)
        e = edge * min(w, l); W, L = (w - 2 * e) / nx, (l - 2 * e) / ny; g = gap * min(W, L) / 2
        for s in ((1, -1) if both else (1,)):
            i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij"); i, j = i.ravel(), j.ravel()
            x0, x1 = -w / 2 + e + i * W + g, -w / 2 + e + (i + 1) * W - g; y0, y1 = -l / 2 + e + j * L + g, -l / 2 + e + (j + 1) * L - g
            z = np.full(len(i), s * (t / 2 + max(w, l) * .0008)); P = lambda x, y: np.stack([x, y, z], 1)
            a, b, c, d = P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)
            q = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); q = q if s > 0 else q[:, ::-1]
            self.tris(q, np.tile([0, 0, float(s)], (len(q), 3, 1)), cell)

    def plate(self, pts, t, mat, back=None):
        """A flat sheet with the outline pts (counter-clockwise, convex), t thick, facing +z."""
        p = np.array(pts, float); k = len(p); up, dn = (np.concatenate([p, np.full((k, 1), s * t / 2)], 1) for s in (1, -1)); i = np.arange(1, k - 1)
        self.tris(np.stack([np.tile(up[0], (k - 2, 1)), up[i], up[i + 1]], 1), np.tile([0, 0, 1.], (k - 2, 3, 1)), mat)
        self.tris(np.stack([np.tile(dn[0], (k - 2, 1)), dn[i + 1], dn[i]], 1), np.tile([0, 0, -1.], (k - 2, 3, 1)), back or mat)
        for j in range(k):
            self.quad(dn[j], dn[(j + 1) % k], up[(j + 1) % k], up[j], mat)

    def truss(self, L, w, h, bays, r, mat, seg=4, diag=True):
        """A box truss along x, centred."""
        c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; X = np.linspace(-L / 2, L / 2, bays + 1)
        for i, (y, z) in enumerate(c):
            v, u = c[(i + 1) % 4]
            self.rod((X[0], y, z), (X[-1], y, z), r, mat, seg, ends=False)
            for b, x in enumerate(X):
                self.rod((x, y, z), (x, v, u), r * .7, mat, seg, ends=False)
                if diag and b < bays:
                    self.rod((x, y, z) if b % 2 else (x, v, u), (X[b + 1], v, u) if b % 2 else (X[b + 1], y, z), r * .6, mat, seg, ends=False)

    def arrays(self):
        return tuple(np.concatenate(x) for x in (self.p, self.n, self.c, self.s))
