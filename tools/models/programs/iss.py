"""International Space Station. Written by hand from its real dimensions: Dust's version had the wrong layout.

x runs along the truss, y is the direction of flight, z points away from Earth. Millimetres.
"""
import sand3d as s3d

WHITE, GREY, GOLD, RAD = "#e4e4e0", "#8d9296", "#b9803a", "#f2f2ee"


def block(name, w, d, h, x, y, z, color):
    b = s3d.at(s3d.box(name, w, d, h), x=x, y=y, z=z - h / 2)
    s3d.material(b, "painted_metal", color=color)
    return b


def module(name, dia, length, x, y, z, along="y", color=WHITE):
    """A pressurised module, centred on x, y, z."""
    turn = {"y": dict(rx=-90, y=y - length / 2, x=x, z=z), "x": dict(ry=90, x=x - length / 2, y=y, z=z),
            "z": dict(x=x, y=y, z=z - length / 2)}[along]
    c = s3d.at(s3d.cylinder(name, dia, length), **turn)
    s3d.material(c, "painted_metal", color=color)
    return c


def station():
    parts = [block("truss", 94000, 2600, 2600, 0, 0, 4500, GREY)]
    for side in (-1, 1):
        for x in (34000, 48500):                                    # four pairs of wings, each wing two blankets on a mast
            for way in (-1, 1):
                parts.append(block("mast", 700, 34000, 700, side * x, way * 19000, 4500, GREY))
                for b in (-1, 1):
                    parts.append(block("blanket", 4600, 33000, 120, side * x + b * 2900, way * 19800, 4500, GOLD))
        for i in (-1, 0, 1):                                        # heat radiators trailing behind the truss
            parts.append(block("radiator", 3000, 21500, 150, side * 13500 + i * 3400, -12500, 3400, RAD))
    parts += [module("destiny", 4300, 8500, 0, 0, 0), module("harmony", 4400, 7200, 0, 8000, 0),
              module("unity", 4500, 5500, 0, -7200, 0), module("adapter", 2200, 2000, 0, -10900, 0, color=GREY),
              module("zarya", 4000, 12000, 0, -17900, 0), module("zvezda", 4100, 13000, 0, -30500, 0),
              module("kibo", 4400, 11200, -7800, 8200, 0, "x"), module("columbus", 4400, 6900, 5700, 8200, 0, "x"),
              module("tranquility", 4400, 6700, -5600, -7200, 0, "x"), module("nauka", 4200, 13000, 0, -27500, -8500, "z"),
              module("dragon", 3700, 7000, 0, 15200, 0)]
    for side in (-1, 1):
        parts.append(block("zvezda_wing", 11000, 2800, 100, side * 7600, -30000, 0, "#27406b"))
    return s3d.assembly("iss", *parts)


station()
