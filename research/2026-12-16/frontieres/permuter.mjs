// node permuter.mjs   (Node >= 20, aucune dépendance, sortie JSON sur stdout)
// Contrôle exploratoire, conditionnel aux 12 paires et aux trois modèles.
// Dans chaque lot, p[g] désigne le groupe dont on associe x au y du groupe g.
// Les deux cartes, les deux lettres, les deux positions et les trois modèles
// changent ensemble. Ni les sorties y ni les appartenances aux plis ne bougent.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

const source = '../recalage/marges.csv';
const buf = readFileSync(new URL(source, import.meta.url));
const sha256 = createHash('sha256').update(buf).digest('hex');
assert.equal(sha256, 'e63d01f46726344727af1e776893a664dcd7ec611be6261210bf9ae39295c1e8');
const models = ['sft','rlvr','qwen'];
const range = (n, f=i=>i) => Array.from({length:n}, (_,i)=>f(i));
const sum = a => a.reduce((s,x)=>s+x,0);
const mean = a => sum(a)/a.length;
const [header,...lines] = buf.toString('utf8').trim().split(/\r?\n/);
const cols = header.split(',');
const rows = lines.map(l=>Object.fromEntries(l.split(',').map((x,i)=>
  [cols[i], ['model','lot'].includes(cols[i]) ? x : Number(x)])));
assert.equal(rows.length,576);

// 24 strates par lot, chacune avec six paires de noms.
// Strate = modèle × lettre vraie × position du votant fautif × parité de carte.
const lots = range(2,()=>range(24,()=>Array(6).fill(null)));
for(let r=0;r<rows.length;r+=2){
  const a=rows[r], b=rows[r+1];
  for(const key of ['model','i','j','h','lot','pair','scale']) assert.equal(a[key],b[key]);
  assert(a.right===0 && b.right===1 && a.scale>0);
  const m=models.indexOf(a.model), l=+(a.lot==='en'), g=a.pair-6*l;
  assert(m>=0 && a.lot===(l?'en':'fr') && a.pair===Math.floor(a.i/2));
  assert(g>=0 && g<6 && [0,1].includes(a.j) && [0,1].includes(a.h));
  const group=lots[l][8*m+4*(a.i%2)+2*a.j+a.h];
  assert.equal(group[g],null);
  const d=k=>(a[k]-b[k])/a.scale;
  const x=d('mask')-d('blind'), y=d('reg')-d('tag');
  assert(Number.isFinite(x) && Number.isFinite(y));
  group[g]={m,x,y};
}
assert(lots.flat(2).every(Boolean));

function permutations(v){
  if(!v.length) return [[]];
  return v.flatMap(a=>permutations(v.filter(b=>b!==a)).map(t=>[a,...t]));
}
const perms=permutations(range(6));
assert.equal(new Set(perms.map(p=>p.join(''))).size,720);

// Calcul direct de contrôle. Les moyennes de x et y et la pente commune
// sont ajustées à nouveau en excluant toute la paire test des trois réseaux.
function direct(p){
  const base=[0,0,0], gain=[0,0,0];
  for(let fold=0;fold<12;fold++){
    let xx=0, xy=0;
    const test=[];
    for(let l=0;l<2;l++) for(const G of lots[l]){
      const tr=range(6).filter(i=>6*l+i!==fold);
      const mx=mean(tr.map(i=>G[p[l][i]].x)), my=mean(tr.map(i=>G[i].y));
      for(let i=0;i<6;i++){
        const u=G[p[l][i]].x-mx, v=G[i].y-my;
        if(6*l+i===fold) test.push([G[i].m,u,v]);
        else {xx+=u*u; xy+=u*v;}
      }
    }
    assert(xx>0 && test.length===24);
    for(const [m,u,v] of test){
      base[m]+=v*v;
      gain[m]+=v*v-(v-u*xy/xx)**2;
    }
  }
  return {base,gain};
}

// Forme accélérée du même ajustement. u,v sont d'abord centrés sur les six.
// En retirant g, les sommes centrées d'entraînement perdent 6/5 de u_g²
// et de u_g v_g. Les résidus test par rapport aux cinq valent 6/5 de u_g,v_g.
// Cette identité de centrage évite de réutiliser les données test dans la pente.
const c=6/5;
const tables=lots.map(lot=>{
  const xx=range(6,()=>[0,0,0]);
  const xy=range(6,()=>range(6,()=>[0,0,0]));
  for(const G of lot){
    const m=G[0].m, mx=mean(G.map(a=>a.x)), my=mean(G.map(a=>a.y));
    for(let j=0;j<6;j++){
      const u=G[j].x-mx;
      xx[j][m]+=u*u;
      for(let i=0;i<6;i++) xy[i][j][m]+=u*(G[i].y-my);
    }
  }
  const fullXX=sum(xx.map(sum));
  return perms.map(p=>{
    const folds=p.map((j,i)=>({X:xx[j],Y:xy[i][j],dropX:c*sum(xx[j]),dropY:c*sum(xy[i][j])}));
    return {p,folds,fullXX,fullXY:sum(folds.map(f=>sum(f.Y)))};
  });
});
function score(a,b){
  const xx=a.fullXX+b.fullXX, xy=a.fullXY+b.fullXY;
  const gain=[0,0,0];
  for(const t of [a,b]) for(const f of t.folds){
    const beta=(xy-f.dropY)/(xx-f.dropX);
    for(let m=0;m<3;m++) gain[m]+=c*c*beta*(2*f.Y[m]-beta*f.X[m]);
  }
  return gain;
}
const {base,gain}=direct([perms[0],perms[0]]);
for(const [i,j] of [[0,0],[0,54],[21,501],[719,719]]){
  const ref=direct([perms[i],perms[j]]), fast=score(tables[0][i],tables[1][j]);
  for(let m=0;m<3;m++) assert(Math.abs(ref.gain[m]-fast[m])<1e-10);
}
const minRelative=g=>Math.min(...g.map((v,m)=>v/base[m]));
const obsTotal=sum(gain), obsMin=minRelative(gain), tol=1e-10;
const counts=[0,0,0], top=[];
let n=0, nMin=0;
for(const a of tables[0]) for(const b of tables[1]){
  const g=score(a,b);
  n++;
  for(let m=0;m<3;m++) if(g[m]>=gain[m]-tol) counts[m]++;
  if(sum(g)>=obsTotal-tol) top.push({fr:a.p,en:b.p,sumMseGain:sum(g)/96});
  if(minRelative(g)>=obsMin-tol) nMin++;
}
assert.equal(n,518400);
assert.equal(top.length,2);
assert.equal(nMin,53);
assert.deepEqual(counts,[55,29,15]);
console.log(JSON.stringify({
  source,sha256,models,n,folds:12,tol,includesIdentity:true,
  mseCodingParity:base.map(v=>v/96),
  mseCodingParityAndSharedSlope:base.map((v,m)=>(v-gain[m])/96),
  sumMseGain:obsTotal/96,minRelativeGain:obsMin,
  atLeastObserved:{sumMseGain:top.length,minRelativeGain:nMin,byModel:counts},
  top
},null,2));
