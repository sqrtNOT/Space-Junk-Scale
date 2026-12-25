// Runs the page's own orbit code (lifted out of index.html) and checks it. usage: node tests/check.mjs
import fs from 'node:fs'
import assert from 'node:assert/strict'
const root = new URL('..', import.meta.url)
const html = fs.readFileSync(new URL('index.html', root), 'utf8')
const cut = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); assert(i >= 0 && j > i, `cannot find ${a}`); return html.slice(i, j) }
const run = new Function('L', 't', `const RE=6378.137,MU=398600.4418,J2=1.08262668e-3,TAU=Math.PI*2,N=L.length,O={},names=[];
for(const k of['a','e','inc','raan','argp','M','n','dO','dw','ci','si','b','area','span'])O[k]=new Float64Array(N)
O.type=new Uint8Array(N);O.known=new Uint8Array(N);O.shape=new Float32Array(4*N);O.np=new Float32Array(N);O.look=new Float32Array(2*N);O.id=new Int32Array(N);const pos=new Float64Array(3*N)
${cut('L.forEach((l,k)=>{', 'const img=await')};${cut('function propagate(){', '// camera space')};propagate();return{O,pos,names,N}`)
const [head, ...rows] = fs.readFileSync(new URL('data/objects.csv', root), 'utf8').trim().split('\n')
const ref = JSON.parse(fs.readFileSync(new URL('tests/sgp4_reference.json', root), 'utf8'))
assert.equal(head.match(/epoch=([\d-]+)/)?.[1], ref.epoch, 'the orbits and the SGP4 reference are from different days')
const { O, pos, N } = run(rows, ref.seconds)

// 1. positions agree with SGP4 (a double-counted J2 term once put these 250 km out)
// Even with everything right, 1 object in 60 is over 100 km out, so the worst one says nothing. The middle and the upper quarter do
const index = new Map([...O.id].map((id, k) => [id, k]))
const err = Object.entries(ref.km).map(([id, p]) => { const k = index.get(+id); return Math.hypot(...p.map((v, i) => v - pos[3 * k + i])) }).sort((a, b) => a - b)
const median = err[err.length >> 1], most = err[Math.floor(err.length * .75)]
assert(err.length >= 60 && median < 20 && most < 60, `orbits are off: median ${median} km, three quarters within ${most} km`)

// 2. nothing is inside the Earth or missing
for (let k = 0; k < N; k++) assert(Math.hypot(pos[3 * k], pos[3 * k + 1], pos[3 * k + 2]) > 6378, `object ${O.id[k]} is underground`)

// 3. sun-synchronous orbits must turn with the Sun, 0.9856 degrees a day
const sso = [...O.a].flatMap((a, k) => O.known[k] && Math.abs(O.inc[k] * 180 / Math.PI - 97.6) < .15 && a > 6840 && a < 6900 ? [O.dO[k] * 86400 * 180 / Math.PI] : [])
const turn = sso.reduce((a, b) => a + b, 0) / sso.length
assert(sso.length > 50 && Math.abs(turn - .9856) < .06, `sun-synchronous orbits turn ${turn} deg/day`)

// 4. every object has a size, and the total is believable (0.68 km2 in December 2026)
const area = O.area.reduce((a, b) => a + b, 0)
assert(O.area.every(v => v > 0) && area > 5e5 && area < 15e5, `total area ${area} m2`)
console.log(`ok: ${N} objects, median ${median.toFixed(1)} km from SGP4 (three quarters of ${err.length} within ${most.toFixed(0)} km), sun-synchronous ${turn.toFixed(3)} deg/day, ${(area / 1e6).toFixed(2)} km2`)
