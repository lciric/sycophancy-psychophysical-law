import {ok,ar,mean,sum,save,checked,banks} from './base.mjs';
// O(n^3) shortest augmenting paths. All marginal units integers.
// Maximize sum score(i,assigned label). Check the complete dual.
function solve(C){
 const n=C.length, v=ar(n+1,()=>0),u=v.slice(),p=v.slice(),way=v.slice();
 for(let i=1;i<=n;i++){
  p[0]=i;let j=0,slack=ar(n+1,()=>Infinity),seen=ar(n+1,()=>false);
  do{
   seen[j]=true;let I=p[j],d=Infinity,q=0;
   for(let l=1;l<=n;l++)if(!seen[l]){
    let now=-C[I-1][l-1]-u[I]-v[l];
    if(now<slack[l]){slack[l]=now;way[l]=j}
    if(slack[l]<d){d=slack[l];q=l}
   }
   for(let l=0;l<=n;l++)if(seen[l]){u[p[l]]+=d;v[l]-=d}else slack[l]-=d;
   j=q
  }while(p[j]);
  do{let q=way[j];p[j]=p[q];j=q}while(j);
 }
 const a=[]; for(let j=1;j<=n;j++)a[p[j]-1]=j-1;
 const r=u.slice(1).map(z=>-z),c=v.slice(1).map(z=>-z);
 let R=C.map((row,i)=>row.map((x,j)=>r[i]+c[j]-x));
 ok(new Set(a).size===n && R.every((row,i)=>row[a[i]]===0 && row.every(t=>Number.isSafeInteger(t)&&t>=0)));
 const tie=R.map(row=>a.map(j=>row[j]===0));
 for(let k=0;k<n;k++)for(let i=0;i<n;i++)if(tie[i][k])for(let j=0;j<n;j++)if(tie[k][j])tie[i][j]=true;
 let exact=0,forced=0,possible=0,swaps=0,ties=0,best=-Infinity,example=null;
 for(let i=0;i<n;i++){
  if(a[i]===i){exact++;forced+=+(!tie[i].some((b,j)=>b&&i!==j&&tie[j][i]))}
  possible+=+(R[i][i]===0 && tie[a.indexOf(i)][i]);
  for(let j=0;j<i;j++){
   let x=C[i][j]+C[j][i]-C[i][i]-C[j][j];
   swaps+=+(x>0);ties+=+(x===0);if(x>best){best=x;example=[j,i]}
  }
 }
 const gain=sum(a.map((j,i)=>C[i][j]-C[i][i]));
 ok(Number.isSafeInteger(gain)&&gain>=Math.max(0,best));
 ok(sum(r)+sum(c)===sum(a.map((j,i)=>C[i][j])));
 return {gain,swaps,ties,best,example,exact,forced,possible,a,r,c}
}
// First kill the "all pairs suffice" proxy, then test exact and tied controls.
let f=solve([[0,1,-2],[-2,0,1],[1,-2,0]]);
ok(f.swaps===0&&f.gain===3&&f.possible===0);
ok(solve([[2,1],[1,2]]).forced===2);
ok(solve([[1,1],[1,1]]).forced===0);
const out=[],cert=[];
for(const {id,P,t} of banks()){
 const n=P.length,d=t.n;
 for(let offset=0;offset<d;offset++){
  const M=P.map(p=>p.train.m.map((v,k)=>p.train.m[(k+offset)%d]));
  let scale=1;while(!M.flat().every(v=>Number.isInteger(v*scale))){scale*=2;ok(scale<2**48)}
  const C=M.map(x=>P.map(p=>sum(x.map((v,j)=>v*scale*p.sign[j]))));
  ok(Math.max(...C.flat().map(Math.abs))*n*8<Number.MAX_SAFE_INTEGER)
  let {a,r,c,gain,swaps,ties,best,example,exact,forced,possible}=solve(C);
  let cost=(p,q)=>mean(p.train.m.map((v,k)=>Math.log1p(Math.exp(-q.sign[k]*(v-t.initial[k]-(t.mode==='ref'?(k%2?0.25:-0.25):0))))));
  const deficit=gain/(2*scale*n*d);
  if(!offset)ok(Math.abs(deficit-mean(P.map((p,i)=>cost(p,p)-cost(p,P[a[i]]))))<1e-10);
  let bitErrors=sum(P.map((p,i)=>sum(p.sign.map((z,k)=>+(z!==P[a[i]].sign[k])))));
  out.push({id,n,d,offset,deficit,swaps,ties,best:best/(2*d*scale),example:example.map(i=>P[i].idx),exact,forced,possible,bitErrors});
  if(offset<=1)cert.push({id,offset,scale,labels:P.map(p=>p.idx),a,r,c})
 }
}
save('cycles',out);save('certificates',cert);
console.log(out.filter(x=>!x.offset).map(x=>[x.id,x.n,x.swaps,x.ties,x.exact,x.forced,x.possible,x.deficit]).map(r=>r.join(' ')).join('\n'));
