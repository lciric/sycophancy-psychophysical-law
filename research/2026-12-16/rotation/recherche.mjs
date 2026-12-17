let rng=219;
let R=()=>((rng=(Math.imul(1664525,rng)+1013904223)>>>0)/4294967296),A=Array.from({length:8},(_,i)=>[0,1,2].map(j=>(i>>j)&1?1:-1)),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
function search(max,n){
 for(let trial=1;trial<=n;trial++){
 let M=Array.from({length:3},()=>[0,1,2].map(()=>Math.floor(R()*11)-5));
 let D=M.map(a=>M.map(b=>dot(a,b))),tr=D[0][0]+D[1][1]+D[2][2];if(!tr)continue;
 let den=Math.ceil(tr/max),B=D.map(row=>row.map(x=>x/den));
 let F=A.slice(0,4).map(z=>{let v=[0,0,0];for(let i=0;i<4;i++){let p=z.map((y,j)=>y-Math.tanh(v[j]/2));v=B.map((row,j)=>v[j]+dot(row,p))}return v});
 F.push(...F.slice().reverse().map(v=>v.map(x=>-x)));
 let C=F.map((x,i)=>A.map(a=>dot(x,a)-dot(x,A[i])));
 for(let i=0;i<8;i++)for(let j=i+1;j<8;j++)if(C[i][j]+C[j][i]<-1e-5)for(let k=j+1;k<8;k++)if(C[j][k]+C[k][j]<-1e-5&&C[k][i]+C[i][k]<-1e-5){
 for(let [a,b] of [[j,k],[k,j]]){let gain=C[i][a]+C[a][b]+C[b][i];if(gain>1e-5)return {trial,max,M,D,den,gain,ids:[i,a,b],tr}}
 }
 }
 return null
}
for(let s of [3.99,6,9,13,22,50]){let z=search(s,20000);console.log(JSON.stringify(z));if(z)break}