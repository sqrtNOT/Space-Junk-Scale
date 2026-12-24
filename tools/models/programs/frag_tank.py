import sand3d as s3d
import random

def spring_beach_burst_spherical_fuel_tank(seed=0):
    s3d.facets(24, smooth=True)
    ground = bare_sand_ground(seed=seed + 1)
    shell = s3d.at(broken_spherical_shell(seed=seed + 2), z=30)
    seam = s3d.at(welded_shell_seam(seed=seed + 3), z=30)
    pipe = s3d.at(central_pipe_fitting(seed=seed + 4), z=510)
    return s3d.assembly('spring_beach_burst_spherical_fuel_tank', ground, shell, seam, pipe)

def bare_sand_ground(seed=1, width=1000, depth=920, height=24):
    outline = s3d.poly([(-width / 2, -depth * 0.36), (-width * 0.34, -depth * 0.46), (-width * 0.08, -depth / 2), (width * 0.29, -depth * 0.43), (width * 0.49, -depth * 0.12), (width / 2, depth * 0.22), (width * 0.24, depth * 0.48), (-width * 0.19, depth / 2), (-width * 0.46, depth * 0.16), (-width / 2, -depth * 0.19)])
    ground = s3d.extrude('bounded_bare_sand', outline, height)
    s3d.displace(ground, 3, 90, seed=seed, faces='top', direction='+Z', step=32)
    s3d.material(ground, 'sand', color='#c9c1a9', roughness=0.95)
    return ground

def broken_spherical_shell(seed=2, diameter=820, height=510, wall=12):
    with s3d.facets(48, smooth=True):
        shell = s3d.at(s3d.sphere('curved_broken_steel_shell', diameter), z=height - diameter)
        shell = s3d.split(shell, s3d.Frame((0, 0, 0)), keep='above')
        shell = s3d.shell(shell, wall)
        notch = s3d.extrude('front_burst_cut', s3d.poly([(-310, 170), (-210, 225), (-150, 180), (-80, 240), (-20, 190), (60, 235), (140, 170), (220, 220), (310, 160), (270, 390), (-260, 390)]), 420)
        notch = s3d.at(notch, y=260, rx=90)
        shell = s3d.cut(shell, notch)
        side = s3d.extrude('side_burst_cut', s3d.poly([(-220, 190), (-130, 230), (-80, 180), (-20, 220), (50, 170), (140, 210), (220, 160), (240, 390), (-240, 390)]), 350)
        side = s3d.at(side, x=160, rx=90, rz=90)
        shell = s3d.cut(shell, side)
    s3d.material(shell, 'steel', color='#929d9e', roughness=0.69)
    return shell

def welded_shell_seam(seed=3, diameter=832, height=510, width=22):
    with s3d.facets(12, smooth=True):
        seam = s3d.torus('raised_weld_bead', diameter, width)
        seam = s3d.at(seam, z=height - diameter / 2 - width / 2)
        s3d.material(seam, 'steel', color='#697778', roughness=0.65)
    return s3d.group('welded_shell_seam', seam)

def central_pipe_fitting(seed=4, height=120, flange_d=142, stem_d=62):
    with s3d.facets(16, smooth=True):
        base = s3d.cylinder('pipe_mount_flange', flange_d, 14)
        s3d.material(base, 'steel', color='#6c7778', roughness=0.65)
        stem = s3d.at(s3d.cylinder('short_pipe_stem', stem_d, height - 22), z=10)
        s3d.material(stem, 'steel', color='#9a9f9c', roughness=0.6)
        nut = s3d.at(s3d.extrude('hexagonal_pipe_union', s3d.polygon(6, 92), 28), z=55)
        s3d.material(nut, 'steel', color='#697473', roughness=0.65)
        cap = s3d.at(s3d.cylinder('closed_pipe_cap', 76, 15), z=height - 15)
        s3d.material(cap, 'steel', color='#a1a69e', roughness=0.65)
        tab = s3d.at(s3d.box('cap_locking_tab', 22, 12, 12), x=30, z=height - 10)
        s3d.material(tab, 'steel', color='#626e6d', roughness=0.7)
    return s3d.group('central_pipe_fitting', base, stem, nut, cap, tab)
