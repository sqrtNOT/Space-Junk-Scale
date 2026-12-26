"""Every spacecraft the page draws up close, built by hand from published dimensions and photos. Metres.

z points away from Earth, y is the direction of flight and x is across it.
"""
import numpy as np
from damage import noise
from kit import *

YELLOW, RED, ORANGE = ("#c9962e", 0), ("#a8382c", 0), ("#c9743a", 0)


def hubble():
    """13.2 m long. Light shield and forward shell 3.05 m across, equipment section and aft shroud 4.27 m.
    Two rigid wings of 7.1 x 2.6 m, two 1.3 m dishes on masts, and a 3 m aperture door."""
    m = Model()
    with m.at(rx=-90):                                               # build along z with the open end up, then lay it down
        r, R = 1.525, 2.135
        m.revolve([(R, -6.3), (R, -2.75)], SILVER, 40)
        for z in (-6.2, -5.1, -4.0, -2.8):                           # seams of the aft shroud
            m.ring(R, .03, STEEL, 40, 4, z)
        for a in range(0, 360, 15):
            c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); m.rod((R * c, R * s, -6.2), (R * c, R * s, -2.8), .014, STEEL, 4)
        m.revolve([(1.5, -6.45), (R - .12, -6.42), (R, -6.3)], [GREY, STEEL], 40)
        m.revolve([(0, -6.2), (1.5, -6.2), (1.5, -6.45)], [DARK, GREY], 32)
        for x, y, w, l in ((.7, .5, .8, .5), (-.6, .7, .5, .7), (.1, -.8, 1.1, .4), (-.9, -.3, .35, .6)):
            m.box(w, l, .22, SILVER, x, y, -6.3)
        m.rod((1.75, 0, -6.4), (1.95, 0, -6.85), .13, WHITE, 10, .07)
        # the equipment section: twelve flat bays
        for i in range(12):
            with m.at(rz=30 * i + 15):
                w = 2 * R * np.tan(np.radians(15))
                m.box(.12, w * .97, 1.5, (SILVER, SILVERFOIL, SILVER, STEEL)[i % 4], R * .985, 0, -1.95)
                m.box(.05, w * .66, 1.05, (OFF, SILVER, GREY)[i % 3], R * .985 + .07, 0, -1.95)
        m.ring(R, .05, YELLOW, 40, 4, -2.74); m.ring(R - .02, .05, STEEL, 40, 4, -1.17)
        m.revolve([(R, -1.2), (r, -.95)], SILVERFOIL, 40)
        # forward shell and light shield, wrapped in crinkled silver foil
        m.revolve([(r, -.95), (r, 2.7)], SILVERFOIL, 48); m.revolve([(r + .035, 2.7), (r + .035, 6.55)], SILVERFOIL, 48)
        m.revolve([(r, 2.7), (r + .035, 2.7)], STEEL, 48)
        m.revolve([(r + .035, 6.55), (r - .06, 6.55), (r - .06, 1.5), (0, 1.5)], [STEEL, BLACK, BLACK], 48)
        for z in (.1, 1.4, 2.7, 4.0, 5.3, 6.5):
            m.ring(r + .04, .022, YELLOW if z in (2.7, 6.5) else STEEL, 40, 4, z)
        for a in (20, 70, 110, 160, 200, 250, 290, 340):             # yellow handrails
            c, s = np.cos(np.radians(a)) * (r + .11), np.sin(np.radians(a)) * (r + .11)
            for lo, hi in ((-.6, .9), (1.6, 2.5), (4.2, 6.2)): m.rod((c, s, lo), (c, s, hi), .022, YELLOW, 4)
            C, S = c * (R + .09) / (r + .11), s * (R + .09) / (r + .11)
            for lo in (-5.9, -4.9, -3.8): m.rod((C, S, lo), (C, S, lo + .7), .022, YELLOW, 4)
        for a, z in ((40, 5.2), (130, 4.6), (215, 5.0), (320, 2.0)):  # magnetometers and small boxes
            with m.at(rz=a):
                m.box(.25, .4, .5, SILVERFOIL, r + .15, 0, z)
        for a in (48, 90, 132):                                      # star tracker shades
            with m.at(rz=a):
                m.box(.5, .55, .7, BLACK, r + .08, 0, -.55)
        # aperture door: flat at the hinge, round at the tip, held open past a right angle
        with m.at(0, r + .1, 6.6, rx=68):
            a = np.radians(np.linspace(0, 180, 17)); m.plate([(-r, .05), (r, .05)] + [(r * np.cos(v), 1.75 + r * np.sin(v)) for v in a], .07, WHITE, OFF)
            m.box(2.7, .22, .16, STEEL, 0, .12, .05); m.box(.3, .3, .2, STEEL, 0, 3.25, .06)
        m.rod((-1.2, r + .05, 6.5), (1.2, r + .05, 6.5), .07, STEEL, 8)
        # solar wings: two panels each, either side of a boom, turned a little towards the Sun
        for f in (None, 0):
            with m.at(flip=f):
                m.rod((r, 0, .15), (4.95, 0, .15), .1, SILVER, 8)
                with m.at(3.55, 0, .15, rx=90):
                    with m.at(rx=-28):
                        m.box(2.75, .42, .1, SILVER)
                        for y in (-2.0, 2.0):
                            with m.at(0, y, 0):
                                m.solar(2.62, 3.35, 6, 3, ("#15161b", 3), GREY, ("#b7a88e", 0), .06, .05, .012)
        for f in (None, 1):                                          # high-gain antennas, front and back
            with m.at(flip=f):
                m.rod((0, r, -.7), (0, r + 3.5, .5), .06, OFF, 8); m.cyl(.16, .3, SILVERFOIL, 10, z=-.7)
                with m.at(0, r + 3.6, .55, rx=-62):
                    m.box(.3, .3, .3, SILVER)
                    with m.at(z=.18):
                        m.dish(.66, .2, GREY, DARK, 28, .5, SILVER)
    return m


def iss():
    """109 m across the truss. Eight wings of 35 x 12 m, six of them with a newer roll-out array on top."""
    m = Model(); T = 4.6
    with m.at(z=T):
        m.truss(94, 4.2, 3.6, 34, .16, STEEL, 4)
        m.box(88, 1.7, 1.5, SILVERFOIL)
        rng = np.random.default_rng(4)
        for i in range(46):                                          # equipment along the truss
            x = rng.uniform(-31, 31); m.box(rng.uniform(.8, 2.2), rng.uniform(.7, 1.4), rng.uniform(.6, 1.2), [OFF, SILVER, GREY, SILVERFOIL][i % 4], x, rng.choice([-1.9, 1.9]), rng.uniform(-1.2, 1.2))
        for s in (-1, 1):
            m.rod((s * 28.5, 0, 0), (s * 30.5, 0, 0), 1.9, SILVER, 20)
            for x, twin in ((34.5, 0), (49, 1)):
                m.box(3.4, 3.6, 3.4, SILVERFOIL, s * x * .985, 0, 0)
                for w in (-1, 1):
                    with m.at(s * x, 0, 0, flip=1 if w < 0 else None):
                        with m.at(ry=s * 14):
                            m.box(10.6, .7, .6, SILVER, 0, 3.0, 0)
                            m.rod((0, 2.4, 0), (0, 36.3, 0), .38, GREY, 6)
                            for b in (-1, 1):
                                with m.at(b * 2.95, 19.6, 0):
                                    m.solar(4.55, 32.4, 4, 41, BRONZE, ("#b98a58", 0), ("#c99a52", 0), .05, .07, .012)
                            m.box(10.6, .5, .3, SILVER, 0, 36.1, 0)
                            if (s, twin, w) not in ((-1, 0, 1), (1, 1, 1)):   # the roll-out arrays cover part of the old ones
                                with m.at(0, 3.3, .7, rx=6):
                                    for e in (-3, 3): m.rod((e, 0, 0), (e, 18.6, 0), .1, OFF, 5)
                                    with m.at(0, 9.4, .06):
                                        m.solar(5.9, 18.2, 6, 26, NAVY, ("#5d4a38", 0), DARK, .04, .06, .01)
                with m.at(s * x, -2, -1.8):                           # radiators of the power modules
                    with m.at(0, -7.2, -.6, rx=6):
                        for j in range(7): m.box(3.3, 1.75, .08, WHITE, 0, (j - 3) * 1.86)
            for i in (-1, 0, 1):                                     # the big radiators, eight folds each, trailing behind
                with m.at(s * (14.5 + i * 3.7), -2.2, -.6):
                    m.rod((0, 0, 0), (0, -22.8, 0), .12, GREY, 5)
                    for j in range(8):
                        with m.at(0, -1.6 - j * 2.86, .12, rx=4 if j % 2 else -4): m.box(3.35, 2.76, .09, WHITE)

    def module(x, y, z, dia, L, along="y", mat=OFF, bands=2, end=None):
        r = dia / 2
        with m.at(x, y, z, **{"y": dict(rx=-90), "x": dict(ry=90), "z": {}}[along]):
            h = L / 2; c = min(.8, L * .12)
            m.revolve([(0, -h), (r * .55, -h), (r, -h + c), (r, h - c), (r * .55, h), (0, h)], [GREY, end or mat, mat, end or mat, GREY], 28)
            for i in range(bands):
                m.ring(r + .02, .07, STEEL, 28, 4, -h + c + (L - 2 * c) * (i + .5) / bands)
            for a in (45, 135, 225, 315):
                C, S = np.cos(np.radians(a)) * (r + .1), np.sin(np.radians(a)) * (r + .1); m.rod((C, S, -h + c), (C, S, h - c), .045, YELLOW, 4)
    module(0, 0, 0, 4.3, 8.5, mat=SILVER, bands=3); module(0, 7.8, 0, 4.4, 6.7, bands=3); module(0, -7.3, 0, 4.5, 5.5)
    m.box(1.2, 1.2, 2.6, SILVERFOIL, 0, 0, 2.7)
    module(5.9, 8.6, 0, 4.5, 6.9, "x", SILVER, 3); module(-8.0, 8.6, 0, 4.4, 11.2, "x", SILVER, 4); module(-6.2, 8.6, 3.7, 4.4, 4.2, "z", SILVER, 1)
    m.box(5.2, 5, 3.6, OFF, -16.4, 8.6, -.7); m.box(4.4, 1.2, .9, FOIL, -16.4, 8.6, 1.6); m.rod((-13.6, 10.4, 1), (-20.5, 12.5, 2.6), .18, OFF)
    module(-5.7, -7.3, 0, 4.4, 6.7, "x"); module(-10.6, -7.3, 0, 3.0, 3.2, "x", OFF, 1); module(4.9, -7.3, 0, 4.0, 3.2, "x", SILVER, 1)
    module(0, -7.3, -4.2, 4.3, 3.6, "z", OFF, 1)                      # Leonardo and a cargo ship below
    with m.at(-5.6, -7.3, -2.2, rx=180): m.revolve([(1.4, 0), (1.35, .7), (.8, 1.45), (0, 1.5)], [OFF, NAVY, OFF], 6)   # Cupola
    with m.at(0, -10.9, 0, rx=90): m.revolve([(1.1, -1), (.75, 1)], DARK, 20)
    module(0, -18.2, 0, 4.1, 12.4, mat=("#c9c4b4", 0), bands=4); module(0, -24.9, 0, 2.6, 1.6, mat=GREY, bands=1)
    module(0, -28.2, 0, 2.9, 5, mat=("#d6d2c4", 0), bands=2); module(0, -34, 0, 4.15, 7.6, mat=("#d6d2c4", 0), bands=3)
    for s in (-1, 1):                                                # Zvezda's own wings
        with m.at(s * 8.6, -34.6, 0, ry=s * 8):
            m.solar(12, 3.3, 24, 5, BLUE, GREY, OFF, .05, .08, .02)
        m.rod((s * 2, -34.6, 0), (s * 3, -34.6, 0), .15, GREY)
    module(0, -25.4, -7.6, 4.2, 12.6, "z", ("#d6d2c4", 0), 4)
    for s in (-1, 1):                                                # Nauka's wings
        m.rod((s * 2, -25.4, -9.5), (s * 4, -25.4, -9.5), .15, GREY)
        with m.at(s * 9.2, -25.4, -9.5, rx=20): m.solar(10.4, 2.9, 20, 4, BLUE, GREY, OFF, .05, .08, .02)
    with m.at(0, -25.4, -15.6): m.ball(1.65, ("#d6d2c4", 0), 20)       # Prichal
    module(0, -25.4, 3.2, 2.5, 4.2, "z", ("#c9c4b4", 0), 1); module(0, -14.6, -4.6, 2.3, 5.6, "z", ("#c9c4b4", 0), 1)

    def soyuz(x, y, z, along):
        with m.at(x, y, z, **along):
            m.ball(1.13, ("#8f917f", 0), 16); m.cyl(1.0, 2.2, ("#6f7466", 0), 18, .8, z=2.0 - .4); m.cyl(1.36, 2.6, ("#8f917f", 0), 18, 1.1, z=4)
            for s in (-1, 1):
                with m.at(s * 3.6, 0, 4.2, rx=90): m.solar(4.2, 1.5, 8, 2, BLUE, GREY, OFF, .04, .08, .02)
    soyuz(0, -39.3, 0, dict(rx=90)); soyuz(0, -14.6, -8.6, dict(rx=180)); soyuz(0, -25.4, 6.6, {})
    with m.at(0, 11.9, 0, rx=-90):                                    # Dragon, nose to the station
        m.cyl(.8, 1.2, DARK, 20); m.revolve([(0, .6), (.95, .6), (2, 4.2), (2, 7.8), (0, 7.8)], [OFF, WHITE, WHITE, DARK], 28)
        with m.at(0, 0, 6): m.revolve([(2.02, -1.7), (2.02, 1.7)], NAVY, 28, arc=180)
    m.path([(1.6, 2.6, 2.8), (3.2, 5.6, 9.6), (7.4, 12.8, 9.2), (7.6, 14.4, 7.2)], .19, OFF, 8)   # robot arm
    return m


def tiangong():
    """Core module 16.6 m, two labs of 17.9 m, lab wings 55 m from tip to tip, with a cargo ship behind and a crew ship in front."""
    m = Model(); W = ("#e6e4dc", 0); BROWN = ("#33222a", 3); BACK = ("#8a4a34", 0)

    def body(prof, mat=W, bands=()):
        m.revolve(prof, mat, 28)
        for r, z in bands: m.ring(r + .02, .06, STEEL, 28, 4, z)

    def wing(L, w, nx, ny):                                          # two blankets beside a mast, along +y from 0
        m.rod((0, 0, 0), (0, L, 0), .13, GREY, 6)
        for s in (-1, 1):
            with m.at(s * (w / 4 + .12), L / 2, 0): m.solar(w / 2 - .15, L, nx, ny, BROWN, BACK, ORANGE, .05, .08, .015)
        for y in (0, L): m.box(w + .3, .25, .2, SILVER, 0, y)
    m.ball(1.45, W, 24)                                              # the hub all five docking ports share
    with m.at(rx=90):                                                # Tianhe runs back from the hub
        body([(.9, .9), (1.4, 1.6), (1.4, 6.3), (2.1, 7.4), (2.1, 14.0), (1.6, 14.9), (0, 14.9)], [W, W, W, W, GREY, GREY], ((1.4, 2.6), (1.4, 5.2), (2.1, 8.6), (2.1, 11), (2.1, 13.4)))
        m.rod((0, 1.6, 3), (0, 1.9, 6.8), .12, GREY)
        with m.at(z=15.2):                                           # Tianzhou, the cargo ship
            body([(.8, 0), (1.67, 1.0), (1.67, 6.7), (1.4, 7.0), (1.4, 10.2), (0, 10.2)], [GREY, W, GREY, W, GREY], ((1.67, 2.6), (1.67, 5)))
            for s in (-1, 1):
                with m.at(s * 1.5, 0, 8.6, ry=-90 * s, rz=-90 * s): wing(6.2, 1.9, 2, 12)
    for s in (-1, 1):                                                # Tianhe's wings, 12.6 m each
        with m.at(s * 1.5, -5.3, 0, rz=-90 * s): m.rod((0, 0, 0), (0, 1.2, 0), .2, SILVER)
        with m.at(s * 2.7, -5.3, 0, rz=-90 * s): wing(12.6, 3.4, 4, 26)
        with m.at(ry=90 * s):                                        # the labs
            body([(.9, .9), (1.6, 1.9), (2.1, 2.4), (2.1, 10.9), (1.4, 11.6), (1.4, 15.2), (.9, 15.6), (0, 15.6)], [GREY, W, W, GREY, W, GREY, GREY], ((2.1, 3.6), (2.1, 6.6), (2.1, 9.6), (1.4, 13.4)))
            for z in (4.4, 7.6): m.box(1.6, 1.1, 1.4, OFF, 0, 2.05, z)
            m.cyl(.5, 3.2, SILVERFOIL, 10, z=17.0)
        with m.at(s * 18.2, 0, 0):
            m.box(1.2, 2.2, 1.2, SILVER)
            for f in (None, 1):
                with m.at(flip=f):
                    with m.at(0, 1.1, 0): m.rod((0, 0, 0), (0, 1.4, 0), .2, SILVER)
                    with m.at(0, 2.5, 0): wing(25, 4.1, 4, 44)
        with m.at(s * 6, 0, 0): m.path([(0, 0, 2.1), (s * 1.6, .8, 3.0), (s * 4.4, .4, 2.3)], .1, OFF)
    with m.at(rx=-90):                                               # Shenzhou in front
        G = ("#9aa094", 0)
        body([(.6, 1.5), (1.12, 2.0), (1.12, 4.0), (.8, 4.4), (1.25, 6.4), (1.4, 6.6), (1.4, 9.2), (0, 9.2)], [GREY, G, G, ("#75756a", 0), W, W, DARK])
        for s in (-1, 1):
            with m.at(s * 1.35, 0, 8, ry=90 * s, rz=-90 * s): wing(6.6, 2.0, 2, 12)
        with m.at(z=9.2): m.cyl(.3, .5, GUN, 16, .55, z=.2)
    return m


def flat_body(m, w, l, h, panels, top):
    """The underside of a Starlink: phased-array panels, two small dishes and a dark film."""
    m.box(w, l, h, SILVER, top=top, bottom=DARK)
    nx, ny = panels
    for i in range(nx):
        for j in range(ny):
            m.box(w / nx * .86, l / ny * .74, .03, ("#5b6066", 0), (i + .5) / nx * w - w / 2, ((j + .5) / ny - .5) * l * .8, -h / 2 - .02)


def starlink():
    """v1.5: a body of 2.8 x 1.3 m, with one array of 8.1 x 2.8 m standing up from its long side like a sail."""
    m = Model(); flat_body(m, 1.3, 2.8, .2, (2, 2), SILVERFOIL); rng = np.random.default_rng(2)
    for i in range(16):
        m.box(*rng.uniform([.12, .2, .06], [.36, .6, .16]), [SILVER, DARK, STEEL, OFF][i % 4], rng.uniform(-.45, .3), rng.uniform(-1.15, 1.15), .14)
    for y in (-.9, -.3, .4, 1.0): m.path([(-.6, y, .12), (.1, y + .1, .17), (.5, y - .15, .12)], .02, STEEL, 5)
    for y in (-1.25, 1.25):
        m.cyl(.13, .24, GUN, 14, z=.2)
        with m.at(.2, y, -.24, rx=180): m.dish(.22, .06, OFF, GREY, 20, .16)
    for y in (-.8, .8): m.rod((.6, y, .08), (.68, y, .42), .04, SILVER)
    with m.at(.7, 0, .42):
        for i in range(12):                                          # twelve folds, seen edge-on as a slight zigzag
            with m.at(0, 0, (i + .5) * .672, ry=90 + (1.5 if i % 2 else -1.5)): m.solar(.655, 2.8, 2, 12, BLUE, ("#9aa3b3", 0), OFF, .02, .05, .02)
        for y in (-1.0, 1.0): m.rod((-.03, y, 0), (-.03, y, 8.05), .02, OFF, 4)
    return m


def starlink_v2():
    """V2 Mini: a body of 4.1 x 2.7 m between two arrays of 12.8 x 4.1 m."""
    m = Model(); flat_body(m, 2.7, 4.1, .28, (2, 3), BLACKFOIL); rng = np.random.default_rng(3)
    for i in range(26):
        m.box(*rng.uniform([.2, .25, .08], [.6, .8, .22]), [SILVER, SILVERFOIL, STEEL, DARK][i % 4], rng.uniform(-1, 1), rng.uniform(-1.7, 1.7), .18)
    for y in (-1.2, 0, 1.3): m.path([(-1.2, y, .16), (0, y + .15, .24), (1.2, y - .1, .16)], .03, STEEL, 5)
    for x, y in ((-.9, -1.75), (.9, 1.75), (.9, -1.75)):
        with m.at(x, y, -.3, rx=180): m.dish(.3, .08, OFF, GREY, 22, .22)
    for s in (-1, 1):
        for y in (-1.6, 1.6): m.rod((s * 1.3, y, 0), (s * 2.35, y * .35, .05), .05, SILVER); m.rod((s * 2.35, y * .35, .05), (s * 2.9, y, .05), .05, SILVER)
        with m.at(s * 2.9, 0, .05):
            for i in range(16):
                with m.at(s * (i + .5) * .8, 0, 0, ry=1.5 if i % 2 else -1.5): m.solar(.78, 4.1, 2, 14, BLUE, ("#9aa3b3", 0), OFF, .025, .05, .02)
            for y in (-1.4, 1.4): m.rod((0, y, -.03), (s * 12.75, y, -.03), .025, OFF, 4)
    return m


def wings(m, x, z, n, w, l, nx, ny, tilt=0, boom=.8, cell=CELL, back=OFF, gap=.05, r=.05):
    """A wing on each side: n panels in a row, each w along the wing and l across it."""
    for s in (-1, 1):
        with m.at(s * x, 0, z, rx=tilt):
            m.rod((0, 0, 0), (s * boom * .4, 0, 0), r * 1.8, SILVER, 8)
            for e in (-1, 1): m.rod((s * boom * .4, 0, 0), (s * boom, e * l * .36, 0), r, OFF, 6)
            for i in range(n):
                with m.at(s * (boom + (i + .5) * w + i * gap), 0, 0): m.solar(w, l, nx, ny, cell, back, SILVER, .035, .07, .02)
                for e in (-.3, .3):
                    if i: m.box(gap * 1.6, .08, .06, STEEL, s * (boom + i * w + (i - .5) * gap), e * l)


def oneweb():
    """150 kg, about a metre across: a gold-edged box, ridged antennas on the Earth side, two dishes and two wings."""
    m = Model()
    m.box(.95, .95, 1.1, AMBER, taper=(.86, .86))
    for a in range(4):                                               # silver radiators framed in gold
        with m.at(rz=90 * a):
            with m.at(0, -.447, .02, rx=-3.5): m.box(.74, .02, .9, ("#b9aca0", 1)); m.rod((-.3, -.02, .1), (.3, -.02, -.05), .012, DARK, 5)
    with m.at(0, 0, -.6):
        for i in range(16):                                          # the ridges
            with m.at(0, (i - 7.5) * .062, -.06, rx=24): m.box(.9, .012, .2, SILVER)
        m.box(1.0, 1.02, .05, FOIL)
    for s in (-1, 1):
        m.path([(s * .3, .3, -.6), (s * .42, .34, -.95)], .03, STEEL)
        with m.at(s * .42, .36, -.98, rx=180, ry=s * 14): m.dish(.24, .08, OFF, GREY, 22, .2)
    m.cyl(.1, .12, GUN, 14, z=.6)
    wings(m, .46, .05, 2, .78, .92, 6, 7, 35, .5, CELL, DARK, .03, .025)
    return m


def leo_broadband():
    """Kuiper and the other new internet satellites: a gold foil body with flat phased arrays facing Earth, and two wings on booms."""
    m = Model()
    m.box(1.5, 1.1, 1.9, FOIL, taper=(.8, .7), top=SILVERFOIL)
    for x in (-.36, .36):
        for y in (-.26, .26): m.box(.62, .44, .06, ("#c9c7c0", 0), x, y, -.98)
    m.box(1.56, 1.16, .05, DARK, 0, 0, -.94)
    for y in (-1, 1):
        with m.at(0, y * .47, 0, rx=y * 5): m.box(1.0, .03, 1.2, SILVER); m.box(.9, .035, .4, OFF, 0, y * .01, .3); m.box(.5, .04, .3, DARK, .1, y * .01, -.3)
    for s in (-1, 1):
        with m.at(s * .5, .5, -1.0, rx=160): m.dish(.24, .07, OFF, GREY, 22, .2)
        m.cyl(.09, .2, GUN, 12, z=1.02); m.rod((s * .4, -.3, .9), (s * .4, -.3, 1.25), .05, BLACK, 8)
    wings(m, .68, .1, 2, 1.45, 1.6, 7, 8, 30, 1.3, BLUE, DARK, .03, .035)
    return m


def iridium():
    """The first Iridiums: a three-sided body about 4 m tall with three silvered antenna panels, and two wings."""
    m = Model(); h = 3.6; r = .62
    m.revolve([(0, -h / 2), (r, -h / 2), (r, h / 2), (0, h / 2)], [DARK, SILVERFOIL, SILVER], 3, 20)
    for a in range(3):
        with m.at(rz=120 * a + 60):
            with m.at(.36, 0, h / 2 - .55 - .9, ry=0):
                m.box(.05, .8, 2.3, ("#cfc3b2", 1), 0, 0, .3)
                for i in range(5):
                    for j in range(3): m.box(.06, .2, .34, STEEL, .01, (j - 1) * .25, (i - 2) * .44 + .3)
            m.rod((.3, 0, -h / 2 + .6), (1.15, 0, -h / 2 + .2), .02, STEEL)     # mission antennas, hinged out like petals
            with m.at(.32, 0, -h / 2 + .95, ry=38):
                m.box(.04, .86, 1.86, SILVER, 0, 0, -.93)
                for i in range(8):
                    for j in range(5): m.box(.05, .1, .15, ("#b7a58c", 1), .012, (j - 2) * .16, -.93 + (i - 3.5) * .22)
    for a in range(4):                                               # gateway dishes underneath
        with m.at(.3 * np.cos(a * 1.57 + .5), .3 * np.sin(a * 1.57 + .5), -h / 2 - .12, rx=180): m.dish(.2, .06, OFF, GREY, 18, .15)
    m.cyl(.3, .24, AMBER, 12, z=-h / 2 - .02)
    wings(m, .3, h / 2 - .1, 2, 1.55, 1.25, 10, 8, 40, .75, NAVY, GREY, .04, .03)
    return m


def navsat():
    """GPS, Galileo and BeiDou: a foil box with a deck of helical antennas facing Earth, and two wings."""
    m = Model()
    m.box(2.0, 1.9, 1.9, FOIL, top=SILVERFOIL, bottom=OFF)
    for s in (-1, 1):
        m.box(.04, 1.5, 1.3, OFF, s * 1.02, 0, .1); m.box(1.2, .04, 1.0, SILVER, 0, s * .97, .2)
        with m.at(s * .7, .3, 1.15): m.cyl(.1, .4, WHITE, 12)
    m.cyl(.32, .5, GUN, 20, .2, z=1.1)
    m.cyl(.8, .1, SILVER, 28, z=-1.0)
    for i in range(12):
        R, a = (.28, i * np.pi / 2) if i < 4 else (.72, (i - 4) * np.pi / 4)
        with m.at(R * np.cos(a), R * np.sin(a), -1.3): m.cyl(.085, .6, WHITE, 12, .07); m.cyl(.13, .06, STEEL, 12, z=.3)
    m.rod((.85, -.8, -.9), (1.2, -1.7, -1.7), .04, STEEL)
    with m.at(1.2, -1.75, -1.8): m.cyl(.15, .5, WHITE, 14)
    with m.at(-.8, .8, -1.1): m.rod((0, 0, 0), (0, 0, -1.1), .05, OFF, 8)
    wings(m, 1.0, .1, 3, 1.75, 1.9, 9, 10, 35, 1.2, CELL, OFF, .05, .05)
    return m


def comsat():
    """A television satellite in geostationary orbit: a tall body with four big reflectors and long wings, 30 m or more in all."""
    m = Model()
    m.box(2.3, 2.1, 4.6, BLACKFOIL, top=SILVERFOIL, bottom=SILVERFOIL)
    for s in (-1, 1):
        m.box(.05, 1.96, 4.2, ("#c6ccd2", 1), s * 1.17, 0, 0)          # mirrored radiators
        for i in range(1, 5): m.box(.06, 1.98, .03, STEEL, s * 1.17, 0, -2.1 + i * .84)
        m.box(1.9, .05, 1.5, SILVERFOIL, 0, s * 1.05, -.2); m.box(.7, .3, .5, GREY, -.5, s * 1.1, 1.6); m.box(.5, .2, .8, AMBER, .6, s * 1.1, -1.7)
        for z, r in ((-.9, 1.25), (1.3, 1.1)):                          # reflectors folded out on arms, looking at Earth
            m.rod(((.5 if z > 0 else -.5), s * 1.05, z + .5), ((.5 if z > 0 else -.5), s * (1.4 + r * .5), z + .75), .06, DARK, 8)
            with m.at((.5 if z > 0 else -.5), s * (1.5 + r), z + .5, rx=180 - s * 24):
                m.dish(r, r * .22, ("#c9cbc8", 0), ("#4a4d50", 0), 32)
    with m.at(0, 0, -2.3):                                             # the Earth deck: feed horns on a small tower
        m.box(1.1, 1.0, .9, BLACKFOIL, 0, 0, -.45, bottom=SILVERFOIL)
        for x in (-.8, .8):
            for y in (-.7, 0, .7):
                with m.at(x, y, -.25, rx=180): m.cyl(.1, .5, SILVER, 14, .22)
        for x in (-.3, .3):
            with m.at(x, 0, -1.15, rx=180): m.cyl(.1, .5, OFF, 14, .24)
    with m.at(0, 0, 2.3): m.cyl(.25, .3, STEEL, 20); m.revolve([(.16, .15), (.2, .4), (.42, 1.0), (.4, 1.0), (.15, .4)], GUN, 24)
    wings(m, 1.17, 0, 4, 3.1, 2.4, 14, 10, 40, 2.6, CELL, ("#2c2e33", 0), .08, .07)
    return m


def one_wing():
    """An Earth-watching satellite with a single wing, like the NOAA, SPOT and SDA types."""
    m = Model()
    m.box(1.7, 3.2, 1.7, SILVERFOIL, bottom=OFF); m.box(1.74, .9, 1.74, FOIL, 0, -.9); m.box(1.5, .5, 1.5, STEEL, 0, 1.85)
    for i in range(4): m.box(.05, .5, 1.1, OFF, -.88, -1.2 + i * .72, .1)
    for y, r in ((-1.1, .3), (-.2, .22)):
        with m.at(-.2, y, -1.1): m.cyl(r, .6, WHITE, 24); m.cyl(r * .85, .02, BLACK, 24, z=-.31)
    with m.at(.35, .75, -.95, rx=180): m.dish(.42, .13, OFF, GREY, 26, .34)
    m.box(1.2, 2.0, .06, ("#b9b4a5", 0), 0, .6, .9)
    for x, y in ((-.6, -1.2), (.5, 1.1), (-.5, 1.2)):
        m.rod((x, y, -.8), (x, y, -1.7), .025, STEEL)
    m.cyl(.14, .3, GUN, 14, z=1.0)
    m.rod((.85, -1.2, .3), (2.1, -1.2, .3), .08, SILVER, 8)
    with m.at(2.1, -1.2, .3, ry=0, rx=35):
        for i in range(3):
            with m.at(.95 + i * 1.86, 0, 0): m.solar(1.8, 2.6, 9, 13, CELL, OFF, SILVER, .04, .07, .02)
            if i: m.box(.12, .1, .07, STEEL, i * 1.86 + .02, .8); m.box(.12, .1, .07, STEEL, i * 1.86 + .02, -.8)
    return m


def sar():
    """An ICEYE radar satellite: a 3.2 m antenna slab with solar panels folded out beside it."""
    m = Model()
    m.box(.4, 3.2, .06, SILVER, 0, 0, -.32, bottom=("#d9d6cc", 0))
    for i in range(20): m.box(.36, .13, .02, ("#a9a69c", 0), 0, (i - 9.5) * .158, -.36)
    m.box(.42, .62, .52, FOIL); m.box(.3, .4, .06, SILVER, 0, 0, .28)
    for i in range(5):
        with m.at(.2, (i - 2) * .64, -.26, ry=-62):
            with m.at(.36, 0, 0): m.solar(.62, .56, 6, 5, NAVY, GREY, STEEL, .02, .08, .03)
    for y in (-1.2, 1.2): m.rod((0, y, -.3), (0, y * .2, .1), .015, STEEL)
    m.rod((-.1, 0, -.3), (-.12, 0, -1.1), .025, OFF); m.box(.1, .2, .06, OFF, -.12, 0, -1.12)
    return m


def cubesat():
    """A three-unit CubeSat, 10 x 10 x 34 cm, with cells on its sides and tape-measure antennas."""
    m = Model(); a, h = .1, .34
    m.box(a * .97, a * .97, h * .985, DARK, top=SILVER, bottom=SILVER)
    for x in (-1, 1):
        for y in (-1, 1): m.box(.0085, .0085, h, SILVER, x * a * .47, y * a * .47)
    for z in (-h / 2 + .003, -h / 6, h / 6, h / 2 - .003): 
        for s in (-1, 1): m.box(a, .003, .005, SILVER, 0, s * a / 2, z); m.box(.003, a, .005, SILVER, s * a / 2, 0, z)
    for i in range(4):
        with m.at(rz=90 * i):
            with m.at(0, -a / 2, 0, rx=90):
                m.solar(.08, .322, 2, 8, NAVY if i % 2 else CELL, DARK, ("#24462f", 0) if i != 2 else DARK, .0025, .06, .03)
    with m.at(z=-h / 2):
        m.cyl(.034, .012, BLACK, 28, z=-.004); m.ring(.036, .003, STEEL, 28, 4, -.008)
    for i in range(4):
        with m.at(z=h / 2, rz=90 * i + 45): m.box(.17, .0055, .0012, YELLOW, .13, 0, .004)
    return m


def smallsat():
    """A boxy satellite of 50 to 500 kg with cells fixed to its sides."""
    m = Model(); a, h = .8, 1.0
    m.box(a, a, h, SILVERFOIL, top=FOIL, bottom=OFF)
    for i in range(4):
        with m.at(rz=90 * i):
            with m.at(0, -a / 2 - .02, .02, rx=90): m.solar(.72, .9, 8, 10, CELL, GREY, SILVER, .025, .08, .02)
            m.box(.05, .05, h + .06, SILVER, a / 2, a / 2)
    m.box(.86, .86, .03, SILVER, 0, 0, h / 2 + .02); m.box(.62, .62, .03, FOIL, 0, 0, h / 2 + .04)
    with m.at(.18, .16, -h / 2 - .14): m.cyl(.17, .3, DARK, 26); m.ring(.17, .012, SILVER, 26, 4, -.15); m.cyl(.14, .01, ("#101a2a", 1), 24, z=-.153)
    with m.at(-.2, -.2, -h / 2 - .05, rx=180): m.dish(.15, .05, OFF, GREY, 22, .13)
    for x, y in ((-.3, .3), (.32, -.3)): m.cyl(.04, .08, OFF, 12); m.rod((x, y, -h / 2), (x, y, -h / 2 - .2), .03, WHITE, 8)
    m.cyl(.22, .06, STEEL, 28, z=h / 2 + .08); m.cyl(.17, .02, DARK, 28, z=h / 2 + .115)
    for x, y in ((.3, .3), (-.3, -.3)): m.rod((x, y, h / 2), (x * 1.25, y * 1.25, h / 2 + .55), .007, STEEL, 5)
    return m


def drum():
    """TIROS, Strela and the many small spin-stabilised satellites: an 18-sided drum covered in cells, 1.07 m across."""
    m = Model(); r, h, k = .53, .56, 18; w = 2 * r * np.tan(np.pi / k)
    m.revolve([(0, -h / 2), (r * .97, -h / 2), (r * .97, h / 2), (r * .55, h / 2 + .09), (0, h / 2 + .09)], [OFF, GREY, NAVY, SILVER], k, 5)
    for i in range(k):
        with m.at(rz=360 / k * (i + .5)):
            with m.at(r * .985, 0, .02, rz=90, rx=90): m.solar(w * .96, h * .84, 3, 9, CELL if i % 3 else BLUE, GREY, SILVER, .012, .10, .02)
            m.box(.03, .05, .05, RED if i % 3 == 0 else STEEL, r, 0, -h / 2 - .01)
    m.ring(r, .012, SILVER, 36, 4, h / 2 - .005); m.ring(r, .016, OFF, 36, 4, -h / 2 + .02)
    for a in (.4, 2.5): 
        with m.at(.28 * np.cos(a), .28 * np.sin(a), -h / 2 - .06): m.cyl(.065, .14, DARK, 18); m.cyl(.05, .01, BLACK, 18, z=-.075)
    m.cyl(.1, .05, STEEL, 20, z=-h / 2 - .02)
    for i in range(4):
        a = i * np.pi / 2 + .3; m.rod((.12 * np.cos(a), .12 * np.sin(a), -h / 2), (.62 * np.cos(a), .62 * np.sin(a), -h / 2 - .34), .006, STEEL, 5)
    m.rod((0, 0, h / 2 + .09), (0, 0, h / 2 + .55), .008, STEEL, 5)
    return m


def drum_tall():
    """Intelsat IV, SBS, Meteor and other tall spinners: a 2.4 m drum of dark cells, with dishes on a mast that stands still."""
    m = Model(); r, h = 1.19, 2.8
    m.revolve([(0, -h / 2), (r * .98, -h / 2), (r * .98, h / 2), (0, h / 2)], [SILVERFOIL, NAVY, SILVERFOIL], 40)
    for lo, hi in ((-h / 2 + .04, -.06), (.06, h / 2 - .04)):
        k = 40
        for i in range(k):
            with m.at(rz=360 / k * (i + .5)):
                with m.at(r * .992, 0, (lo + hi) / 2, rz=90, rx=90): m.solar(2 * r * np.tan(np.pi / k), hi - lo, 2, 10, NAVY if i % 5 else CELL, GREY, DARK, .012, .05, .003)
    for z in (-h / 2, 0, h / 2): m.ring(r, .03, SILVER, 40, 4, z)
    m.revolve([(0, -h / 2 - .25), (.3, -h / 2 - .25), (.16, -h / 2)], [BLACK, GUN], 20)
    with m.at(z=h / 2):
        m.cyl(.75, .3, AMBER, 28, z=.15); m.cyl(.2, 2.0, AMBER, 12, .1, z=1.2)
        for s, z, R in ((1, 1.0, .62), (-1, 1.0, .62)):
            m.rod((0, 0, z - .3), (s * .72, -.1, z), .035, FOIL)
            with m.at(s * .8, -.15, z, rx=72): m.dish(R, .17, OFF, ("#6a5236", 0), 28, .5, AMBER)
        for x, z in ((-.14, 2.2), (.14, 2.35)):
            with m.at(x, -.1, z, rx=78): m.cyl(.06, .4, SILVER, 14, .15)
        m.rod((0, 0, 2.1), (0, 0, 2.75), .02, STEEL)
    return m


def nozzle(m, throat, exit_, L, mat, z=0, seg=32, inner=DARK):
    """A bell opening downwards from z."""
    v = np.linspace(0, 1, 9); r = throat + (exit_ - throat) * (1 - (1 - v) ** 1.9)
    m.revolve([(b, z - a * L) for a, b in zip(v, r)][::-1], mat, seg, 60)
    m.revolve([(b * .96, z - a * L) for a, b in zip(v, r)], inner, seg, 60); m.ring(exit_, exit_ * .02, mat, seg, 4, z - L)


def stage_kosmos():
    """The second stage of the Kosmos-3M, the most common dead rocket stage up there: 2.4 m across, with four small tanks outside."""
    m = Model(); r = 1.2; K = ("#7d8288", 0)
    with m.at(rx=-90):
        m.revolve([(.6, -2.0), (r, -1.75), (r, 2.0), (r * .93, 2.12), (.5, 2.3), (0, 2.34)], [GREY, K, STEEL, SILVER, SILVER], 40)
        m.revolve([(0, -1.7), (.6, -1.7), (.6, -2.0)], [DARK, GREY], 28)
        for z in (-1.7, -.55, .1, 1.35, 1.98): m.ring(r, .03, STEEL, 40, 4, z)
        for i in range(24):                                          # the white and grey checks near the top
            if i % 2 == 0:
                with m.at(rz=15 * i): m.box(.02, 2 * r * np.tan(np.radians(7.5)), .3, OFF, r, 0, 1.82)
            else:
                with m.at(rz=15 * i): m.box(.02, 2 * r * np.tan(np.radians(7.5)), .3, OFF, r, 0, 1.52)
        for a in (0, 90, 180, 270):
            with m.at(rz=a + 20):
                with m.at(r + .16, 0, .2):
                    m.revolve([(0, -1.25), (.13, -1.2), (.2, -1.0), (.2, 1.0), (.13, 1.2), (0, 1.25)], SILVER, 16, 50)
                    for z in (-.8, .8): m.box(.3, .1, .08, STEEL, -.12, 0, z)
        for a in (65, 245):
            with m.at(rz=a): m.box(.12, .16, 3.2, OFF, r + .05, 0, .1)
        m.cyl(.32, .4, STEEL, 24, z=-1.85); nozzle(m, .2, .72, 1.35, GUN, -2.0)
        for a in range(4):
            c, s = np.cos(a * np.pi / 2), np.sin(a * np.pi / 2); m.rod((.9 * c, .9 * s, -1.8), (.98 * c, .98 * s, -2.25), .1, GUN, 12, .06)
    return m


def stage_long():
    """A long kerosene upper stage, like the second stages of the Falcon 9, Long March and Zenit: 3.7 m across and about 13 m long."""
    m = Model(); r = 1.83
    with m.at(rx=-90):
        m.revolve([(.5, -5.5), (1.15, -5.15), (r - .1, -4.6), (r, -4.55), (r, 5.4)], [SILVERFOIL, SILVERFOIL, DARK, WHITE], 48)
        m.revolve([(r, 5.4), (r - .08, 5.4), (r - .08, 5.0), (r * .75, 5.55), (r * .4, 5.85), (0, 5.95)], [STEEL, GREY, SILVER, SILVER, SILVER], 48, 40)
        for z in (-4.55, -1.4, 1.1, 5.35): m.ring(r, .025, GREY, 48, 4, z)
        m.revolve([(r + .006, -4.6), (r + .006, -3.7)], DARK, 48); m.revolve([(r + .006, 4.7), (r + .006, 5.35)], ("#5e6266", 0), 48)
        m.box(.16, .32, 9.4, OFF, r + .04, 0, .3)
        m.revolve([(.55, 5.75), (.8, 6.35), (.74, 6.35), (.5, 5.75)], [("#2b2d30", 0), GREY, GREY], 32)
        for a in range(0, 360, 45):
            c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); m.rod((1.5 * c, 1.5 * s, -4.85), (.3 * c, .3 * s, -5.75), .045, STEEL)
        for a in (30, 150, 270):
            with m.at(1.2 * np.cos(np.radians(a)), 1.2 * np.sin(np.radians(a)), -5.2): m.ball(.3, BLACK, 18)
        m.cyl(.36, .9, STEEL, 24, z=-5.2); m.path([(.4, .1, -5.0), (.75, .3, -5.4), (.55, .2, -5.9)], .09, SILVER, 8)
        nozzle(m, .28, 1.5, 3.0, ("#77726e", 1), -5.6, 40); m.ring(.62, .05, STEEL, 40, 6, -6.0)
    return m


def stage_cryo():
    """A hydrogen upper stage, after Astroscale's photos of a dead H-IIA stage: foam-covered tank, open struts, a second tank and the engine."""
    m = Model(); r = 2.0; FOAM = ("#a9714a", 0); AGED = ("#8c5b3e", 0)
    with m.at(rx=-90):
        m.revolve([(0, .55), (r * .5, .7), (r * .9, 1.15), (r, 1.6), (r, 4.3)], [SILVER, SILVER, SILVER, FOAM], 48, 45)
        for z in (1.6, 2.5, 3.4, 4.3): m.ring(r, .02, AGED, 48, 4, z)
        m.revolve([(r + .03, 4.3), (r + .03, 4.6), (1.05, 5.7), (.95, 5.7), (.95, 5.4), (0, 5.4)], [STEEL, SILVER, STEEL, DARK, DARK], 48)
        for i in range(24):                                          # stiffeners on the payload cone
            a = np.radians(15 * i); c, s = np.cos(a), np.sin(a); m.rod((r * c, r * s, 4.62), (1.07 * c, 1.07 * s, 5.68), .03, STEEL, 4)
        for i in range(12):                                          # the struts between the two tanks
            a, b = np.radians(30 * i), np.radians(30 * i + 15); e = np.radians(30 * i + 30)
            top = lambda v: (r * .97 * np.cos(v), r * .97 * np.sin(v), 1.6); low = lambda v: (1.45 * np.cos(v), 1.45 * np.sin(v), -.7)
            m.rod(top(a), low(b), .05, SILVER, 6); m.rod(low(b), top(e), .05, SILVER, 6)
        with m.at(z=-.75): m.ball(1.42, SILVERFOIL, 32, .78)
        m.ring(1.45, .06, STEEL, 40, 6, -.7)
        rng = np.random.default_rng(6)
        for i in range(12):
            a = i * np.pi / 6 + .2
            with m.at(1.35 * np.cos(a), 1.35 * np.sin(a), -1.25, rz=np.degrees(a)):
                if i % 3 == 0: m.ball(.32, ("#b98a3a", 0) if i % 2 else BLACKFOIL, 16)
                else: m.box(.4, .55, rng.uniform(.4, .7), [FOIL, SILVERFOIL, OFF, AMBER][i % 4])
        m.cyl(.45, .7, STEEL, 24, .3, z=-2.0); m.path([(.4, 0, -1.8), (.7, .1, -2.3), (.35, .05, -2.75)], .08, SILVER, 8)
        nozzle(m, .2, .85, 1.9, SILVER, -2.4, 36)
    return m


def stage_squat():
    """A short restartable stage such as Breeze-M or Fregat: tanks bunched round one small engine."""
    m = Model(); r = 1.25
    with m.at(rx=-90):
        for i in range(6):
            a = np.radians(60 * i)
            with m.at(.93 * np.cos(a), .93 * np.sin(a), 0): m.ball(.62, SILVERFOIL, 28); m.ring(.63, .02, STEEL, 28, 4)
        m.cyl(.55, 1.1, BLACKFOIL, 20)
        for z, mat in ((.66, OFF), (-.5, STEEL)): m.ring(1.2, .07, mat, 40, 6, z)
        for i in range(12):
            a, b = np.radians(30 * i), np.radians(30 * i + 30); m.rod((1.2 * np.cos(a), 1.2 * np.sin(a), .66), (1.2 * np.cos(b), 1.2 * np.sin(b), -.5), .03, SILVER)
        m.revolve([(1.15, .7), (.8, 1.2), (.72, 1.2), (1.0, .7)], [SILVER, GREY, DARK], 36)
        for i in range(4):
            a = np.radians(90 * i + 30)
            with m.at(1.45 * np.cos(a), 1.45 * np.sin(a), -.35): m.ball(.24, SILVER, 18, frm=0); m.ball(.24, ("#d08a2a", 0), 18, to=0); m.rod((0, 0, -.2), (0, 0, -.45), .06, GUN, 10, .09)
        m.cyl(.2, .4, STEEL, 20, z=-.7); nozzle(m, .13, .42, .85, GUN, -.8, 28)
    return m


# ---- parts that break off; damage.py then tears and bends them
def deb_dish():
    """A reflector torn off its arm."""
    m = Model(); m.dish(.75, .2, OFF, ("#6b6e72", 0), 40, .55, FOIL)
    for i in range(8):
        a = np.radians(45 * i); q = [(v * .72 * np.cos(a), v * .72 * np.sin(a), .2 * (v * .96) ** 2 - .035) for v in np.linspace(.12, 1, 6)]; m.path(q, .012, STEEL, 5)
    m.cyl(.13, .12, STEEL, 20, z=-.07); m.box(.2, .16, .18, SILVER, 0, 0, -.2); m.cyl(.06, .3, GUN, 14, z=-.3)
    m.rod((0, 0, -.28), (.05, .34, -.62), .035, OFF, 10); m.path([(.06, .05, -.1), (.12, .16, -.28), (.05, .3, -.5)], .01, ORANGE, 5)
    return m


def deb_thruster():
    """An engine on the plate it was bolted to, with its valves and pipes."""
    m = Model()
    with m.at(z=.02): m.box(.56, .56, .02, SILVER, bottom=OFF)
    for x in (-1, 1):
        for y in (-1, 1): m.rod((x * .24, y * .24, .02), (x * .24, y * .24, .05), .016, STEEL, 6)
        m.box(.12, .1, .1, GUN, x * .16, .12, .09); m.path([(x * .16, .12, .1), (x * .2, .02, .15), (x * .06, .0, .12)], .013, SILVER, 7)
        m.path([(x * .16, .16, .12), (x * .22, .25, .2), (x * .24, .34, .16)], .012, STEEL, 7)
    m.ring(.11, .012, STEEL, 24, 6, -.0); m.cyl(.085, .2, COPPER, 24, z=-.08); nozzle(m, .045, .2, .42, ("#5a4638", 1), -.17, 36, ("#2a2320", 1))
    for i in range(8): m.rod((.11 * np.cos(i * .785), .11 * np.sin(i * .785), 0), (.11 * np.cos(i * .785), .11 * np.sin(i * .785), -.02), .01, SILVER, 6)
    for i in range(3): a = i * 2.094; m.rod((.24 * np.cos(a), .24 * np.sin(a), 0), (.07 * np.cos(a), .07 * np.sin(a), -.15), .012, SILVER)
    return m


def deb_wing():
    """The end of a solar wing: one whole panel, a hinge and a torn, folded second panel."""
    m = Model(); w, l = 1.5, 1.15
    for i in range(2):
        with m.at(i * (w + .07), 0, 0):
            m.solar(w, l, 10, 6, CELL, GREY, SILVER, .035, .07, .015)
            for y in (-.3, .3): m.box(w * .96, .05, .03, OFF, 0, y, -.03)              # stiffeners and wires on the back
            m.path([(-w * .48, .06, -.025), (0, .1, -.03), (w * .48, .04, -.025)], .01, ORANGE, 5); m.box(.16, .12, .05, DARK, .3, .02, -.04)
        if i:
            for y in (-.38, .38): m.rod((w / 2 + .035, y - .09, -.01), (w / 2 + .035, y + .09, -.01), .032, STEEL, 12); m.box(.13, .1, .02, STEEL, w / 2 + .035, y, .02)
    for y in (-.42, .42): m.rod((-w / 2, y, 0), (-w / 2 - .5, y * .12, 0), .022, SILVER, 8)
    m.rod((-w / 2 - .5, -.09, 0), (-w / 2 - .5, .09, 0), .06, GUN, 16); m.rod((-w / 2 - .5, 0, 0), (-w / 2 - .68, .02, .02), .03, SILVER, 10)
    return m


def deb_tank():
    """A titanium pressure tank. These survive almost anything, even falling back to Earth."""
    m = Model(); T = ("#a39d94", 1)
    m.ball(.5, T, 96, .96); m.revolve([(v * .49, -.96 * .49 * np.sqrt(1 - v * v)) for v in np.linspace(1, 0, 14)], ("#6d6862", 1), 56, 60)
    m.revolve([(v * .49, .96 * .49 * np.sqrt(1 - v * v)) for v in np.linspace(0, 1, 14)], ("#6d6862", 1), 56, 60)
    for k, q in enumerate(m.p):                                     # patches of heat tint and old scorching
        c = q.mean(1); v = noise(c * 5, 3) + .6 * noise(c * 13, 5); m.c[k] = m.c[k] * (1 + .32 * np.clip(v, -1, 1))[:, None] * (1 - np.clip(v, 0, 1)[:, None] * [0, .10, .22])
    m.ring(.5, .014, STEEL, 56, 6)
    for s in (-1, 1):
        with m.at(flip=2 if s < 0 else None): m.cyl(.07, .06, STEEL, 20, z=.49); m.rod((0, 0, .5), (0, 0, .6), .025, STEEL, 10)
    m.path([(0, 0, .58), (.05, .1, .62), (.12, .22, .58)], .018, STEEL, 8)
    for i in range(6):
        with m.at(rz=60 * i): m.box(.07, .09, .025, STEEL, .53)
    return m


BUILD = [hubble, iss, tiangong, starlink, starlink_v2, oneweb, leo_broadband, iridium, navsat, comsat, one_wing, sar, cubesat, smallsat, drum, drum_tall,
         stage_kosmos, stage_long, stage_cryo, stage_squat, deb_dish, deb_thruster, deb_tank, deb_wing]

# how the hand-built parts were broken; see damage.py
DAMAGE = {
    "deb_wing": [{"tear": [0.9, 0.42, 0], "at": 0.33, "jag": 0.05, "fine": 0.018}, {"bend": [1, 0.1, 0], "at": 0.13, "about": [0.1, 1, 0], "deg": 38, "soft": 0.02}, {"bend": [1, 0.5, 0], "at": 0.27, "about": [0.5, -1, 0], "deg": -48, "soft": 0.1}, {"crumple": 0.006, "scale": 0.2}],
    "deb_dish": [{"tear": [0.8, 0.2, 0.3], "at": 0.24, "jag": 0.045, "fine": 0.02}, {"bend": [-0.8, 0.3, 0.1], "at": 0.2, "about": [0.3, 0.8, 0], "deg": 34, "soft": 0.14}],
    "deb_thruster": [{"tear": [0.3, 0.2, -1], "at": 0.4, "jag": 0.05, "fine": 0.02}, {"tear": [0.8, -0.7, 0.3], "at": 0.36, "jag": 0.04, "fine": 0.02}, {"crumple": 0.012, "scale": 0.3}],
    "deb_tank": [{"tear": [0.6, 0.5, 0.45], "at": 0.31, "jag": 0.055, "fine": 0.02}, {"crumple": 0.018, "scale": 0.3}],
}

if __name__ == "__main__":
    for f in BUILD:
        p, *_ = f().arrays(); print(f"{f.__name__:14s} {len(p):6d} triangles  {np.round(np.ptp(p.reshape(-1, 3), axis=0), 2)} m")
