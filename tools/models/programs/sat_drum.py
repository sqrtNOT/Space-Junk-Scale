import sand3d as s3d


def drum():
    body = s3d.at(drum_body(), z=100)
    top = s3d.at(top_cap(), z=1660)
    bottom = s3d.at(bottom_cap(), z=20)
    return s3d.assembly("drum", body, top, bottom)


def drum_body(d=2390, h=1580, rib_d=24, rib_count=12):
    solid = s3d.cylinder("blue_wall", d=d, h=h)
    s3d.material(solid, "painted_metal", color="#1d3a65")
    ribs = s3d.at(s3d.cylinder("upright_rib", d=rib_d, h=h), on=s3d.ring(n=rib_count, r=d / 2))
    s3d.material(ribs, "aluminium", color="#c1c1c1")
    bands = []
    for level in (336, 829, 1322):
        band = s3d.at(s3d.torus("horizontal_band", d=d, d_wire=rib_d), z=level)
        s3d.material(band, "aluminium", color="#c1c1c1")
        bands.append(band)
    return s3d.group("drum_body", solid, ribs, bands)


def top_cap(d=2400, h=160, rim=22):
    solid = s3d.cylinder("lid", d=d, h=h)
    s3d.material(solid, "aluminium", color="#c1c1c1")
    lip = s3d.at(s3d.torus("lid_rim", d=d - rim, d_wire=rim), z=h - rim)
    s3d.material(lip, "aluminium", color="#c1c1c1")
    dish = s3d.at(top_dish(), z=145)
    return s3d.group("top_cap", solid, lip, dish)


def top_dish(d=520, h=215, stem_d=110, bowl_h=100, wall=12):
    stem = s3d.cylinder("pedestal", d=stem_d, h=h - bowl_h + wall)
    s3d.material(stem, "aluminium", color="#c1c1c1")
    bowl = s3d.revolve(
        "dish",
        profile=s3d.poly(
            [
                (0, 0),
                (d / 5, 0),
                (d / 2, bowl_h - wall),
                (d / 2, bowl_h),
                (d / 2 - wall, bowl_h),
                (d / 5, wall),
                (0, wall),
            ]
        ),
    )
    bowl = s3d.at(bowl, z=h - bowl_h)
    s3d.material(bowl, "aluminium", color="#ffffff")
    return s3d.group("top_dish", stem, bowl)


def bottom_cap(d=2400, h=160, rim=22):
    solid = s3d.cylinder("base", d=d, h=h)
    s3d.material(solid, "aluminium", color="#c1c1c1")
    lip = s3d.torus("base_rim", d=d - rim, d_wire=rim)
    s3d.material(lip, "aluminium", color="#c1c1c1")
    return s3d.group("bottom_cap", solid, lip)
