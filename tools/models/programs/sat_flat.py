import sand3d as s3d


def satellite():
    bus = s3d.at(panel_body(), x=221, y=-120, z=-100)
    wing = s3d.at(solar_wing(), x=5790, y=-102, z=12)
    support = s3d.at(foot_support(), x=1720, y=-120, z=-912)
    twin = s3d.transform(s3d.copy(support), mirror="x", x=442)
    return s3d.assembly("satellite", bus, wing, support, twin)


def panel_body(w=3022, d=1508, h=200, panel_w=1000, panel_d=1050, panel_h=50):
    base = s3d.box("bus", w=w, d=d, h=h)
    s3d.material(base, "aluminium", color="#c1c1c1")
    panels = s3d.at(
        s3d.box("panel", w=panel_w, d=panel_d, h=panel_h),
        on=s3d.grid(nx=2, px=w / 2),
        z=h - panel_h / 4,
    )
    s3d.material(panels, "painted_metal", color="#2a2a2a")
    return s3d.group("panel_body", base, panels)


def solar_wing(w=8020, depth=510, thickness=55, h=1124, angle=20):
    panels = []
    for i in range(12):
        panel = s3d.box("solar_section", w=w / 12 - 12, d=thickness, h=depth)
        panel = s3d.at(panel, x=-w / 2 + (i + 0.5) * w / 12, y=0, z=-depth / 2)
        s3d.material(panel, "painted_metal", color="#1d3f69")
        panels.append(panel)
    array = s3d.group("array", *panels)
    array = s3d.transform(array, rx=angle, z=h / 2)
    return s3d.group("solar_wing", array)


def foot_support(w=1120, d=1280, h=824, foot_w=525, foot_d=510, foot_h=120, stem_d=95):
    feet = s3d.at(
        s3d.box("foot", w=foot_w, d=foot_d, h=foot_h), on=s3d.grid(nx=1, ny=2, py=d - foot_d)
    )
    stems = s3d.at(
        s3d.cylinder("stem", d=stem_d, h=h - foot_h),
        on=s3d.grid(nx=1, ny=2, py=d - foot_d),
        z=foot_h / 2,
    )
    s3d.material(feet, "aluminium", color="#c1c1c1")
    s3d.material(stems, "aluminium", color="#c1c1c1")
    return s3d.group("foot_support", feet, stems)
