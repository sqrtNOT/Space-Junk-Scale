import sand3d as s3d


def satellite():
    body = s3d.at(panel_body(), x=-10, y=-12, z=120)
    frame = s3d.at(edge_frame(), x=-10, y=-12, z=112)
    top = s3d.at(top_instruments(), x=-10, y=-12, z=1188)
    rods = s3d.at(corner_rods(), x=-390, y=-12, z=1122)
    twin = s3d.transform(s3d.copy(rods), mirror="x", x=-20)
    return s3d.assembly("satellite", body, frame, top, rods, twin)


def panel_body(w=742, d=742, h=1072, panel_w=292, panel_h=320, pitch=322, depth=18):
    core = s3d.box("blue_body", w=w, d=d, h=h)
    s3d.material(core, "painted_metal", color="#1d3a65")
    panels = []
    for face in ("+X", "-X", "+Y", "-Y"):
        for x in (-pitch / 2, pitch / 2):
            for z in (h / 2 - pitch, h / 2, h / 2 + pitch):
                panel = s3d.extrude("panel", s3d.rect(w=panel_w, d=panel_h), h=depth)
                s3d.pocket(
                    panel, s3d.rect(w=panel_w - 24, d=panel_h - 24), depth=depth / 2, on=panel.face("top")
                )
                panel = s3d.at(panel, on=core.face(face), x=x, y=z, z=-depth / 2)
                s3d.material(panel, "painted_metal", color="#1d3a65")
                panels.append(panel)
    return s3d.group("panel_body", core, panels)


def edge_frame(w=762, d=762, h=1092, rail=38):
    posts = s3d.at(
        s3d.box("corner_rails", w=rail, d=rail, h=h),
        on=s3d.grid(nx=2, ny=2, px=w - rail, py=d - rail),
    )
    s3d.material(posts, "aluminium", color="#c1c1c1")
    bands = []
    for z in (0, h - rail):
        band = s3d.box("edge_band", w=w, d=d, h=rail)
        s3d.pocket(band, s3d.rect(w=w - 2 * rail, d=d - 2 * rail), on=band.face("top"))
        band = s3d.at(band, z=z)
        s3d.material(band, "aluminium", color="#c1c1c1")
        bands.append(band)
    return s3d.group("edge_frame", posts, bands)


def top_instruments(w=742, d=742, h=192, plate=22, dish_d=290, dish_h=55):
    cap = s3d.box("top_plate", w=w, d=d, h=plate)
    s3d.material(cap, "aluminium", color="#c1c1c1")
    gold = s3d.at(s3d.box("gold_plate", w=480, d=480, h=12), z=plate - 2)
    s3d.material(gold, "brass", color="#e7c170")
    dish = s3d.revolve(
        "dish",
        s3d.poly(
            pts=[(0, 0), (dish_d / 3, 0), (dish_d / 2, dish_h), (dish_d / 2 - 8, dish_h), (0, 12)]
        ),
    )
    dish = s3d.at(dish, x=-180, y=132, z=plate)
    s3d.material(dish, "aluminium", color="#c1c1c1")
    lens = s3d.at(s3d.cylinder("gold_instrument", d=225, h=65), x=190, y=-155, z=plate)
    s3d.material(lens, "brass", color="#e7c170")
    rim = s3d.at(s3d.tube("instrument_rim", d=242, d_in=218, h=20), x=190, y=-155, z=plate + 60)
    s3d.material(rim, "aluminium", color="#c1c1c1")
    stalk = s3d.at(s3d.cylinder("dish_stalk", d=32, h=110), x=225, y=120, z=plate)
    s3d.material(stalk, "aluminium", color="#c1c1c1")
    antenna_placed = s3d.at(antenna(), x=-339, y=-329, z=22)
    antenna_image = s3d.transform(s3d.copy(antenna_placed), mirror="x")
    rear_antenna_placed = s3d.at(rear_antenna(), x=-339, y=329, z=22)
    rear_antenna_image = s3d.transform(s3d.copy(rear_antenna_placed), mirror="x")
    return s3d.group(
        "top_instruments",
        cap,
        gold,
        dish,
        lens,
        rim,
        stalk,
        antenna_placed,
        antenna_image,
        rear_antenna_placed,
        rear_antenna_image,
    )


def antenna(w=18, d=18, h=312):
    rod = s3d.cone("antenna", d=w, h=h, d2=3)
    s3d.material(rod, "aluminium", color="#c1c1c1")
    return s3d.group("antenna", rod)


def rear_antenna(w=18, d=18, h=312):
    rod = s3d.cone("rear_antenna", d=w, h=h, d2=3)
    s3d.material(rod, "aluminium", color="#c1c1c1")
    return s3d.group("rear_antenna", rod)


def corner_rods(w=28, d=742, h=490):
    rods = s3d.at(s3d.cone("corner_rods", d=19, h=h, d2=9), on=s3d.grid(nx=1, ny=2, py=d - w))
    s3d.material(rods, "aluminium", color="#c1c1c1")
    return s3d.group("corner_rods", rods)
