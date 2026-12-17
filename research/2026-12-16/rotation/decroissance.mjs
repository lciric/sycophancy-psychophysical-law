let rng=219;
let R=()=>((rng=(Math.imul(1664525,rng)+1013904223)>>>0)/4294967296);
function run(n){
 let M=new Float64Array(9),v=new Float64Array(12),K=new Float64Array(9),C=new Float64Array(64),Z=new Float64Array(24);
 for(let i=0;i<8;i++)for(let j=0;j<3;j++)Z[3*i+j]=2*((i>>j)&1)-1;
 for(let tr=1;tr<=n;tr++){
  let trace=0;for(let i=0;i<9;i++){M[i]=Math.floor(R()*21)-10;trace+=M[i]*M[i]}
  let den=Math.ceil(trace/(4+3*R()));if(!den)continue;
  for(let i=0;i<9;i+=3)for(let j=0;j<9;j+=3)K[i+j/3]=(M[i]*M[j]+M[i+1]*M[j+1]+M[i+2]*M[j+2])/den;
  let feasible=0;
  for(let a=0;a<4;a++){
   let x=0,y=0,z=0,u=Z[a*3],v=Z[a*3+1],w=Z[a*3+2],loss=8,pass=true;
   for(let j=0;j<4;j++){
    let f=u-Math.tanh(x/2),g=v-Math.tanh(y/2),h=w-Math.tanh(z/2);
    x+=K[0]*f+K[1]*g+K[2]*h;y+=K[3]*f+K[4]*g+K[5]*h;z+=K[6]*f+K[7]*g+K[8]*h;
    let q=(1+Math.exp(-u*x))*(1+Math.exp(-v*y))*(1+Math.exp(-w*z));
    if(q>loss-1e-6){pass=false;break}loss=q
   }
   if(!pass)continue;
   feasible|=(1<<a)|(1<<(7-a));
   for(let j=0;j<8;j++)C[a*8+j]=C[63-(a*8+j)]=(Z[j*3]-u)*x+(Z[j*3+1]-v)*y+(Z[j*3+2]-w)*z;
  }
  for(let i=0;i<8;i++)if(feasible&(1<<i))for(let j=i+1;j<8;j++)if((feasible&(1<<j))&&C[8*i+j]+C[8*j+i]<-1e-5)for(let k=j+1;k<8;k++)if((feasible&(1<<k))&&C[8*j+k]+C[8*k+j]<-1e-5&&C[8*k+i]+C[8*i+k]<-1e-5){
   let a=C[8*i+j]+C[8*j+k]+C[8*k+i],b=C[8*i+k]+C[8*k+j]+C[8*j+i];if(Math.max(a,b)>1e-5)return {tr,den,M:Array.from(M),ids:a>b?[i,j,k]:[i,k,j],gain:Math.max(a,b)}
  }
 }
 return null
}
console.log(run(500000));