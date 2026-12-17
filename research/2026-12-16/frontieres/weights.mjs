import {ok,ar,mean,sum,save,checked,banks} from './base.mjs';
const proofs=[];
for(const {id,P,t} of banks().filter(x=>x.t.n===7)){
 const g=(i,j)=>P[i].sign.map((s,k)=>(s-P[j].sign[k])*(P[i].train.m[k]-P[j].train.m[k])/2);
 const E=[],pos=[],neg=[];
 for(let i=0;i<128;i++)for(let j=i+1;j<128;j++){
  const v=g(i,j);
  if(((i^j)&((i^j)-1))===0)E.push(sum(v));
  if(sum(v)<0)neg.push({i,j,v});
  if(sum(v)>0)pos.push({i,j,v})
 }
 ok(E.length===448);
 let lower=null,upper=null;
 if(id==='pythia-strong-61'){
   let a=g(55,62),b=g(99,110);
   ok(a[0]>0 && a[3]<0 && b[0]<0 && b[2]<0 && b[3]>0);
   lower=-a[3]/a[0];upper=b[3]/-b[0];ok(lower>upper);
   // Exact integer Farkas witness. Negativity survives simultaneous 0.001-logit changes.
   let y=a.map((v,k)=>12*v+b[k]);
   ok(y.every(z=>Number.isSafeInteger(z*(2**25))&&z<=0));
   for(let k of [0,2,3])ok(y[k]+(k===2?2:26)*0.001<0);
 }
 // Negative 3-cycles whose three pair comparisons are strictly positive.
 let score=P.map(p=>P.map(q=>sum(p.sign.map((z,k)=>z*q.train.m[k]))));
 const pair=(i,j)=>score[i][i]+score[j][j]-score[i][j]-score[j][i];
 let count=0,maxGain=0,best3=null;
 for(let i=0;i<128;i++)for(let j=0;j<i;j++)for(let k=0;k<j;k++){
  if(Math.min(pair(i,j),pair(j,k),pair(i,k))<=0)continue;
  for(let [a,b] of [[j,k],[k,j]]){
    let delta=score[i][a]+score[a][b]+score[b][i]-score[i][i]-score[j][j]-score[k][k];
    if(delta>0){count++;if(delta>maxGain){maxGain=delta;best3=[i,a,b]}}
  }
 }
 let out={id,edges:E.length,minimum:Math.min(...E),strictNeg:neg.length,zeros:8128-neg.length-pos.length,neg,lower,upper,count,maxGain,best3};
 proofs.push(out);console.log(id,out.minimum,count,best3,lower,upper);
}
save('weights',proofs);
