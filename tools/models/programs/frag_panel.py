import sand3d as s3d
import random

def spring_beach_aluminium_panel(seed=0):
    s3d.facets(10, smooth=False)
    sheet = s3d.at(crumpled_sheet(seed=seed + 1), z=12)
    crease = s3d.at(diagonal_crease(seed=seed + 2), x=-100, y=-20, z=22)
    rib = s3d.at(raised_rib(seed=seed + 3), x=-190, y=20, z=32)
    other = s3d.at(second_raised_rib(seed=seed + 4), x=170, y=-15, z=29)
    rivets = s3d.at(rivet_row(seed=seed + 5), x=-10, y=-125, z=34)
    hole = s3d.at(torn_hole_lip(seed=seed + 6), x=285, y=100, z=25)
    return s3d.assembly('spring_beach_aluminium_panel', sheet, crease, rib, other, rivets, hole)

def crumpled_sheet(seed=1, width=1000, height=660, thickness=12):
    outline = s3d.poly([(-width / 2, -height * 0.32), (-width * 0.43, -height * 0.43), (-width * 0.24, -height * 0.46), (-width * 0.12, -height * 0.39), (width * 0.08, -height * 0.46), (width * 0.32, -height * 0.43), (width * 0.48, -height * 0.29), (width / 2, height * 0.12), (width * 0.43, height * 0.39), (width * 0.23, height * 0.46), (width * 0.06, height * 0.39), (-width * 0.12, height / 2), (-width * 0.34, height * 0.4), (-width * 0.48, height * 0.12), (-width / 2, -height * 0.12)])
    sheet = s3d.extrude('ragged_aluminium_sheet', outline, thickness)
    opening = s3d.extrude('torn_opening', s3d.poly([(-38, -24), (-15, -39), (30, -26), (43, 8), (12, 32), (-29, 19), (-44, -5)]), thickness * 2)
    opening = s3d.at(opening, x=285, y=100, z=-thickness / 2)
    sheet = s3d.cut(sheet, opening)
    s3d.material(sheet, 'aluminium', color='#c9d1d0', roughness=0.67, metallic=0.65)
    return sheet

def diagonal_crease(seed=2, length=690, width=62, height=22):
    profile = s3d.poly([(-width / 2, 0), (-width * 0.22, height), (width * 0.18, height * 0.65), (width / 2, 0), (width * 0.15, 2), (-width * 0.18, height * 0.55)])
    crease = s3d.extrude('raised_diagonal_fold', profile, length, both=True)
    crease = s3d.at(crease, rx=90, rz=-29)
    s3d.material(crease, 'aluminium', color='#aeb9b9', roughness=0.6)
    return s3d.group('diagonal_crease', crease)

def raised_rib(seed=3, length=390, width=43, height=25):
    profile = s3d.poly([(-width / 2, 0), (-width * 0.22, height), (width * 0.22, height * 0.8), (width / 2, 0), (width * 0.15, 3), (-width * 0.15, height * 0.55)])
    rib = s3d.extrude('stiffening_rib', profile, length, both=True)
    rib = s3d.at(rib, rx=90, rz=-12)
    s3d.material(rib, 'aluminium', color='#d0d6d1', roughness=0.62)
    return s3d.group('raised_rib', rib)

def second_raised_rib(seed=4, length=330, width=35, height=19):
    profile = s3d.poly([(-width / 2, 0), (-width * 0.18, height), (width * 0.22, height * 0.7), (width / 2, 0), (width * 0.12, 2), (-width * 0.12, height * 0.5)])
    rib = s3d.extrude('second_stiffening_rib', profile, length, both=True)
    rib = s3d.at(rib, rx=90, rz=22)
    s3d.material(rib, 'aluminium', color='#c1cfc9', roughness=0.65)
    return s3d.group('second_raised_rib', rib)

def rivet_row(seed=5, count=13, pitch=61, diameter=15):
    head = s3d.dome('rounded_rivet', d=diameter, h=6)
    s3d.material(head, 'aluminium', color='#e1e5df', roughness=0.55)
    heads = s3d.at(head, on=s3d.grid(count, 1, pitch))
    return s3d.group('rivet_row', heads)

def torn_hole_lip(seed=6, width=112, height=92, thickness=10):
    lip = s3d.extrude('torn_metal_lip', s3d.poly([(-width * 0.5, -height * 0.22), (-width * 0.29, -height * 0.48), (width * 0.12, -height * 0.39), (width * 0.49, -height * 0.12), (width * 0.39, height * 0.13), (width * 0.19, height * 0.48), (-width * 0.13, height * 0.34), (-width * 0.49, height * 0.06)]), thickness)
    tool = s3d.extrude('lip_opening', s3d.poly([(-38, -24), (-15, -39), (30, -26), (43, 8), (12, 32), (-29, 19), (-44, -5)]), thickness * 2)
    tool = s3d.at(tool, z=-thickness / 2)
    lip = s3d.cut(lip, tool)
    s3d.material(lip, 'aluminium', color='#d0d6d0', roughness=0.65)
    return lip
