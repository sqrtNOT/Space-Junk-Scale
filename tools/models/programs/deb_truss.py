import sand3d as s3d


def lattice_boom():
    frame = s3d.at(lattice_frame(), x=1250, y=-125, z=-125)
    clamp = s3d.at(clamp_block(), x=218, y=-125, z=-125)
    housing = s3d.at(equipment_housing(), x=312.5, y=-250, z=-125)
    cable = s3d.at(cable_bundle(), x=312.5, y=-312, z=-125)
    return s3d.assembly("lattice_boom", frame, clamp, housing, cable)


def lattice_frame(w=2500, d=250, h=250, rail=25, pitch=312.5, bays=8):
    solids = []
    for y in (-d / 2 + rail / 2, d / 2 - rail / 2):
        for z in (rail / 2, h - rail / 2):
            solids.append(s3d.at(s3d.box("chord", w, rail, rail), y=y, z=z - rail / 2))
    for i in range(bays + 1):
        x = -w / 2 + rail / 2 + i * (w - rail) / bays
        for y in (-d / 2 + rail / 2, d / 2 - rail / 2):
            solids.append(s3d.at(s3d.box("upright", rail, rail, h), x=x, y=y))
        for z in (0, h - rail):
            solids.append(s3d.at(s3d.box("tie", rail, d, rail), x=x, z=z))
    for i in range(bays):
        x = -w / 2 + rail / 2 + i * (w - rail) / bays
        nx = x + (w - rail) / bays
        for y in (-d / 2 + rail / 2, d / 2 - rail / 2):
            for z in (rail / 2, h - rail / 2):
                solids.append(
                    s3d.wire("diagonal", path=[(x, y, z), (nx, y, h - z if z < h / 2 else z)], d=rail)
                )
    for ob in solids:
        s3d.material(ob, "aluminium", color="#e7e7e7")
    joints = s3d.at(joint_spheres(), x=24, y=0, z=0)
    return s3d.group("lattice_frame", *solids, joints)


def joint_spheres(pitch=312.5, bays=8, d=50, w=2500, h=250, rail=25):
    solids = []
    for i in range(bays + 1):
        for z in (0, h - d):
            ob = s3d.at(s3d.sphere("joint", d=d), x=-w / 2 + rail / 2 + i * pitch, z=z)
            s3d.material(ob, "steel", color="#e7e7e7")
            solids.append(ob)
    return s3d.group("joint_spheres", *solids)


def clamp_block(w=125, d=250, h=250, t=25):
    solids = []
    for y in (-d / 2 + t / 2, d / 2 - t / 2):
        for z in (t / 2, h - t / 2):
            solids.append(s3d.at(s3d.box("clamp_arm", w, t, t), y=y, z=z - t / 2))
    for z in (t / 2, h - t / 2):
        solids.append(s3d.at(s3d.box("clamp_bridge", t, d, t), x=-w / 2 + t / 2, z=z - t / 2))
    for ob in solids:
        s3d.material(ob, "aluminium", color="#e7e7e7")
    return s3d.group("clamp_block", *solids)


def equipment_housing(w=438, d=125, h=250):
    ob = s3d.box("housing", w=w, d=d, h=h)
    s3d.material(ob, "painted_metal", color="#bcbcbc")
    return s3d.group("equipment_housing", ob)


def cable_bundle(w=438, d=125, h=250, t=25):
    solids = []
    for i in range(3):
        ob = s3d.wire(
            "cable",
            path=s3d.spline(
                [
                    (-w / 2, 0, h / 2),
                    (-w / 3, -d / 3, h - i * t),
                    (0, -d / 2, h - i * t),
                    (w / 3, 0, h - i * t),
                    (w / 2, d / 2, h / 2),
                ]
            ),
            d=t,
        )
        s3d.material(ob, "rubber", color="#ff9c00")
        solids.append(ob)
    return s3d.group("cable_bundle", *solids)
