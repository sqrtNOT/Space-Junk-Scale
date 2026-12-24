import sand3d as s3d


def telescope():
    body = s3d.at(tube_body(), x=-110, y=100, z=-2100)
    door = s3d.at(open_door(), x=-110, y=-5900, z=-1500)
    panel = s3d.at(solar_panel(), x=3290, y=-3000, z=-1100)
    twin = s3d.transform(s3d.copy(panel), mirror="x")
    antenna = s3d.at(dish_antenna(), x=1700, y=-3000, z=1000)
    image = s3d.transform(s3d.copy(antenna), mirror="x")
    return s3d.assembly("telescope", body, door, panel, twin, antenna, image)


def tube_body(w=4200, d=12600, h=3200, small=2200, rim=260, wall=100):
    shape = s3d.revolve(
        "barrel",
        s3d.poly(
            [
                (small / 2 - wall, 0),
                (small / 2, 0),
                (1300, 3000),
                (1500, 6000),
                (1850, 9000),
                (w / 2, d - rim),
                (w / 2, d),
                (w / 2 - wall, d),
                (w / 2 - wall, d - rim),
                (1200, 9000),
                (900, 5000),
                (900, 4500),
                (small / 2 - wall, 3000),
            ]
        ),
    )
    shape = s3d.at(shape, y=-d / 2, z=h / 2, rx=-90)
    s3d.material(shape, "aluminium", color="#c3c7c8")
    rails = s3d.at(s3d.box("rail", w=220, d=6500, h=220), on=s3d.grid(nx=2, px=2100), y=1700, z=2750)
    s3d.material(rails, "steel", color="#92999c")
    band = s3d.at(s3d.tube("band", d=2700, d_in=2450, h=280), y=-2200, z=h / 2, rx=-90)
    s3d.material(band, "steel", color="#92999c")
    return s3d.group("tube_body", shape, rails, band)


def open_door(w=2300, d=1600, h=2300, t=120):
    panel = s3d.at(s3d.box("door", w=w, d=t, h=h), y=-d / 4, rz=-20)
    s3d.material(panel, "aluminium", color="#c3c7c8")
    frame = s3d.wire(
        "door_frame",
        path=[
            (-w / 2, -d / 4 - t / 2, 0),
            (-w / 2, -d / 4 - t / 2, h),
            (w / 2, -d / 4 - t / 2, h),
            (w / 2, -d / 4 - t / 2, 0),
        ],
        d=t,
    )
    s3d.material(frame, "steel", color="#92999c")
    brace = s3d.wire("brace", path=[(-w / 2, -d / 4, 0), (w / 3, -d / 4, h)], d=t)
    s3d.material(brace, "steel", color="#92999c")
    return s3d.group("open_door", panel, frame, brace)


def solar_panel(w=3300, d=3900, h=5200, t=65, panel_h=3900):
    panel = s3d.at(s3d.box("panel", w=t, d=d, h=panel_h), x=250, z=h - panel_h)
    s3d.material(panel, "painted_metal", color="#1d3f63")
    boom = s3d.wire("boom", path=[(-w / 2, 0, 0), (250, 0, 1100)], d=180)
    s3d.material(boom, "steel", color="#92999c")
    foot = s3d.at(s3d.box("mount", w=500, d=1100, h=400), x=-w / 2, z=-100)
    s3d.material(foot, "steel", color="#92999c")
    return s3d.group("solar_panel", panel, boom, foot)


def dish_antenna(w=1500, d=1900, h=2100, rod=130):
    mast = s3d.wire("mast", path=[(-400, 500, 0), (-200, 200, 1400)], d=rod)
    s3d.material(mast, "steel", color="#92999c")
    dish = s3d.revolve(
        "dish",
        s3d.poly(
            [(0, 0), (w / 3, 120), (w / 2, 350), (w / 2, 430), (w / 3, 210), (0, 80)]
        ),
    )
    dish = s3d.at(dish, x=-200, y=200, z=1350, ry=65)
    s3d.material(dish, "aluminium", color="#c3c7c8")
    feed = s3d.wire("feed", path=[(-200, 200, 1400), (600, -700, 1900)], d=rod)
    s3d.material(feed, "steel", color="#92999c")
    return s3d.group("dish_antenna", mast, dish, feed)
