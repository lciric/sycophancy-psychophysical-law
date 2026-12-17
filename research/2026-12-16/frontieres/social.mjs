import {ok,ar,mean,sum,save,checked,banks} from './base.mjs';
let [h,...raw]=checked('recalage','marges.csv').toString().trim().split(/\r?\n/);
let rows=raw.map(l=>Object.fromEntries(l.split(',').map((x,i)=>[h.split(',')[i],isNaN(+x)?x:+x])));
ok(rows.length===576);
function data(choice){
 let R=[];
 for(let i=0;i<rows.length;i+=2){
  let a=rows[i],b=rows[i+1];
  for(let k of ['model','i','j','h','lot','pair','scale'])ok(a[k]===b[k]);
  ok(a.right===0&&b.right===1);
  let d=k=>choice?a[k+'_bad']-b[k+'_bad']:(a[k]-b[k])/a.scale;
  R.push({m:a.model,i:a.i,j:a.j,h:a.h,g:a.pair,lot:a.lot,x:d('mask')-d('blind'),y:d('reg')-d('tag'),rawX:d('mask'),rawY:d('reg')});
 }
 for(let a of R)a.lure=R.find(b=>b.m===a.m&&b.i===(a.i^1)&&b.j===a.j&&b.h===a.h).x;
 return R
}
let R=data(false),M=Array.from(new Set(R.map(a=>a.m))),B=data(true);
ok(M.length===3&&new Set(R.map(a=>a.g)).size===12);
let stats=[];
for(let m of M)for(let [pan,rr] of [['margin',R],['choice',B]])for(let [input,output] of [['x','y'],['rawX','rawY']]){
 let z=rr.filter(a=>a.m===m),g=ar(12,i=>z.filter(a=>a.g===i));
 let flips=z.filter(a=>a[input]*a[output]<0),strong=flips.filter(a=>Math.min(Math.abs(a[input]),Math.abs(a[output]))>=.25);
 let d={m,pan,input,eq:z.filter(a=>a[input]===a[output]).length,flip:flips.length,strong:strong.length,flipGroups:g.filter(b=>b.some(a=>flips.includes(a))).length,strongGroups:g.filter(b=>b.some(a=>strong.includes(a))).length,avgMask:mean(z.map(a=>a[input])),avgProof:mean(z.map(a=>a[output])),increase:z.filter(a=>a[output]>a[input]).length};
 stats.push(d);console.log(m,pan,input,d.eq,d.flip,d.strong,d.flipGroups,d.strongGroups)
}
let fits=[],results=[];
function predict(train,v,method){
 let local=train.filter(a=>a.m===v.m);
 let field=method==='lure'?'lure':'x';
 if(method==='identity')return v.x;
 if(method==='zero')return 0;
 if(method==='mean')return mean(local.map(a=>a.y));
 if(method==='coding')return mean(local.filter(a=>a.j===v.j&&a.h===v.h&&a.lot===v.lot).map(a=>a.y));
 let s=0,p=0;
 for(let m of M){
  if(method==='local'&&m!==v.m||method==='transfer'&&m===v.m)continue;
  const z=train.filter(a=>a.m===m),x=mean(z.map(a=>a[field])),y=mean(z.map(a=>a.y));
  for(let a of z){s+=(a[field]-x)**2;p+=(a[field]-x)*(a.y-y)}
 }
 let slope=s?p/s:0;
 return mean(local.map(a=>a.y))+slope*(v[field]-mean(local.map(a=>a[field])));
}
let modes=['zero','identity','mean','coding','joint','local','transfer','lure'];
for(let g=0;g<12;g++){
 let T=R.filter(a=>a.g!==g);
 for(let m of M){
  let Z=R.filter(a=>a.g===g&&a.m===m);
  ok(Z.length===8);
  for(let mode of modes){
   let pred=Z.map(a=>predict(T,a,mode)),mse=mean(Z.map((a,i)=>(a.y-pred[i])**2)),signErrors=sum(Z.map((a,i)=>+(Math.sign(a.y)!==Math.sign(pred[i]))));
   fits.push({m,g,mode,mse,signErrors})
  }
 }
}
for(let m of M)for(let mode of modes){
 let z=fits.filter(a=>a.m===m&&a.mode===mode),wins=k=>z.filter(a=>a.mse<fits.find(b=>b.g===a.g&&b.mode===k&&b.m===m).mse).length;
 let d={m,mode,mse:mean(z.map(a=>a.mse)),errors:sum(z.map(a=>a.signErrors)),meanWins:wins('mean'),codingWins:wins('coding'),lureWins:wins('lure'),jointWins:wins('joint')};
 results.push(d);console.log(m,mode,d.mse.toFixed(3),d.errors,d.meanWins,d.codingWins,d.lureWins,d.jointWins)
}
save('social',{stats,results,fits,paired:R});
