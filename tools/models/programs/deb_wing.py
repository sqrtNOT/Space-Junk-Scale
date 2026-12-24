import sand3d as s3d


def solar_wing():
    hub = s3d.at(joint_hub(), y=10, z=-110)
    panel = s3d.at(wing_panel(), x=790, y=10, z=-322)
    twin = s3d.transform(s3d.copy(panel), mirror="x")
    support = s3d.at(end_support(), x=1290, y=-180, z=-110)
    return s3d.assembly("solar_wing", hub, panel, twin, support)


def joint_hub(w=220, d=220, h=220, shaft_d=112):
    core = s3d.at(s3d.cylinder("barrel", d=shaft_d, h=w), x=-w / 2, z=h / 2, ry=90)
    s3d.material(core, "aluminium", color="#c4c7c7")
    cap = s3d.at(s3d.cylinder("cap", d=shaft_d * 0.8, h=12), x=w / 2 - 5, z=h / 2, ry=90)
    s3d.material(cap, "steel", color="#555959")
    other = s3d.transform(s3d.copy(cap), mirror="x")
    return s3d.group("joint_hub", core, cap, other)


def wing_panel(w=1380, d=100, h=644, rim=22, rib=12):
    frame = s3d.box("frame", w=w, d=d, h=h)
    opening = s3d.at(s3d.box("opening", w=w - 2 * rim, d=d + 2, h=h - 2 * rim), z=rim)
    frame = s3d.cut(frame, opening)
    s3d.material(frame, "aluminium", color="#c4c7c7")
    skin = s3d.at(s3d.box("cells", w=w - rim, d=16, h=h - rim), z=rim / 2)
    s3d.material(skin, "plastic", color="#ffffff")
    bars = []
    for x in [-580, -430, -280, -130, 20, 170, 320, 470, 620]:
        bar = s3d.at(s3d.box("vertical_rib", w=rib, d=22, h=h - rim), x=x, y=-12, z=rim / 2)
        s3d.material(bar, "aluminium", color="#c4c7c7")
        bars.append(bar)
    for z in [110, 260, 410, 560]:
        bar = s3d.at(s3d.box("cross_rib", w=w - rim, d=22, h=rib), y=-12, z=z - rib / 2)
        s3d.material(bar, "aluminium", color="#c4c7c7")
        bars.append(bar)
    photovoltaic_array_placed = s3d.at(photovoltaic_array(), y=-54, z=37)
    rear_rails_placed = s3d.at(rear_rails(), y=52)
    return s3d.group("wing_panel", frame, skin, bars, photovoltaic_array_placed, rear_rails_placed)


def photovoltaic_array(w=1286, d=18, h=570, cell_w=112, cell_h=108, pitch_x=127, pitch_z=139):
    cells = []
    for row in range(4):
        for col in range(10):
            x = (col - 4.5) * pitch_x
            z = h / 2 + (row - 1.5) * pitch_z
            cell = s3d.at(s3d.box("blue_cell", w=cell_w, d=d, h=cell_h), x=x, z=z - cell_h / 2)
            s3d.material(cell, "plastic", color="#193e69")
            cells.append(cell)
    return s3d.group("photovoltaic_array", cells)


def rear_rails(w=1300, d=62, h=644, rail=32):
    low = s3d.box("lower_rail", w=w, d=d, h=rail)
    high = s3d.at(s3d.copy(low), z=h - rail)
    s3d.material(low, "aluminium", color="#c4c7c7")
    s3d.material(high, "aluminium", color="#c4c7c7")
    brace = s3d.at(s3d.box("brace", w=40, d=d, h=h), x=-220)
    s3d.material(brace, "aluminium", color="#c4c7c7")
    return s3d.group("rear_rails", low, high, brace)


def end_support(w=420, d=400, h=220, rod=32):
    rods = []
    for y in [-160, 160]:
        ob = s3d.wire("brace", path=[(-w / 2, 180, h / 2), (150, y, h / 2 - 35)], d=rod)
        s3d.material(ob, "aluminium", color="#c4c7c7")
        rods.append(ob)
    motor = s3d.at(s3d.cylinder("motor", d=150, h=100), x=120, y=180, z=h / 2 - 35, rx=90)
    s3d.material(motor, "aluminium", color="#c4c7c7")
    end_plate_placed = s3d.at(end_plate(), x=190, y=195, z=-212)
    return s3d.group("end_support", rods, motor, end_plate_placed)


def end_plate(w=160, d=22, h=644):
    plate = s3d.box("end_plate", w=w, d=d, h=h)
    s3d.material(plate, "aluminium", color="#c4c7c7")
    return s3d.group("end_plate", plate)
