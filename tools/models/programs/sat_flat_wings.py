import sand3d as s3d


def satellite():
    bus = s3d.at(central_body(), x=632, y=-120, z=-1500)
    wing = s3d.at(solar_wing(), x=9120, y=-190, z=-120)
    twin = s3d.transform(s3d.copy(wing), mirror="x", x=1264)
    panel = s3d.at(antenna_panel(), x=2120, y=-120, z=-2620)
    panel_twin = s3d.transform(s3d.copy(panel), mirror="x", x=1264)
    return s3d.assembly("satellite", bus, wing, twin, panel, panel_twin)


def central_body(w=8200, d=4900, h=600):
    bus = s3d.box("bus", w=w, d=d, h=h)
    s3d.material(bus, "aluminium", color="#c1c1c1")
    return s3d.group("central_body", bus)


def solar_wing(w=11800, d=2700, h=220, gap=110, rod=65):
    panels = []
    for i in range(10):
        x = -w / 2 + (i + 0.5) * w / 10
        panel = s3d.box("panel", w=w / 10 - gap, d=d, h=h)
        s3d.material(panel, "painted_metal", color="#1d335d")
        panels.append(s3d.at(panel, x=x))
    spar = s3d.box("wing_spar", w=w, d=rod, h=rod)
    s3d.material(spar, "aluminium", color="#c1c1c1")
    return s3d.group("solar_wing", *panels, spar)


def antenna_panel(w=2100, d=2200, h=1200, t=160):
    base = s3d.box("underside", w=w, d=d, h=t)
    s3d.material(base, "aluminium", color="#c1c1c1")
    housing = s3d.at(s3d.box("housing", w=w * 0.65, d=d * 0.75, h=h - t), z=t * 0.8)
    s3d.material(housing, "aluminium", color="#c1c1c1")
    return s3d.group("antenna_panel", base, housing)
