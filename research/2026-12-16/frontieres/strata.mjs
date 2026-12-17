import {base,ok,ar,mean,sum,save,checked,banks} from './base.mjs';
const fs=await import('node:fs');
let I=JSON.parse(fs.readFileSync(new URL("controls.json",base))).items;
const M=[...new Set(I.map(z=>z.m))],G=ar(12),P=G.map(g=>I.filter(z=>z.g===g));
function permutations(a){return a.length?a.flatMap(f=>permutations(a.filter(u=>u!==f)).map(v=>[f,...v])):[[]]}
let orders=permutations(ar(6)),result=[];
function check(m){
 const T=G.map(g=>P[g].filter(z=>z.m===m).sort((a,b)=>a.i-b.i||a.j-b.j||a.h-b.h));
 for(let L=0;L<2;L++)for(let k=0;k<8;k++){
  let z=ar(6,i=>T[6*L+i][k]);ok(new Set(z.map(a=>[a.i%2,a.j,a.h,a.lot].join())).size===1);
  for(let f of ['x','y']){let mu=mean(z.map(a=>a[f]));for(let a of z)a[f+'c']=a[f]-mu}
 }
 return T
}
let tables=M.map(check),V=tables.flat().flat();
let residuals=G.map(g=>{
 let centered=tables.map(T=>{
  let t=T.flat().map(a=>{let b=T[g].find(z=>z.i%2===a.i%2&&a.j===z.j&&a.h===z.h);
   let q=a.lot===b.lot?.2:0;
   return {g:a.g,x:a.xc+q*b.xc,y:a.yc+q*b.yc}
  });
  let train=t.filter(a=>a.g!==g);
  return {s:sum(train.map(a=>a.x*a.x)),p:sum(train.map(a=>a.x*a.y)),t:t.filter(a=>a.g===g)}
 });
 return centered.map((u,j)=>{
  let slope=v=>sum(v.map(a=>a.p))/sum(v.map(a=>a.s));
  let loss=b=>mean(u.t.map(a=>(a.y-a.x*b)**2));
  let cross=slope(centered.filter((a,k)=>k!==j));
  let local=slope([u]),joint=slope(centered);
  return {g,m:M[j],coding:loss(0),local:loss(local),joint:loss(joint),transfer:loss(cross),fixed:loss(1),slopes:[local,joint,cross]}
 })
}).flat();
const vec=tables.map(T=>[0,6].map(b=>{
  let kernel=ar(6,i=>ar(6,j=>sum(T[i+b].map((a,k)=>a.yc*T[j+b][k].xc))));
  return orders.map(p=>sum(p.map((u,i)=>kernel[i][u])))
}));
let counts=ar(4,i=>0),N=0;
for(let i=0;i<720;i++)for(let j=0;j<720;j++){
 let all=true;
 for(let k=0;k<3;k++){
  let [a,b]=vec[k],win=(a[i]+b[j]>=a[0]+b[0]-1e-10);
  if(win)counts[k]++;all=all&&win
 }
 counts[3]+=+all;N++
}
for(let [k,m] of M.entries()){
 const z=residuals.filter(a=>a.m===m),line={m,atLeast:counts[k],positiveGroups:0};
 for(let f of ['coding','fixed','joint','local','transfer'])line[f]=[mean(z.map(r=>r[f])),z.filter(r=>r[f]<r.coding).length];
 for(let g of G)line.positiveGroups+=+(sum(tables[k][g].map(a=>a.xc*a.yc))>0);
 line.slopes=ar(3,l=>mean(z.map(a=>a.slopes[l])));
 result.push(line);console.log(JSON.stringify(line))
}
ok(N===518400);console.log('joint dominance',counts[3],N);
save('strata',{result,counts,N,residuals})
