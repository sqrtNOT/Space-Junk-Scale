"""Make data/models.bin, the small meshes the page draws up close.

The spacecraft, the rocket stages and four kinds of debris are built in spacecraft.py. The other three kinds of debris
are Sand3D programs in programs/, two of them written by Dust 9B from prompts.json.

usage: build_models.py                                    rebuild, taking the three program-made parts from cache/ or the present models.bin
       build_models.py <python with bpy and sand3d>       run their programs again first
Needs numpy and Pillow, and bubblewrap (bwrap) for the sandbox the programs run in.

Every mesh is scaled so that the area it covers, averaged over all directions, is exactly 1 m2. The page then
scales it by the square root of the object's own average area, so a close-up covers the right amount on average.
File, gzipped: uint32 header length, JSON header, then per model positions (int16 x3 + pad), normals (int8 x3 + pad),
colours and kind of surface (uint8 x4), triangle indices (uint16).
"""
import gzip, json, pathlib, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from damage import damage
from spacecraft import BUILD, DAMAGE

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / "cache"
JOBS = {j["name"]: j for j in json.load(open(HERE / "prompts.json"))}
HAND = {f.__name__: f for f in BUILD}
ORDER = list(HAND) + list(JOBS)
BIN = HERE.parent.parent / "data" / "models.bin"


def run(py, name):
    out = CACHE / f"{name}.npz"
    out.unlink(missing_ok=True)
    real = pathlib.Path(py).resolve().parents[2]              # where uv keeps the Python this one links to
    r = subprocess.run(["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
                        "--tmpfs", str(pathlib.Path.home()), "--ro-bind", str(real), str(real),
                        "--ro-bind", str(HERE), str(HERE), "--bind", str(CACHE), str(CACHE), "--unshare-net", "--unshare-pid",
                        "--die-with-parent", py, str(HERE / "run_program.py"), str(HERE / "programs" / f"{name}.py"), str(out)]
                       + [json.dumps(JOBS[name])],
                       capture_output=True, text=True, timeout=180)
    return name, out.exists(), (r.stdout.strip().split("\n")[-1] if out.exists() else r.stderr.strip()[-600:])


def directions(n):
    i = np.arange(n) + .5
    z, a = 1 - 2 * i / n, np.pi * (1 + 5 ** .5) * i
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


def silhouette(tris, d, px=2400):
    """Area covered by the triangles seen from direction d, by filling them into a mask."""
    u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u)
    q = np.stack([tris @ u, tris @ np.cross(d, u)], -1)
    lo = q.min((0, 1)); s = px / (q.max((0, 1)) - lo).max()
    im = Image.new("1", (px + 3, px + 3)); dr = ImageDraw.Draw(im)
    for t in (q - lo) * s:
        dr.polygon([tuple(x) for x in t], fill=1)
    a = np.asarray(im)
    edge = (a[1:] != a[:-1]).sum() + (a[:, 1:] != a[:, :-1]).sum()
    return (a.sum() - edge * .5 * .785) / s ** 2                    # the fill reaches half a pixel past each edge


def pack(name):
    if name in HAND:
        p, n, c, s = HAND[name]().arrays(); steps = DAMAGE.get(name)
    elif (CACHE / f"{name}.npz").exists():
        z = np.load(CACHE / f"{name}.npz"); p, n, c, s = z["p"].astype(float), z["n"], z["c"], z["s"]; steps = JOBS[name].get("damage")
    else:                                                           # not run on this machine: carry the finished mesh over
        b = gzip.decompress(BIN.read_bytes()); k = struct.unpack("<I", b[:4])[0]; h = next(h for h in json.loads(b[4:4 + k]) if h["name"] == name)
        at = 4 + k + h["at"]; return h, b[at:at + h["verts"] * 16 + (h["tris"] * 6 + 3) // 4 * 4], 0
    if steps:
        p, n, i = damage(p, n, np.arange(len(p)), steps); c, s = c[i], s[i]
    keep = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-9 * np.ptp(p) ** 2
    p, n, c, s = p[keep], n[keep], c[keep], s[keep]
    p -= (p.max((0, 1)) + p.min((0, 1))) / 2
    area = np.mean([silhouette(p, d) for d in directions(100)]); p /= np.sqrt(area)
    ext = float(np.abs(p).max())
    key = np.concatenate([np.round(p / ext * 32767).astype(np.int16).reshape(-1, 3),
                          np.round(n * 127).astype(np.int16).reshape(-1, 3),
                          np.repeat(np.round(np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.int16), 3, 0),
                          np.repeat(s.astype(np.int16) * 85, 3)[:, None]], 1)
    v, idx = np.unique(key, axis=0, return_inverse=True)
    assert len(v) < 65536, name
    pad = lambda a, t: np.pad(a, ((0, 0), (0, 1))).astype(t).tobytes()
    blob = pad(v[:, :3], "<i2") + pad(v[:, 3:6], "i1") + v[:, 6:].astype("u1").tobytes() + idx.astype("<u2").tobytes()
    size = np.ptp(p.reshape(-1, 3), axis=0)
    return dict(name=name, verts=len(v), tris=len(p), ext=ext, r=float(np.linalg.norm(p, axis=2).max()),
                size=[round(float(x), 3) for x in size]), blob + b"\0" * (-len(blob) % 4), area


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    todo = list(JOBS) if len(sys.argv) > 1 else []
    with ThreadPoolExecutor(6) as ex:
        for name, ok, msg in ex.map(lambda n: run(sys.argv[1], n), todo):
            print("ok  " if ok else "FAIL", name, msg)
    from multiprocessing import Pool
    with Pool(8) as pool:
        done = pool.map(pack, ORDER, 1)
    head, blobs, at = [], b"", 0
    for h, b, area in done:
        h["at"] = at; at += len(b); head.append(h); blobs += b
        print(f"{h['name']:14s} {h['tris']:6d} tris {h['verts']:6d} verts  covers {area:.4g} m2 on average as built")
    js = json.dumps(head, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    out = gzip.compress(struct.pack("<I", len(js)) + js + blobs, 9, mtime=0); BIN.write_bytes(out)
    print("models.bin", len(out), "bytes")
