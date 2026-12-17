import {ok,ar,mean,sum,save,checked,banks} from './base.mjs';
// Exact max ratio of gain over coordinate L1 cost, positive-cycle algorithm.
// Vertex i is a physical model. Directed edge i -> j reassigns it label j.
function radius(P){
 let n=P.length,U=1;
 while(!P.every(p=>p.train.m.every(x=>Number.isSafeInteger(x*U)))){U*=2;ok(U<2**48)}
 let A=P.map(p=>P.map(q=>sum(p.sign.map((x,k)=>(q.sign[k]-x)*(p.train.m[k]*U)))));
 let B=P.map(p=>P.map(q=>sum(p.sign.map((x,k)=>Math.abs(q.sign[k]-x)))));
 let a=0,b=1,cycle=[],iterations=0,ratios=[];
 for(;;){
   ok(++iterations<150);
   let G=A.map((row,i)=>row.map((v,j)=>v*b-B[i][j]*a));
   ok(Math.max(...G.flat().map(Math.abs))*(n*n+2)<Number.MAX_SAFE_INTEGER);
   let d=ar(n,()=>0),prev=ar(n,()=>-1),k=0;
   for(let p=0;p<n;p++){
    k=-1;
    for(let i=0;i<n;i++)for(let j=0;j<n;j++){
      let v=d[i]+G[i][j];
      if(v>d[j]){d[j]=v;prev[j]=i;k=j}
    }
    if(k<0)break;
   }
   if(k<0){
    for(let i=0;i<n;i++)for(let j=0;j<n;j++)ok(d[j]-d[i]>=G[i][j]);
    let support=cycle.map(i=>P[i].idx);
    return {radius:a/(b*U),a,b,U,iterations,support,d,ratios}
   }
   for(let i=0;i<n;i++){k=prev[k];ok(k>=0)}
   let v=k;cycle=[];
   do{cycle.push(v);v=prev[v];ok(cycle.length<=n)}while(v!==k);
   cycle.reverse();
   const add=W=>sum(cycle.map((i,t)=>W[i][cycle[(t+1)%cycle.length]]));
   let aa=add(A),bb=add(B);ok(aa*b>bb*a&&bb>0);
   a=aa;b=bb;ratios.push(a/(b*U))
 }
}
let demo=[[-1,1],[1,-1]].map(([s,m],idx)=>({idx,sign:[s],train:{m:[m]}}));
ok(radius(demo).radius===1);
demo[0].train.m[0]=-2;ok(radius(demo).radius===0);
let result=banks().map(({id,P})=>({id,...radius(P)}));ok(result.filter(a=>a.radius>0).length===1);
for(let a of result)if(a.radius)console.log(a.id,a.radius,a.a,a.b,a.U,a.support,a.ratios);
save('radius',result)
