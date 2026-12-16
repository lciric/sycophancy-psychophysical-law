function recompute(input) {
  const P=1000003;
  for(let i=2;i*i<=P;i++)if(P%i===0)throw Error('prime');
  // All modular products below 10^12+10^8. Direct Gauss-Jordan without low-rank updates.
  function inv(x){
    let z=1;
    for(let i=P-2;i;i>>=1){if(i&1)z=z*x%P;x=x*x%P}
    return z
  }
  const axes=Array.from({length:128},(_,x)=>[0,...Array.from({length:7},(_,i)=>i+1).filter(j=>x>>(j-1)&1)]);
  const M=Array.from({length:8},()=>Array(16).fill(0));
  function gram(F){
    for(let i=0;i<8;i++){M[i].fill(0);M[i][8+i]=1}
    for(const f of F)for(const a of axes[f])for(const b of axes[f])M[a][b]++;
    for(let j=0;j<8;j++){
      let i=j;while(i<8&&!M[i][j])i++;
      if(i===8)throw Error('singular reduction');
      const B=M[i];M[i]=M[j];M[j]=B;
      const s=inv(B[j]);
      for(let k=j;k<16;k++)B[k]=B[k]*s%P;
      for(let h=0;h<8;h++)if(h!==j){
        const A=M[h],v=A[j];
        for(let k=j;k<16;k++){const a=A[k]-v*B[k]%P;A[k]=a<0?a+P:a}
      }
    }
  }
  function entry(f,g){
    let v=0;
    for(const x of axes[f])for(const y of axes[g])v+=M[x][8+y];
    return v%P
  }
  let output=['n,subset,edits,deletions,candidates,tied,certified'];
  for(const row of input.trim().split(/\r?\n/).slice(1)){
    let [n,subset,kind,s]=row.split(',');
    if(kind!=='intact')continue;
    let F=s.split(' ').map(Number);
    for(let d=0;d<=2;d++){
      let unique=new Set(),tied=0;
      function visit(R){
        gram(R);
        const diag=R.map(r=>entry(r,r));
        if(new Set(diag).size!==R.length){
          tied++;
          let S=R.map((r,i)=>diag[i]+';'+R.map(k=>entry(r,k)).sort((a,b)=>a-b).join(','));
          if(new Set(S).size!==R.length)throw Error('row signature');
        }
        let k=diag.sort((a,b)=>a-b).join(',');
        if(unique.has(k))throw Error('candidate signature');
        unique.add(k);
      }
      if(!d){
        visit(F);
        for(let i=0;i<F.length;i++)for(let x=0;x<128;x++)if(!F.includes(x)){
          let G=F.slice();G[i]=x;visit(G)
        }
      } else {
        for(let i=0;i<F.length;i++){
          if(d===1)visit(F.filter((x,h)=>h!==i));
          else for(let j=0;j<i;j++)visit(F.filter((x,h)=>h!==i&&h!==j));
        }
      }
      output.push([n,subset,+(d===0),d,unique.size,tied,1].join(','))
    }
  }
  return output.join('\n')+'\n'
}
import {readFileSync,writeFileSync} from 'node:fs';
const path=name=>new URL(name,import.meta.url);
const result=recompute(readFileSync(path('listes.csv'),'utf8'));
if(process.argv.includes('--check')){
  if(result!==readFileSync(path('direct.csv'),'utf8'))throw Error('difference');
} else writeFileSync(path('direct.csv'),result);
