"""Run one Sand3D program written by Dust and save its triangles, normals, colours and kinds of surface.

Model-written code, so build_models.py runs this inside a sandbox: no network, read-only disk apart from the output.
usage: run_program.py program.py out.npz [options as JSON: strip (part names to leave out), limit]
"""
import ast, json, re, sys
import bpy, numpy as np

src = open(sys.argv[1]).read()
tree = ast.parse(src)
defs = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
builds = any(isinstance(x, ast.Call) for n in tree.body
             if not isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom)) for x in ast.walk(n))
if defs and not builds:
    src += f"\n\n{defs[0]}()\n"
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(compile(src, sys.argv[1], "exec"), {"__name__": "__main__"})


def colour(m):
    if not m:
        return (.6, .6, .6)
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                return tuple(n.inputs["Base Color"].default_value)[:3]
    return tuple(m.diffuse_color)[:3]


# small round parts come with thousands of triangles; a few hundred look the same here
OPT = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
LIMIT = OPT.get("limit", 900)
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        if len(o.data.loop_triangles) > LIMIT:
            m = o.modifiers.new("fewer", "DECIMATE"); m.ratio = LIMIT / len(o.data.loop_triangles)


def kind(m, c):
    """0 paint, 1 bare metal, 2 gold foil, 3 solar cells: they shine differently."""
    name = m.name.lower() if m else ""
    r, g, b = c
    if "foil" in name or ("brass" not in name and r > .35 and b < .45 * r and g > .4 * r):
        return 2
    if b > 1.6 * r and b < .35:
        return 3
    return int(any(w in name for w in ("steel", "alumin", "titan", "metal", "chrome", "iron", "copper", "brass")) and "paint" not in name and min(c) < .8)


P, Q, C, S, names = [], [], [], [], []
dg = bpy.context.evaluated_depsgraph_get()
for o in list(bpy.data.objects):
    if o.type != "MESH":
        continue
    chain, q = [], o
    while q:
        chain.append(q.name); q = q.parent
    if "strip" in OPT and any(re.search(OPT["strip"], c, re.I) for c in chain):
        continue                                                    # Dust likes to stand things on sand, feet or a base
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    M = np.array(o.matrix_world)
    N = np.linalg.inv(M[:3, :3]).T
    v = np.array([x.co for x in m.vertices]).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    flip = np.linalg.det(M[:3, :3]) < 0
    cols = [colour(s.material) for s in o.material_slots] or [(.6, .6, .6)]
    kinds = [kind(s.material, c) for s, c in zip(o.material_slots, cols)] or [0]
    for t in m.loop_triangles:
        order = (0, 2, 1) if flip else (0, 1, 2)
        n = np.array([t.split_normals[i] for i in order]) @ N.T
        P.append(v[[t.vertices[i] for i in order]])
        Q.append(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
        C.append(cols[min(t.material_index, len(cols) - 1)])
        S.append(kinds[min(t.material_index, len(cols) - 1)])
    names.append(f"{o.name}:{len(m.loop_triangles)}:{o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else None}:{max(kinds)}")
    e.to_mesh_clear()
np.savez(sys.argv[2], p=np.array(P), n=np.array(Q), c=np.array(C), s=np.array(S))
print(len(P), "triangles;", ", ".join(names))
