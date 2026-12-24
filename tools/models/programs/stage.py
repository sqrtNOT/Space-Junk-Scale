import sand3d as s3d


def orbital_tank():
    body = s3d.at(tank_body(), x=-100, y=-1000, z=-1100)
    dome = s3d.at(dome_end(), x=-100, y=-4900, z=-1100)
    band = s3d.at(dome_band(), x=-100, y=-4050, z=-1125)
    rear = s3d.at(rear_band(), x=-100, y=2200, z=-1125)
    engine = s3d.at(engine_cluster(), x=-100, y=3500, z=-1150)
    bell = s3d.at(bell_end(), x=-100, y=4900, z=-1150)
    pod = s3d.at(rear_pod(), x=1000, y=3150, z=-1150)
    twin = s3d.transform(s3d.copy(pod), mirror="x", x=-200)
    upper = s3d.at(upper_pod(), x=-100, y=2950, z=550)
    return s3d.assembly("orbital_tank", body, dome, band, rear, engine, bell, pod, twin, upper)


def tank_body(w=2180, d=6800, h=2200):
    solid = s3d.at(s3d.cylinder("silver_body", d=w, h=d), y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "aluminium", color="#f4f4f4")
    return s3d.group("tank_body", solid)


def dome_end(w=2100, d=1300, h=2200):
    solid = s3d.loft(
        "blue_dome",
        s3d.station(z=0, w=w, d=h),
        s3d.station(z=d * 0.35, w=w * 0.94, d=h * 0.94),
        s3d.station(z=d * 0.65, w=w * 0.72, d=h * 0.72),
        s3d.station(z=d * 0.9, w=w * 0.38, d=h * 0.38),
        s3d.station(z=d, w=90, d=100),
    )
    solid = s3d.at(solid, y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#4c6581")
    payload = s3d.at(payload_collar(), y=-1000, z=200)
    return s3d.group("dome_end", solid, payload)


def payload_collar(w=1900, d=1100, h=1800):
    solid = s3d.at(s3d.cylinder("collar", d=w, h=d * 0.65), y=d / 2, z=h / 2, rx=90)
    lip = s3d.at(s3d.cylinder("lip", d=w * 1.02, h=d * 0.12), y=-d * 0.15, z=h / 2, rx=90)
    end = s3d.at(s3d.cone("end", d=w, h=d * 0.3, d2=w * 0.72), y=-d * 0.2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#999999")
    s3d.material(lip, "painted_metal", color="#999999")
    s3d.material(end, "painted_metal", color="#999999")
    return s3d.group("payload_collar", solid, lip, end)


def dome_band(w=2280, d=650, h=2250):
    solid = s3d.at(s3d.cylinder("band", d=w, h=d), y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#999999")
    return s3d.group("dome_band", solid)


def rear_band(w=2280, d=600, h=2250):
    solid = s3d.at(s3d.cylinder("band", d=w, h=d), y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#999999")
    return s3d.group("rear_band", solid)


def engine_cluster(w=2100, d=2300, h=2300):
    solid = s3d.at(s3d.cylinder("engine_core", d=1300, h=d), y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#333333")
    block = s3d.at(s3d.box("engine_block", w=1100, d=1500, h=1200), y=-250, z=550)
    s3d.material(block, "painted_metal", color="#333333")
    top = s3d.at(s3d.sphere("upper_tank", d=950), y=-250, z=1550)
    s3d.material(top, "painted_metal", color="#999999")
    tank = s3d.at(outer_tank(), x=1100, y=-100, z=200)
    twin = s3d.transform(s3d.copy(tank), mirror="x")
    return s3d.group("engine_cluster", solid, block, top, tank, twin)


def outer_tank(w=900, d=1900, h=900):
    solid = s3d.loft(
        "tank",
        s3d.station(z=0, w=100, d=100),
        s3d.station(z=d * 0.12, w=w * 0.8, d=h * 0.8),
        s3d.station(z=d * 0.3, w=w, d=h),
        s3d.station(z=d * 0.7, w=w, d=h),
        s3d.station(z=d * 0.9, w=w * 0.75, d=h * 0.75),
        s3d.station(z=d, w=100, d=100),
    )
    solid = s3d.at(solid, y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#999999")
    return s3d.group("outer_tank", solid)


def bell_end(w=2200, d=1200, h=2300):
    solid = s3d.at(s3d.cone("bell", d=1200, h=d, d2=w), y=-d / 2, z=h / 2, rx=-90)
    s3d.material(solid, "painted_metal", color="#999999")
    return s3d.group("bell_end", solid)


def rear_pod(w=900, d=1200, h=900):
    solid = s3d.loft(
        "pod",
        s3d.station(z=0, w=120, d=120),
        s3d.station(z=d * 0.15, w=w * 0.8, d=h * 0.8),
        s3d.station(z=d * 0.35, w=w, d=h),
        s3d.station(z=d * 0.7, w=w, d=h),
        s3d.station(z=d * 0.9, w=w * 0.75, d=h * 0.75),
        s3d.station(z=d, w=100, d=100),
    )
    solid = s3d.at(solid, y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#999999")
    return s3d.group("rear_pod", solid)


def upper_pod(w=850, d=1100, h=900):
    solid = s3d.loft(
        "upper_pod",
        s3d.station(z=0, w=120, d=120),
        s3d.station(z=d * 0.15, w=w * 0.8, d=h * 0.8),
        s3d.station(z=d * 0.35, w=w, d=h),
        s3d.station(z=d * 0.7, w=w, d=h),
        s3d.station(z=d * 0.9, w=w * 0.75, d=h * 0.75),
        s3d.station(z=d, w=100, d=100),
    )
    solid = s3d.at(solid, y=d / 2, z=h / 2, rx=90)
    s3d.material(solid, "painted_metal", color="#999999")
    return s3d.group("upper_pod", solid)
