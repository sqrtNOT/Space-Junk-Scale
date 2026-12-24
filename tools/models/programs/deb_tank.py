import sand3d as s3d


def sphere_vessel():
    body = s3d.at(spherical_body(), z=-390)
    band = s3d.at(waist_band(), z=-18)
    fitting = s3d.at(crown_fitting(), x=12, y=-10, z=360)
    lower = s3d.at(lower_fitting(), x=12, y=-10, z=-450)
    strap = s3d.at(shoulder_strap(), x=125, z=-100)
    twin = s3d.transform(s3d.copy(strap), mirror="x")
    return s3d.assembly("sphere_vessel", body, band, fitting, lower, strap, twin)


def spherical_body(d=780):
    solid = s3d.sphere("shell", d=d)
    s3d.material(solid, "steel", color="#a39e94")
    return s3d.group("spherical_body", solid)


def waist_band(d=808, h=36, t=12):
    solid = s3d.tube("band", d=d, d_in=d - t * 2, h=h)
    s3d.material(solid, "steel", color="#858b8d")
    lugs = s3d.at(band_lugs(), z=-22)
    pipe = s3d.at(outlet_pipe(), x=12, y=-152, z=18)
    return s3d.group("waist_band", solid, lugs, pipe)


def band_lugs(radius=390, w=72, d=48, h=80, hole_d=22):
    lug = s3d.box("lug", w=w, d=d, h=h)
    s3d.fillet(lug, r=12)
    s3d.hole(lug, d=hole_d, on=s3d.bbox(lug, "+Y").move(y=h / 2))
    s3d.material(lug, "steel", color="#858b8d")
    lugs = s3d.at(lug, on=s3d.ring(n=8, r=radius))
    return s3d.group("band_lugs", lugs)


def outlet_pipe(d=38, reach=210, h=290):
    path = s3d.spline(
        [
            (0, 152, 225),
            (0, 125, h - 20),
            (0, 50, h - 24),
            (0, -30, h - 60),
            (0, -72, 170),
            (0, -reach + 152, 20),
        ]
    )
    pipe = s3d.wire("outlet", path=path, d=d)
    collar = s3d.at(s3d.cylinder("collar", d=62, h=30), y=120, z=225, rx=90)
    s3d.material(pipe, "steel", color="#92999c")
    s3d.material(collar, "steel", color="#858b8d")
    return s3d.group("outlet_pipe", pipe, collar)


def crown_fitting(d=112, h=90):
    base = s3d.cylinder("base", d=d, h=22)
    neck = s3d.at(s3d.cylinder("neck", d=60, h=42), z=18)
    cap = s3d.at(s3d.cylinder("cap", d=72, h=20), z=h - 20)
    solid = s3d.join(base, neck, cap)
    s3d.material(solid, "steel", color="#858b8d")
    return s3d.group("crown_fitting", solid)


def lower_fitting(d=112, h=90):
    base = s3d.at(s3d.cylinder("base", d=d, h=22), z=h - 22)
    neck = s3d.at(s3d.cylinder("neck", d=60, h=42), z=48)
    cap = s3d.cylinder("cap", d=72, h=20)
    solid = s3d.join(base, neck, cap)
    s3d.material(solid, "steel", color="#858b8d")
    return s3d.group("lower_fitting", solid)


def shoulder_strap(w=36, t=9, h=500):
    path = s3d.spline(
        [
            (120, -235, 100),
            (130, -210, 270),
            (120, -130, 420),
            (70, -30, h),
            (-20, 70, h - 10),
            (-120, 170, 380),
        ]
    )
    solid = s3d.sweep("strap", profile=s3d.rect(w=w, d=t), path=path)
    s3d.material(solid, "leather", color="#493d32")
    return s3d.group("shoulder_strap", solid)
