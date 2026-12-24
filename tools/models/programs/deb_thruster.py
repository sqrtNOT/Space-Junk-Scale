import sand3d as s3d


def thruster():
    base = s3d.at(base_plate(), x=10, y=-12, z=11)
    chamber = s3d.at(main_chamber(), x=10, y=-12, z=31)
    bell = s3d.at(bell_skirt(), x=10, y=-390, z=11)
    support = s3d.at(bell_support(), x=10, y=-292, z=11)
    tank = s3d.at(side_tank(), x=10, y=166, z=31)
    pipe = s3d.at(curved_pipe(), x=158, y=132, z=51)
    twin = s3d.transform(s3d.copy(pipe), mirror="x", x=20)
    valve = s3d.at(valve_block(), x=192, y=119, z=31)
    valve2 = s3d.transform(s3d.copy(valve), mirror="x", x=20)
    feet = s3d.at(corner_support(), x=190, y=-12, z=11)
    feet2 = s3d.transform(s3d.copy(feet), mirror="x", x=20)
    return s3d.assembly("thruster", base, chamber, bell, support, tank, pipe, twin, valve, valve2, feet, feet2)


def base_plate(w=420, d=420, h=20, bolt_d=22, pitch=162):
    plate = s3d.extrude("mounting_plate", s3d.rect(w=w, d=d, chamfer=12), h=h)
    s3d.material(plate, "aluminium", color="#c3c7c8")
    bolts = s3d.at(
        s3d.cylinder("mounting_bolt", d=bolt_d, h=12),
        on=s3d.grid(nx=3, ny=3, px=pitch, py=pitch),
        z=h - 1,
    )
    s3d.material(bolts, "steel", color="#929697")
    return s3d.group("base_plate", plate, bolts)


def main_chamber(w=286, h=322, body_d=216, body_h=192, flange_d=268, flange_t=16):
    body = s3d.at(s3d.cylinder("chamber", d=body_d, h=body_h), z=39)
    s3d.material(body, "steel", color="#929697")
    flange = s3d.at(s3d.cylinder("lower_flange", d=flange_d, h=flange_t), z=21)
    top = s3d.at(s3d.cylinder("upper_flange", d=flange_d, h=flange_t), z=221)
    s3d.material(flange, "steel", color="#929697")
    s3d.material(top, "steel", color="#929697")
    neck = s3d.at(s3d.cylinder("neck", d=132, h=62), z=232)
    s3d.material(neck, "steel", color="#929697")
    bolts = s3d.at(s3d.cylinder("flange_bolt", d=15, h=12), on=s3d.ring(n=12, r=122), z=237)
    s3d.material(bolts, "steel", color="#c3c7c8")
    nozzle = s3d.at(upper_nozzle(), z=291)
    return s3d.group("main_chamber", body, flange, top, neck, bolts, nozzle)


def upper_nozzle(w=220, h=288, throat=112, wall=7):
    profile = s3d.poly(
        [
            (throat / 2, 0),
            (60, 58),
            (72, 116),
            (94, 190),
            (w / 2, h - 12),
            (w / 2, h),
            (w / 2 - wall, h),
            (w / 2 - wall, h - 12),
            (87, 190),
            (65, 116),
            (53, 58),
            (throat / 2 - wall, 0),
        ]
    )
    solid = s3d.revolve("nozzle", profile)
    s3d.material(solid, "steel", color="#7d5f49")
    return s3d.group("upper_nozzle", solid)


def bell_skirt(w=350, d=320, h=310, wall=10):
    profile = s3d.poly(
        [
            (w / 2, 0),
            (w / 2, 20),
            (162, 60),
            (145, 150),
            (122, 230),
            (108, h),
            (98, h),
            (112, 230),
            (135, 150),
            (152, 60),
            (w / 2 - wall, 20),
            (w / 2 - wall, 0),
        ]
    )
    solid = s3d.revolve("bell", profile)
    s3d.material(solid, "steel", color="#7d5f49")
    return s3d.group("bell_skirt", solid)


def bell_support(w=350, d=220, h=32):
    bar = s3d.at(s3d.box("crossbar", w=w, d=22, h=h), y=-60)
    s3d.material(bar, "steel", color="#929697")
    return s3d.group("bell_support", bar)


def side_tank(w=290, d=190, h=290, cap_d=112):
    solid = s3d.at(
        s3d.revolve(
            "tank",
            s3d.poly(
                [
                    (0, 0),
                    (60, 0),
                    (82, 12),
                    (90, 30),
                    (90, 190),
                    (82, 212),
                    (55, 232),
                    (52, 252),
                    (0, 252),
                ]
            ),
        ),
        z=18,
    )
    s3d.material(solid, "steel", color="#929697")
    cap = s3d.at(s3d.cylinder("tank_cap", d=cap_d, h=20), z=270)
    s3d.material(cap, "steel", color="#929697")
    bolts = s3d.at(s3d.cylinder("cap_bolt", d=12, h=12), on=s3d.ring(n=8, r=43), z=290)
    s3d.material(bolts, "steel", color="#c3c7c8")
    return s3d.group("side_tank", solid, cap, bolts)


def curved_pipe(w=112, d=350, h=270, pipe_d=38):
    path = s3d.spline(
        [(-48, -150, 230), (-30, -110, 215), (-15, -40, 190), (10, 40, 130), (27, 110, 25)]
    )
    solid = s3d.wire("curved_pipe", path=path, d=pipe_d)
    s3d.material(solid, "steel", color="#c3c7c8")
    valve = s3d.at(s3d.box("pipe_valve", w=58, d=62, h=65), x=27, y=110, z=0)
    s3d.material(valve, "steel", color="#929697")
    return s3d.group("curved_pipe", solid, valve)


def valve_block(w=112, d=110, h=110):
    block = s3d.box("valve", w=72, d=70, h=72)
    s3d.material(block, "steel", color="#929697")
    cap = s3d.at(s3d.box("cap", w=78, d=76, h=12), z=68)
    s3d.material(cap, "steel", color="#c3c7c8")
    bolts = s3d.at(s3d.cylinder("bolts", d=12, h=14), on=s3d.grid(nx=2, ny=2, px=52, py=52), z=80)
    s3d.material(bolts, "steel", color="#c3c7c8")
    return s3d.group("valve_block", block, cap, bolts)


def corner_support(w=100, d=420, h=32):
    foot = s3d.at(s3d.box("foot", w=22, d=22, h=h), x=20, y=180)
    brace = s3d.wire("brace", path=[(20, 180, h / 2), (-40, 160, h / 2), (-180, 110, h / 2)], d=18)
    s3d.material(foot, "steel", color="#929697")
    s3d.material(brace, "steel", color="#929697")
    other = s3d.transform(s3d.copy(foot), mirror="y")
    other_brace = s3d.transform(s3d.copy(brace), mirror="y")
    return s3d.group("corner_support", foot, brace, other, other_brace)
