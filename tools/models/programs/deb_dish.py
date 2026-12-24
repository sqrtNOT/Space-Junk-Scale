import sand3d as s3d


def satellite_dish():
    bowl = s3d.at(dish(), y=10, z=-750)
    rear = s3d.at(rear_framework(), y=-112, z=-735)
    support = s3d.at(feed_support(), y=222, z=-292)
    motor = s3d.at(rear_motor(), y=-285, z=-110)
    arm = s3d.at(side_arm(), x=285, y=-290, z=-35)
    twin = s3d.transform(s3d.copy(arm), mirror="x")
    return s3d.assembly("satellite_dish", bowl, rear, support, motor, arm, twin)


def dish(radius=750, depth=212, thickness=16, tilt=-77.5, rib_w=18):
    profile = s3d.poly(
        [
            (0, 0),
            s3d.spline([(0, 0), (230, 12), (430, 54), (600, 112), (radius, depth)]),
            (radius, depth + thickness),
            s3d.spline(
                [(radius, depth + thickness), (600, 128), (430, 70), (230, 28), (0, thickness)]
            ),
        ]
    )
    bowl = s3d.revolve("bowl", profile)
    s3d.material(bowl, "painted_metal", color="#e7e7e7")
    rib = s3d.wire(
        "back_rib",
        s3d.spline([(120, 0, -20), (300, 0, 12), (490, 0, 62), (660, 0, 122), (radius, 0, depth)]),
        d=rib_w,
    )
    ribs = s3d.at(rib, on=s3d.ring(n=8, r=0, start=22.5))
    s3d.material(ribs, "aluminium", color="#e7e7e7")
    rim = s3d.at(s3d.torus("rim", d=radius * 2, d_wire=20), z=depth - 5)
    s3d.material(rim, "aluminium", color="#e7e7e7")
    bowl = s3d.at(s3d.group("reflector", bowl, ribs, rim), rx=tilt, y=20, z=728)
    return s3d.group("dish", bowl)


def rear_framework(radius=720, height=720, bar=22, tilt=-77.5):
    spoke = s3d.wire("spoke", [(70, 0, -30), (radius, 0, 190)], d=bar)
    spokes = s3d.at(spoke, on=s3d.ring(n=4, r=0, start=45))
    s3d.material(spokes, "aluminium", color="#e7e7e7")
    hub = s3d.at(s3d.cylinder("hub", d=140, h=40), z=-45)
    s3d.material(hub, "aluminium", color="#e7e7e7")
    frame = s3d.at(s3d.group("frame", spokes, hub), rx=tilt, y=122, z=height)
    lower = s3d.wire("lower_brace", [(0, 120, 20), (0, -160, 20), (0, -273, 275)], d=28)
    s3d.material(lower, "aluminium", color="#e7e7e7")
    return s3d.group("rear_framework", frame, lower)


def feed_support(w=350, d=360, h=540, rod=18):
    leg = s3d.wire("leg", [(-w / 2, -d / 2, 0), (-55, 135, h - 30)], d=rod)
    other = s3d.transform(s3d.copy(leg), mirror="x")
    s3d.material([leg, other], "aluminium", color="#e7e7e7")
    feed_horn_placed = s3d.at(feed_horn(), y=158, z=372)
    return s3d.group("feed_support", leg, other, feed_horn_placed)


def feed_horn(diameter=150, length=150, tilt=-102):
    horn = s3d.revolve(
        "horn",
        s3d.poly(
            [
                (27, 0),
                (35, 30),
                (diameter / 2, length - 12),
                (diameter / 2, length),
                (diameter / 2 - 10, length),
                (25, 30),
                (19, 0),
            ]
        ),
    )
    s3d.material(horn, "brass", color="#e7c473")
    collar = s3d.at(s3d.tube("collar", d=112, d_in=82, h=22), z=25)
    s3d.material(collar, "aluminium", color="#e7e7e7")
    horn = s3d.at(s3d.group("feed", horn, collar), rx=tilt, y=-80, z=110)
    return s3d.group("feed_horn", horn)


def rear_motor(w=180, d=300, h=220):
    base = s3d.at(s3d.box("mount", w=120, d=180, h=65), y=35)
    s3d.material(base, "aluminium", color="#e7e7e7")
    body = s3d.at(s3d.cylinder("motor", d=150, h=210), y=130, z=100, rx=90)
    s3d.material(body, "painted_metal", color="#e7e7e7")
    cap = s3d.at(s3d.cylinder("end_cap", d=120, h=35), y=-75, z=100, rx=90)
    s3d.material(cap, "brass", color="#e7c473")
    bracket = s3d.wire("bracket", [(-w / 2, 140, 20), (-w / 2, -80, 130), (-w / 2, -110, 180)], d=22)
    twin = s3d.transform(s3d.copy(bracket), mirror="x")
    s3d.material([bracket, twin], "aluminium", color="#e7e7e7")
    return s3d.group("rear_motor", base, body, cap, bracket, twin)


def side_arm(w=110, d=390, h=110):
    arm = s3d.wire("arm", [(20, 150, 35), (20, -100, 70), (0, -160, 90)], d=32)
    s3d.material(arm, "aluminium", color="#e7e7e7")
    cylinder = s3d.at(s3d.cylinder("actuator", d=65, h=220), x=20, y=130, z=50, rx=90)
    s3d.material(cylinder, "painted_metal", color="#e7e7e7")
    end = s3d.at(s3d.cylinder("terminal", d=90, h=45), x=-20, y=-160, z=90, rx=90)
    s3d.material(end, "brass", color="#e7c473")
    return s3d.group("side_arm", arm, cylinder, end)
