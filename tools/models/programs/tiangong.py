"""Tiangong space station. Written by hand from its real dimensions: Dust's version had loose modules.

y is the direction of flight, z points away from Earth. Millimetres.
"""
import sand3d as s3d

WHITE, GREY, CELL = "#e4e4e0", "#8d9296", "#2b3a5c"


def block(name, w, d, h, x, y, z, color):
    b = s3d.at(s3d.box(name, w, d, h), x=x, y=y, z=z - h / 2)
    s3d.material(b, "painted_metal", color=color)
    return b


def tube(name, dia, length, x, y, along, color=WHITE):
    turn = dict(rx=-90, x=x, y=y - length / 2) if along == "y" else dict(ry=90, x=x - length / 2, y=y)
    c = s3d.at(s3d.cylinder(name, dia, length), **turn)
    s3d.material(c, "painted_metal", color=color)
    return c


def station():
    hub = s3d.sphere("hub", 3800)
    s3d.material(hub, "painted_metal", color=WHITE)
    parts = [hub, tube("tianhe_front", 2800, 6000, 0, -4000, "y"), tube("tianhe_rear", 4200, 9500, 0, -11500, "y"),
             tube("tianzhou", 3350, 10000, 0, -21500, "y", "#cfd2d2"), tube("shenzhou", 2800, 8000, 0, 5800, "y", "#b9bfae")]
    for side in (-1, 1):
        parts += [tube("lab", 4200, 11500, side * 7600, 0, "x"), tube("lab_end", 2800, 5000, side * 15700, 0, "x", GREY),
                  tube("lab_mast", 1200, 3000, side * 19400, 0, "x", GREY)]
        for way in (-1, 1):                                         # wings 55 m from tip to tip
            parts.append(block("wing_boom", 500, 4500, 500, side * 20000, way * 2200, 0, GREY))
            parts += [block("wing", 4300, 2650, 100, side * 20000, way * (5600 + i * 2830), 0, CELL) for i in range(8)]
            parts.append(block("ship_wing", 4500, 2000, 80, side * 4200, way * 13650 - 8000, 0, CELL))
        parts += [block("core_wing", 2800, 3000, 100, side * (4000 + i * 3000), -9500, 0, CELL) for i in range(3)]
    return s3d.assembly("tiangong", *parts)


station()
