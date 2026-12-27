# Satellites at true scale

Every tracked satellite, rocket stage and piece of debris around Earth, with each pixel shaded only by the area they really cover.

Space junk maps usually draw each object as at least one pixel. With the whole Earth in view a pixel is tens of kilometres across, so a screw and a space station both look like a floating city. Here an object that covers a ten-millionth of a pixel lights it by a ten-millionth. At true brightness the sky around Earth is black. In the opening view on a 1440 × 900 screen, one-pixel dots overstate the area by about 50 million times. The number depends on pixel size, so it changes with your screen and zoom.

**Live:** https://sqrtnot.github.io/Space-Junk-Scale/ - write-up on [my portfolio](https://sqrtnot.github.io/satellites-at-true-scale.html)

## What you can do

- Drag the divider between the usual map, faked with one dot per object, and the accurate one.
- Raise the brightness evenly until something shows.
- Show only satellites, rocket stages or debris.
- Run time at up to 600× speed. "Real time" always returns to now.
- Zoom from geostationary orbit down to one spacecraft, drawn as a 3D model at its real size.
- Search all 35,000 objects by name or catalogue number. The address bar then links to that object, for example [#20580](https://sqrtnot.github.io/Space-Junk-Scale/#20580) for Hubble.
- See how much of the sky everything in orbit would cover if it were all overhead, next to the Moon and to air traffic.

## How it works

Each object is a few rectangles whose total area is its average cross-section. A WebGL 2 shader works out the exact overlap of each rectangle with each pixel and adds it to a floating-point buffer. There is no minimum size, and total light is conserved as objects move between pixels. Objects above about 8 pixels switch to a 3D model, scaled so that the area it covers, averaged over every direction, equals the object's catalogue area.

Orbits are Kepler motion plus the steady drift caused by Earth's equatorial bulge (J2). Against SGP4, the standard model, the median error is about 11 km while the data is fresh and about 150 km after two weeks. About 3 in 100 are more than 100 km out even with fresh data.

## What is real and what is estimated

These counts are for the data of 24 December 2026.

- **Orbits:** 20,938 of 35,433 objects use published elements. For the rest the height, shape and tilt are real, but which way the orbit faces, where its low point is and the position along it are random.
- **Sizes:** about 23,000 objects have catalogued dimensions. About 9,000 pieces of debris are sized from radar cross-section with NASA's Size Estimation Model, assuming a 70 cm radar wavelength, and about 3,500 get the median for their type. The total should be right to within a factor of two.
- **Not drawn:** debris too small to track. ESA's estimates put it at about 0.25% of the total area.
- **Air traffic:** the number of airliners in the air (10,000) and their average size (340 m²) are rough estimates. They come from about 105,000 scheduled flights a day averaging 2 to 2.5 hours, and a fleet of roughly 60 percent narrowbody, 20 percent widebody and 20 percent regional jets.

## Running locally

There's no build step. The page loads files from `data/`, so serve the folder over HTTP:

```bash
python3 -m http.server 8741
```

Then open http://localhost:8741.

`node tests/check.mjs` runs the page's own orbit code and checks it against stored SGP4 positions, the Sun-synchronous turn rate, and the size data. `tests/check_against_sgp4.py` compares every published orbit and needs `numpy`, `sgp4` and the raw data below.

## The weekly data update

The live site is the `gh-pages` branch: `main` plus the newest satellite data. `.github/workflows/pages.yml` publishes it on every push, and on Mondays it also fetches a fresh catalogue. The new data only goes live if the totals have changed by a believable amount and the page's own orbit code still agrees with SGP4. If anything fails, the site keeps the data it has. `main` itself is never changed, so the copy of the data there gets old.

To run an update by hand, use "Run workflow" on the Publish action, or locally (needs Node for the check):

```bash
pip install pillow numpy sgp4
python3 tools/update_data.py <download_dir>
```

## Rebuilding the data by hand

`update_data.py` downloads these into one folder and builds from them. `build_data.py` does only the second part (needs Pillow):

| Save as | From |
|---|---|
| `satcat_full.csv` | https://celestrak.org/pub/satcat.csv |
| `gp_*.csv` (one per group) | `https://celestrak.org/NORAD/elements/gp.php?GROUP=<group>&FORMAT=csv` for `active`, `cosmos-1408-debris`, `cosmos-2251-debris`, `fengyun-1c-debris`, `iridium-33-debris`, `visual`, `last-30-days`, and `?SPECIAL=` for `GPZ-PLUS`, `DECAYING` |
| `gcat_satcat.tsv`, `gcat_satcat100k.tsv` | https://planet4589.org/space/gcat/tsv/cat/satcat.tsv and `satcat100k.tsv` |
| `land.json` | https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-110m.json |

```bash
python3 tools/build_data.py <download_dir> data 2026-12-24
```

The orbits are moved to that date, which is written into the first line of `objects.csv` for the page to read. `tests/sgp4_reference.json` must be from the same date, and `update_data.py` rebuilds both.

## The 3D models

`data/models.bin` holds 27 small meshes: 16 satellites and stations, four rocket stages and seven kinds of debris.

The satellites, the stages and four kinds of debris are built in `tools/models/spacecraft.py` from published dimensions and photos of the real thing, using the shapes in `tools/models/kit.py`. The ISS, Tiangong, Hubble, both Starlink versions, OneWeb, the first Iridiums, ICEYE and the Kosmos-3M stage have their own model. Every other satellite and stage gets the closest type, chosen by `pick()` in `index.html`. A stage or a television satellite is therefore typical of its kind, not exact. A piece of debris gets one of the seven kinds at random, whatever its name or real shape.

The other three kinds of debris, a body corner, a boom and a rocket's wall, are [Sand3D](https://github.com/Sandflow-ai/sand3d) programs in `tools/models/programs/`. The corner and the boom were written by [Dust 9B](https://huggingface.co/Sandflow/dust-research-v1-9b), a model that turns a text prompt into such a program. The prompts are in `tools/models/prompts.json`.

All the debris starts as intact parts, which `tools/models/damage.py` then tears, bends and crumples.

To rebuild the meshes, you need NumPy and Pillow:

```bash
python3 tools/models/build_models.py
```

That keeps the three program-made parts as they are. To run their programs again, you also need bubblewrap and a Python with `bpy` and `sand3d`, given as an argument. They run in a sandbox with no network, because they are model output.

## Licence

The code is under the [MIT licence](LICENSE). That doesn't cover the data or the models:

- `data/objects.csv` is built from the sources below and keeps their terms. GCAT is CC BY 4.0, so credit Jonathan McDowell.
- Two of the 27 meshes in `data/models.bin` (`deb_corner` and `deb_truss`) and their programs in `tools/models/programs/` come from Dust 9B, which is CC BY-NC 4.0. Treat them as non-commercial.

## Sources

- Orbits: [CelesTrak](https://celestrak.org/)
- Dimensions: Jonathan McDowell's [General Catalog of Artificial Space Objects](https://planet4589.org/space/gcat/), CC BY 4.0
- Radar size model: [NASA/TP-2019-220302](https://ntrs.nasa.gov/citations/20190028719)
- Small debris counts: [ESA Space Environment Report](https://www.sdo.esoc.esa.int/environment_report/Space_Environment_Report_latest.pdf), September 2026
- Airliner fleet mix: [IATA](https://www.iata.org/en/iata-repository/publications/economic-reports/the-global-commercial-aircraft-fleet/)
- Coastlines: [Natural Earth](https://www.naturalearthdata.com/), via world-atlas
