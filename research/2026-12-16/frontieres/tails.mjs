import {ok,ar,mean,sum,save,checked,banks} from './base.mjs';
function fw(x){
 let a=x.slice();
 for(let m=1;m<x.length;m*=2)for(let i=0;i<x.length;i++)if(!(i&m)){
   const u=a[i],v=a[i+m];a[i]=u+v;a[i+m]=u-v
 }
 return a
}
const pop=i=>i.toString(2).replaceAll('0','').length;
function count(X){
 const n=X.length,d=Math.log2(n),k=X[0].length;
 let U=1;while(!X.flat().every(x=>Number.isSafeInteger(x*U))){U*=2;ok(U<2**48)}
 let A=X.map(row=>row.map(x=>BigInt(x*U))),H=ar(n,i=>BigInt(pop(i)));
 const cols=ar(k,c=>fw(A.map(r=>r[c]))),G=ar(d+1,t=>ar(n,i=>ar(k,c=>0n)));
 const w=ar(d+1,t=>fw(H.map(x=>x===BigInt(t)?1n:0n)));
 let energies=ar(d+1,i=>0n);
 for(let t=1;t<=d;t++)for(let c=0;c<k;c++){
   const h=cols[c].map((x,i)=>H[i]===BigInt(t)?x:0n),f=fw(h);
   for(let i=0;i<n;i++){G[t][i][c]=f[i];energies[t]+=h[i]*h[i]}
 }
 let strict=0,weak=0,admissible=0,better=ar(d-1,()=>0),examples=[],focal=[];
 for(let i=0;i<n;i++)for(let j=0;j<i;j++){
   let x=A[i].map((a,c)=>A[j][c]-a),s=x.reduce((p,y)=>p+y*y,0n);
   let v=0n,delta=[];
   for(let t=1;t<=d;t++){
     // Change of energy at this order, for one transposition.
     v+=2n*s*(w[t][0]-w[t][i^j]);
     for(let c=0;c<k;c++)v+=2n*x[c]*(G[t][i][c]-G[t][j][c]);
     if(t<d){delta.push(-v);better[t-1]+=+(v>0n)}
   }
   ok(v===0n);
   if(delta.every(u=>u<0n)){strict++;if(examples.length<6)examples.push([j,i]);ok(pop(i^j)%2===1)}
   if(delta.every(u=>u<=0n)&&delta.some(u=>u<0n))weak++;
   if(delta.every(u=>u>0n))admissible++;
   if(i===109&&j===54)focal=delta.map((e,t)=>1+Number(e)/Number(energies.slice(t+2).reduce((a,b)=>a+b,0n)))
 }
 return {strict,weak,admissible,better,examples,focal}
}
let dummy=ar(8,i=>ar(3,j=>i>>j&1));ok(count(dummy).strict===0);
[dummy[0],dummy[7]]=[dummy[7],dummy[0]];ok(count(dummy).strict>0);
const out=[];
for(const {id,P,t} of banks().filter(x=>x.t.n===7)){
 for(const [panel,M] of Object.entries({train:P.map(x=>x.train.m),first:P.map(x=>x.test.m.slice(0,7)),last:P.map(x=>x.test.m.slice(-7)),full:P.map(x=>x.test.m)})){
  let row={id,panel,...count(M)};out.push(row);console.log(id,panel,row.strict,row.weak,row.admissible,row.better[0])
 }
}
save('tails',out);
