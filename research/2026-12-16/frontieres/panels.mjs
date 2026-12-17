import {ok,ar,mean,sum,save,checked,banks} from './base.mjs';
function fw(x){
 let a=x.slice();
 for(let m=1;m<x.length;m*=2)for(let i=0;i<x.length;i++)if(!(i&m)){
   const u=a[i],v=a[i+m];a[i]=u+v;a[i+m]=u-v
 }
 return a
}
const pop=i=>i.toString(2).replaceAll('0','').length;
function count(X,left,right){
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
   if(i!==right||j!==left)continue;let x=A[i].map((a,c)=>A[j][c]-a),s=x.reduce((p,y)=>p+y*y,0n);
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
   if(i===right&&j===left)return delta.map((e,t)=>[e,energies.slice(t+2).reduce((a,b)=>a+b,0n),BigInt(U)**2n])
 }
 return {strict,weak,admissible,better,examples,focal}
}
function subsets(n,k){
 if(k===0)return [[]];if(n<k)return [];
 return [...subsets(n-1,k),...subsets(n-1,k-1).map(a=>[...a,n-1])]
}
const out=[];
for(let {id,P,t} of banks().filter(x=>x.t.n===7)){
 for(let [i,j] of [[54,109],[34,97]]){
  let A=ar(16,c=>count(P.map(a=>[a.test.m[c]]),i,j)),B=count(P.map(a=>a.train.m),i,j),M=A.reduce((m,a)=>a[0][2]>m?a[0][2]:m,1n);
  let normalized=A.map(a=>a.map(([e,h,u])=>[e*(M/u),h*(M/u)]));
  for(let panels of [subsets(16,7),subsets(8,4).map(s=>s.flatMap(k=>[2*k,2*k+1]))]){
   let better=0,worse=0,stronger=0,ratios=ar(6,()=>[]);
   for(let p of panels){
    let delta=ar(6,k=>p.reduce((r,c)=>r+normalized[c][k][0],0n));
    let den=ar(6,k=>p.reduce((r,c)=>r+normalized[c][k][1],0n));
    better+=+delta.every(x=>x<0n);worse+=+delta.every(x=>x>0n);
    stronger+=+delta.every((x,k)=>x*B[k][1]>=B[k][0]*den[k]);
    for(let k=0;k<6;k++)ratios[k].push(1+Number(delta[k])/Number(den[k]))
   }
   let d={id,i,j,n:panels.length,size:panels[0].length,better,worse,stronger,limits:ratios.map(a=>[Math.min(...a),Math.max(...a)]),train:B.map(([x,d])=>1+Number(x)/Number(d))};
   out.push(d);console.log(id,i,j,d.n,better,worse,stronger);
  }
 }
}
save('panels',out);
