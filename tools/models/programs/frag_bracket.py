import sand3d as s3d
import random

def broken_aluminium_space_bracket(seed=0):
    s3d.facets(10, smooth=False)
    beam = s3d.at(bent_beam(seed=seed + 1), x=-100, y=-20, z=22)
    gusset = s3d.at(corner_gusset(seed=seed + 2), x=-285, y=-100, z=25)
    twin = s3d.transform(s3d.copy(gusset), mirror='x', x=-200)
    stub = s3d.at(snapped_stub(seed=seed + 3), x=-390, y=100, z=65)
    return s3d.assembly('broken_aluminium_space_bracket', beam, gusset, twin, stub)

def bent_beam(seed=1, width=1000, depth=320, height=110, section=100):
    path = [(-width / 2 + section / 2, -depth / 2 + section / 2, height / 2), (-220, -90, height / 2), (220, 65, height / 2), (width / 2 - section / 2, depth / 2 - section / 2, height / 2)]
    beam = s3d.wire('bent_aluminium_beam', path, d=section)
    s3d.material(beam, 'aluminium', color='#9da9a8', roughness=0.65)
    fracture = s3d.at(fractured_end(seed=seed + 10), x=-450, y=-110, z=5)
    broken = s3d.at(broken_end(seed=seed + 11), x=445, y=110, z=5)
    return s3d.group('bent_beam', beam, fracture, broken)

def fractured_end(seed=11, width=100, depth=100, height=100):
    outline = s3d.poly([(-width / 2, -depth / 2), (-width * 0.3, -depth * 0.4), (-width * 0.15, -depth * 0.22), (width * 0.12, -depth * 0.28), (width / 2, -depth * 0.1), (width * 0.4, depth * 0.2), (width * 0.12, depth * 0.12), (-width * 0.1, depth / 2), (-width * 0.4, depth * 0.25), (-width / 2, 0)])
    body = s3d.extrude('jagged_fracture', outline, height)
    s3d.material(body, 'aluminium', color='#b0b9b2', roughness=0.7)
    shard = s3d.hull('projecting_fracture_shard', [(-25, -20, 15), (-45, -10, 30), (-30, 25, 20), (-15, 10, 48), (-30, -10, 72)])
    s3d.material(shard, 'aluminium', color='#c1c9c1', roughness=0.65)
    return s3d.group('fractured_end', body, shard)

def broken_end(seed=12, width=110, depth=100, height=100):
    body = s3d.extrude('broken_beam_tip', s3d.poly([(-width / 2, -depth / 2), (width * 0.35, -depth / 2), (width / 2, -depth * 0.1), (width * 0.2, depth * 0.15), (width * 0.4, depth / 2), (-width * 0.4, depth / 2), (-width / 2, 0)]), height)
    s3d.material(body, 'aluminium', color='#929e9c', roughness=0.7)
    return body

def corner_gusset(seed=2, width=190, depth=190, height=90, thickness=18):
    plate = s3d.extrude('triangular_gusset', s3d.poly([(-width / 2, -depth / 2), (width / 2, -depth / 2), (-width / 2, depth / 2)]), thickness)
    s3d.material(plate, 'aluminium', color='#899998', roughness=0.7)
    plate = s3d.at(plate, z=height / 2 - thickness / 2)
    upper = s3d.extrude('upper_gusset_flange', s3d.poly([(-width / 2, -depth / 2), (width / 2, -depth / 2), (-width / 2, depth / 2)]), thickness)
    s3d.material(upper, 'aluminium', color='#a9b4b0', roughness=0.65)
    upper = s3d.at(upper, z=height - thickness)
    sites = s3d.Frames([s3d.Frame((-45, -45, height)), s3d.Frame((40, -40, height)), s3d.Frame((-40, 40, height))])
    bolts = s3d.at(gusset_bolt(seed=seed + 10), on=sites)
    return s3d.group('corner_gusset', plate, upper, bolts)

def gusset_bolt(seed=12, diameter=25, height=12):
    washer = s3d.cylinder('dark_washer', diameter * 1.35, height * 0.25)
    s3d.material(washer, 'steel', color='#465352', roughness=0.8)
    head = s3d.at(s3d.cylinder('bolt_head', diameter, height), z=height * 0.15)
    s3d.material(head, 'aluminium', color='#c1c9c2', roughness=0.6)
    slot = s3d.at(s3d.box('bolt_slot', diameter * 0.65, 3, 2), z=height * 1.2)
    s3d.material(slot, 'steel', color='#343f3e')
    return s3d.group('gusset_bolt', washer, head, slot)

def snapped_stub(seed=3, diameter=72, length=190):
    shaft = s3d.wire('snapped_aluminium_stub', [(-10, -90, 20), (-15, 0, 40), (0, 100, 65)], d=diameter)
    s3d.material(shaft, 'aluminium', color='#a8b2ad', roughness=0.65)
    cap = s3d.at(s3d.cylinder('pale_broken_stub_end', diameter * 0.9, 12), x=0, y=94, z=62, rx=-72)
    s3d.material(cap, 'aluminium', color='#c9d0c7', roughness=0.7)
    return s3d.group('snapped_stub', shaft, cap)
