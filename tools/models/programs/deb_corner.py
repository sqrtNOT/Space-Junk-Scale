import sand3d as s3d
import random

def tech_punk_corner(seed=0):
    s3d.facets(16, smooth=True)
    walls = s3d.at(corner_walls(seed=seed + 1), z=20)
    gold = s3d.at(gold_wall_panels(seed=seed + 2), z=20)
    grey = s3d.at(grey_inner_panels(seed=seed + 3), z=20)
    large = s3d.at(large_vent_module(seed=seed + 4), x=-285, y=-150, z=110)
    medium = s3d.at(medium_vent_module(seed=seed + 5), x=280, y=-160, z=120)
    small = s3d.at(small_vent_module(seed=seed + 6), x=-100, y=220, z=110)
    wheel = s3d.at(reaction_wheel(seed=seed + 7), x=150, y=-150, z=150)
    cables = s3d.at(cable_bundle(seed=seed + 8), x=-100, y=-100, z=130)
    brackets = s3d.at(edge_brackets(seed=seed + 9), z=20)
    return s3d.assembly('tech_punk_corner', walls, gold, grey, large, medium, small, wheel, cables, brackets)

def corner_walls(seed=1, w=1200, d=1100, h=900, t=100):
    back = s3d.at(s3d.box('rear_wall', w, t, h), y=(d - t) / 2)
    side = s3d.at(s3d.box('side_wall', t, d, h), x=(w - t) / 2)
    walls = s3d.join(back, side)
    s3d.material(walls, 'painted_metal', color='#c9cfcf', roughness=0.65)
    return s3d.group('corner_walls', walls)

def gold_wall_panels(seed=2, w=1200, d=1100, h=900, t=12):
    rear = s3d.at(s3d.box('rear_gold', w + 26, t, h + 8), x=6, y=556, z=-4)
    side = s3d.at(s3d.box('side_gold', t, d + 8, h + 8), x=606, z=-4)
    s3d.material(rear, 'painted_metal', color='#e5b93e', roughness=0.32)
    s3d.material(side, 'painted_metal', color='#f0c94b', roughness=0.32)
    return s3d.group('gold_wall_panels', rear, side)

def grey_inner_panels(seed=3, w=1080, d=980, h=860, t=24):
    rear = s3d.at(s3d.box('inner_rear', w, t, h), y=450)
    side = s3d.at(s3d.box('inner_side', t, d, h), x=510)
    s3d.material(rear, 'aluminium', color='#d0d5d2', roughness=0.55)
    s3d.material(side, 'aluminium', color='#d0d5d2', roughness=0.55)
    return s3d.group('grey_inner_panels', rear, side)

def large_vent_module(seed=4, w=390, d=330, h=590):
    case = s3d.extrude('large_case', s3d.rect(w, d, chamfer=22), h)
    s3d.material(case, 'painted_metal', color='#252e35')
    slats = s3d.at(s3d.box('large_louver', 290, 18, 24), on=s3d.Frames([s3d.Frame((0, -d / 2 - 12, 110 + i * 42)) for i in range(7)]))
    s3d.material(slats, 'aluminium', color='#a9b4b5')
    cap = s3d.at(s3d.box('large_cap', 310, 28, 110), y=-d / 2 - 18, z=h - 140)
    s3d.material(cap, 'plastic', color='#17232c')
    return s3d.group('large_vent_module', case, slats, cap)

def medium_vent_module(seed=5, w=290, d=260, h=420):
    case = s3d.extrude('medium_case', s3d.rect(w, d, chamfer=18), h)
    s3d.material(case, 'painted_metal', color='#343e45')
    slats = s3d.at(s3d.box('medium_louver', 210, 16, 22), on=s3d.Frames([s3d.Frame((0, -d / 2 - 12, 90 + i * 38)) for i in range(6)]))
    s3d.material(slats, 'aluminium', color='#a9b4b5')
    cap = s3d.at(s3d.box('medium_cap', 230, 24, 90), y=-d / 2 - 16, z=h - 110)
    s3d.material(cap, 'plastic', color='#17232c')
    return s3d.group('medium_vent_module', case, slats, cap)

def small_vent_module(seed=6, w=230, d=210, h=350):
    case = s3d.extrude('small_case', s3d.rect(w, d, chamfer=15), h)
    s3d.material(case, 'painted_metal', color='#29323c')
    slats = s3d.at(s3d.box('small_louver', 165, 14, 20), on=s3d.Frames([s3d.Frame((0, -d / 2 - 10, 80 + i * 32)) for i in range(5)]))
    s3d.material(slats, 'aluminium', color='#a9b4b5')
    cap = s3d.at(s3d.box('small_cap', 190, 22, 75), y=-d / 2 - 12, z=h - 95)
    s3d.material(cap, 'plastic', color='#17232c')
    return s3d.group('small_vent_module', case, slats, cap)

def reaction_wheel(seed=7, d=310, h=420):
    with s3d.facets(20, smooth=True):
        base = s3d.cylinder('wheel_pedestal', 150, 100)
        s3d.material(base, 'painted_metal', color='#252e35')
        rim = s3d.at(s3d.tube('silver_wheel_rim', d, d - 42, 55), z=100)
        s3d.material(rim, 'aluminium', color='#c9d1d0')
        hub = s3d.at(s3d.cylinder('wheel_hub', 65, 70), z=110)
        s3d.material(hub, 'steel', color='#6d777e')
        spoke = s3d.wire('wheel_spoke', [(25, 0, 140), (d / 2 - 12, 0, 140)], 18)
        s3d.material(spoke, 'aluminium', color='#c9d1d0')
        spokes = s3d.at(spoke, on=s3d.ring(6, 0))
        plate = s3d.at(s3d.box('wheel_mount', 220, 180, 35), z=145)
        s3d.material(plate, 'painted_metal', color='#252e35')
    return s3d.group('reaction_wheel', base, rim, hub, spokes, plate)

def cable_bundle(seed=8, w=620, d=420, h=720):
    with s3d.facets(10, smooth=True):
        path = s3d.spline([(-w / 2, -110, 30), (-w / 2 - 10, -130, 220), (-w / 2 + 20, -150, 430), (-180, -130, 620), (-120, -100, h), (-30, -90, h - 20), (-20, -90, 520), (100, -110, 420), (w / 2, -120, 230), (w / 2, -140, 30)])
        cable = s3d.wire('orange_cable_loop', path, 24)
        s3d.material(cable, 'rubber', color='#f18b2c')
        other = s3d.wire('white_cable_return', s3d.spline([(-230, 100, 30), (-250, 110, 300), (-190, 120, 540), (-90, 110, 650), (-30, 100, 610), (100, 110, 420), (230, 100, 180), (250, 110, 30)]), 19)
        s3d.material(other, 'rubber', color='#f1f0df')
        clamp = s3d.box('cable_clamp', 42, 60, 32)
        s3d.material(clamp, 'steel', color='#6d777e')
        clamps = s3d.at(clamp, on=s3d.Frames([s3d.Frame((-220, -125, 210)), s3d.Frame((-190, -125, 420)), s3d.Frame((-90, -110, 610))]))
    return s3d.group('cable_bundle', cable, other, clamps)

def edge_brackets(seed=9, w=1200, d=1100, h=900):
    bracket = s3d.box('silver_edge_bracket', 110, 32, 110)
    s3d.material(bracket, 'aluminium', color='#c1cfcf')
    rear = s3d.at(bracket, x=-490, y=526, z=700)
    twin = s3d.transform(s3d.copy(rear), mirror='x')
    side = s3d.box('side_edge_bracket', 32, 110, 110)
    s3d.material(side, 'aluminium', color='#c1cfcf')
    side = s3d.at(side, x=526, y=-430, z=700)
    foot = s3d.box('wall_foot', 140, 130, 40)
    s3d.material(foot, 'steel', color='#6d777e')
    feet = s3d.at(foot, on=s3d.Frames([s3d.Frame((-510, 450, 0)), s3d.Frame((510, 450, 0)), s3d.Frame((510, -430, 0))]))
    return s3d.group('edge_brackets', rear, twin, side, feet)
