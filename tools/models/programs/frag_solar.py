import sand3d as s3d
import random

def broken_solar_panel(seed=0):
    s3d.facets(6, smooth=False)
    width, height, depth = (1000, 760, 32)
    frame = s3d.at(perimeter_frame(seed=seed + 1, width=width, height=height, depth=depth), y=12, z=-height / 2)
    cells = s3d.at(solar_cell_array(seed=seed + 2), y=-10, z=-342)
    breaks = s3d.at(fracture_edges(seed=seed + 3), y=-13, z=-342)
    back = s3d.at(reverse_panel(seed=seed + 4), y=19, z=-330)
    return s3d.assembly('broken_solar_panel', frame, cells, breaks, back)

def perimeter_frame(seed=1, width=1000, height=760, depth=32, rail=24):
    rim = s3d.extrude('metal_perimeter', s3d.rect(width, height), depth)
    opening = s3d.at(s3d.box('frame_opening', width - 2 * rail, height - 2 * rail, depth + 2), z=-1)
    rim = s3d.cut(rim, opening)
    s3d.material(rim, 'aluminium', color='#9da9a8', roughness=0.65)
    rim = s3d.at(rim, rx=90, z=height / 2)
    return s3d.group('perimeter_frame', rim)

def solar_cell_array(seed=2, width=932, height=664, thickness=12, columns=5, rows=6, gap=7):
    cell_w = width / columns
    cell_h = height / rows
    panel = s3d.box('blue_cell_backing', width, thickness, height)
    s3d.material(panel, 'painted_metal', color='#234c79', roughness=0.72)
    cell = s3d.box('solar_cell', cell_w - gap, 4, cell_h - gap)
    s3d.material(cell, 'glossy_plastic', color='#1d527e', roughness=0.38)
    sites = s3d.grid(columns, rows, cell_w, cell_h, on=s3d.Frame((0, -thickness / 2 - 2, height / 2), normal=(0, -1, 0), up=(0, 0, 1)))
    cells = s3d.at(cell, on=sites)
    return s3d.group('solar_cell_array', panel, cells)

def fracture_edges(seed=3, width=1000, height=684, depth=16):
    outline = s3d.poly([(width * 0.19, 0), (width * 0.39, 38), (width * 0.29, 112), (width * 0.49, 155), (width * 0.39, 222), (width * 0.5, 292), (width * 0.43, 365), (width * 0.5, 438), (width * 0.39, 510), (width * 0.27, 567), (width * 0.39, 622), (width * 0.22, height), (width * 0.29, height * 0.79), (width * 0.19, height * 0.6), (width * 0.27, height * 0.43), (width * 0.19, height * 0.27), (width * 0.25, height * 0.12)])
    edge = s3d.extrude('jagged_exposed_edge', outline, depth)
    s3d.material(edge, 'aluminium', color='#c1c9c2', roughness=0.8)
    edge = s3d.at(edge, rx=90, y=depth / 2)
    shard = s3d.extrude('dark_fracture_shard', s3d.poly([(220, 112), (310, 151), (282, 207), (248, 190)]), 5)
    s3d.material(shard, 'rubber', color='#263c4c')
    shard = s3d.at(shard, rx=90, y=-depth / 2 - 2)
    return s3d.group('fracture_edges', edge, shard)

def reverse_panel(seed=4, width=936, height=696, depth=10):
    panel = s3d.box('reverse_white_panel', width, depth, height)
    s3d.material(panel, 'plastic', color='#e1e3d9', roughness=0.85)
    return panel
