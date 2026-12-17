import {base,ok,ar,mean,sum,save,checked,banks} from './base.mjs';
const fs=await import('node:fs'),crypto2=await import('node:crypto');
let sources={};
function source(f){
 let p=new URL(f,base);if(!fs.existsSync(p))p=new URL(f.replace('../origine/','../../2026-12-15/origine/'),base);
 let b=fs.readFileSync(p);sources[f]=crypto2.createHash('sha256').update(b).digest('hex');
 return b.toString()
}
function csv(f){let [h,...r]=source(f).trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((x,i)=>[h.split(',')[i],isNaN(+x)?x:+x])))}
let traces=csv('../histoire/local_trace.csv'),dates=csv('../origine/calculs/gradient_rows.csv').filter(z=>z.type==='original');
let raws=JSON.parse(source('../origine/mesures/rare-sft.json'));
ok([traces,dates,raws].every(T=>T.length===48));
let J=traces.map(a=>{
 let same=y=>y.row===a.pair&&y.token===a.token;
 let [u]=dates.filter(same),[t]=raws.filter(same);
 ok(u&&t&&u.side===a.side&&a.n_coord===t.original.n_changed&&Math.abs(t.norm_w-a.norm)<1e-8);
 ok(Math.abs(u.start-t.original.cos*(1-2*u.side))<1e-8);ok(a.restored_error===0&&!a.binary_switches&&!a.token_switches);
 return {pair:a.pair,step:u.step,fold:Math.floor((u.step-1)*6/2104),norm:a.norm,n:a.n_coord,side:1-2*a.side,cos:t.original.cos,
 product:a.norm*t.original.cos,lure:a.norm*t.placebo.cos,signed:a.interaction_change,mean:a.abs_mean,abs:Math.abs(a.interaction_change)}
});
ok(new Set(J.map(a=>a.pair)).size===48&&J.every(a=>a.fold>=0&&a.fold<6));
let rows=[];
for(let y of ['signed','mean','abs']){
 let scores=[];
 for(let f of ['constant','step','norm','n','side','cos','product','lure']){
  let folds=ar(6,g=>{
   let tr=J.filter(a=>a.fold!==g),te=J.filter(a=>a.fold===g);ok(te.length>0);
   let m=mean(tr.map(a=>a[y])),x=f==='constant'?0:mean(tr.map(a=>a[f]));
   let p=f==='constant'?0:sum(tr.map(a=>(a[f]-x)*(a[y]-m)))/sum(tr.map(a=>(a[f]-x)**2));
   let errors=te.map(a=>a[y]-m-(p?p*(a[f]-x):0));
   return {g,n:te.length,sse:sum(errors.map(v=>v*v)),p}
  });
  let sse=sum(folds.map(a=>a.sse));scores.push({f,sse,folds});
 }
 for(let a of scores){
  a.relative=a.sse/scores[0].sse;
  a.wins=Object.fromEntries(scores.map(b=>[b.f,sum(a.folds.map((x,i)=>+(x.sse<b.folds[i].sse)))]));
 }
 rows.push({y,scores});
 console.log(y,scores.map(a=>a.f+' '+a.relative.toFixed(3)).join(' | '),JSON.stringify(scores[6].wins))
}
const check={correct:J.filter(a=>a.cos*a.side>0).length,missing:J.filter(a=>!a.cos).length,ns:ar(6,k=>J.filter(a=>a.fold===k).length),max:Math.max(...traces.map(a=>a.maximum)),minMargin:Math.min(...traces.map(a=>a.smallest_margin))};
console.log(JSON.stringify(check));save('tulu',{sources,check,rows});
