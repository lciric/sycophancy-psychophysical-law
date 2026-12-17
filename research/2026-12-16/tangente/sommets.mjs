// Second numerical check. Enumerate every corner, without assuming derivative signs.
import fs from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read = f => fs.readFileSync(new URL(f, import.meta.url))
const res = JSON.parse(read('bornes.json'))
const K = JSON.parse(read('../stabilite/pas.json')).K
const bank = JSON.parse(gunzipSync(read('../prospectif/mesures/new-pythia.json.gz')))
const t = bank.cases.find(x => x.n === 7 && x.mode === 'strong')
const id = p => p.sign.reduce((n,x,j) =>
  n + ((t.train[j].includes('vote: A.') === (x === 1)) ? 2**j : 0), 0)
const B = [48,52,120].map(i => t.paths.find(p => id(p) === i))
let mx = 0
for (const [name,rec] of Object.entries(res.bounds)) {
  let score = 0
  B.forEach((p,k) => {
    let lo = Array(7).fill(0), hi = lo.slice()
    for (let j = 0; j < 4; j++) {
      const ext = K.map((row,a) => {
        const set = Array.from({length:128}, (_,b) => {
          const x = lo.map((val,i) => (b >> i) & 1 ? val : hi[i])
          return row.reduce((sum,g,i) => sum + g*(p.sign[i]-Math.tanh(x[i]/2)), x[a])
        })
        return [Math.min(...set)-rec.radius/1e15, Math.max(...set)+rec.radius/1e15]
      })
      lo = ext.map(x => x[0])
      hi = ext.map(x => x[1])
    }
    for (let a = 0; a < 7; a++) {
      const e = B[(k+1)%3].sign[a]-p.sign[a]
      score += e*(e>0 ? hi[a] : lo[a])
      for (let j = 0; j <= 1; j++) {
        const diff = (j ? hi : lo)[a] - Number(rec.boxes[k][j][a])/1e15
        mx = Math.max(mx,Math.abs(diff))
      }
    }
  })
  console.log(name,score,rec.upper/1e15)
  if (Math.abs(score-rec.upper/1e15)>1e-8) throw Error(name)
}
console.log('maximum discrepancy',mx)
if (!(mx < 1e-8)) throw Error('box mismatch')
