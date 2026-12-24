import sand3d as s3d


def satellite():
    bus = s3d.at(body(), x=100, y=200, z=-2000)
    wing = s3d.at(solar_wing(), x=7000, y=-100, z=100)
    twin = s3d.transform(s3d.copy(wing), mirror="x")
    dish = s3d.at(antenna_dish(), x=2650, y=-2100, z=1150)
    dish_twin = s3d.transform(s3d.copy(dish), mirror="x")
    nozzle = s3d.at(engine(), x=100, y=2100, z=-2650)
    return s3d.assembly("satellite", bus, wing, twin, dish, dish_twin, nozzle)


def body(w=4200, d=4400, h=4400, corner=350, rod=160, reach=2600):
    bus = s3d.extrude("gold_bus", s3d.rect(w=w, d=d, chamfer=corner), h=h)
    s3d.material(bus, "painted_metal", color="#e7b84d")
    parts = [bus]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                rib = s3d.wire(
                    "corner_rod",
                    path=[
                        (sx * (w / 2 - corner), sy * (d / 2 - corner), h if sz > 0 else 0),
                        (sx * reach, sy * reach, h if sz > 0 else 0),
                    ],
                    d=rod,
                )
                s3d.material(rib, "painted_metal", color="#e7b84d")
                parts.append(rib)
    for z in (h / 4, h * 3 / 4):
        band = s3d.at(s3d.box("bus_band", w=w + 100, d=d + 100, h=180), z=z)
        s3d.material(band, "painted_metal", color="#e7b84d")
        parts.append(band)
    return s3d.group("body", *parts)


def solar_wing(w=10000, depth=2900, t=70, gap=180, tilt=52, rise=1600):
    panels = []
    for i in range(4):
        x = (i - 1.5) * w / 4
        panel = s3d.box("blue_panel", w=w / 4 - gap, d=depth, h=t)
        panel = s3d.at(panel, x=x, z=rise, rx=tilt)
        s3d.material(panel, "painted_metal", color="#193e6b")
        panels.append(panel)
    boom = s3d.wire("wing_boom", path=[(-w / 2 - 500, 0, 0), (-w / 2, 0, rise)], d=220)
    s3d.material(boom, "painted_metal", color="#e7b84d")
    return s3d.group("solar_wing", *panels, boom)


def antenna_dish(d=2300, depth=500, t=45, rod=150, feed=1700):
    bowl = s3d.revolve(
        "dish",
        profile=s3d.poly(
            [
                (0, 0),
                (d / 4, depth / 4),
                (d / 2, depth),
                (d / 2, depth + t),
                (d / 4, depth / 4 + t),
                (0, t),
            ]
        ),
    )
    bowl = s3d.at(bowl, z=d / 2, rx=78)
    s3d.material(bowl, "aluminium", color="#ffffff")
    parts = [bowl]
    for y in (-d / 3, d / 3):
        support = s3d.wire("dish_support", path=[(-900, 100, 300), (0, y, d / 2 + 200)], d=rod)
        s3d.material(support, "painted_metal", color="#e7b84d")
        parts.append(support)
    feedrod = s3d.wire("feed_rod", path=[(0, 0, d / 2), (0, -feed, d / 2 + 400)], d=rod)
    s3d.material(feedrod, "painted_metal", color="#e7b84d")
    receiver = s3d.at(s3d.cylinder("receiver", d=450, h=500), y=-feed, z=d / 2 + 400, rx=78)
    s3d.material(receiver, "aluminium", color="#ffffff")
    return s3d.group("antenna_dish", *parts, feedrod, receiver)


def engine(d=1500, length=1900, h=1900):
    collar = s3d.at(s3d.cylinder("collar", d=d, h=length / 3), y=-length / 2, z=h / 2, rx=-90)
    s3d.material(collar, "painted_metal", color="#e7b84d")
    barrel = s3d.at(
        s3d.cylinder("engine_barrel", d=d * 0.72, h=length * 0.7), y=-length / 4, z=h / 2, rx=-90
    )
    s3d.material(barrel, "steel", color="#555555")
    end = s3d.at(s3d.cone("dark_end", d=d * 0.65, d2=d * 0.45, h=350), y=length / 2 - 200, z=h / 2, rx=-90)
    s3d.material(end, "steel", color="#222222")
    return s3d.group("engine", collar, barrel, end)
