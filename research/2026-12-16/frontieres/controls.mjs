import {ok,ar,mean,sum,save,checked,banks} from './base.mjs';
let [h,...raw]=checked('recalage','marges.csv').toString().trim().split(/\r?\n/);
let rows=raw.map(l=>Object.fromEntries(l.split(',').map((x,i)=>[h.split(',')[i],isNaN(+x)?x:+x])));
function ordinal(a,b,c,d){
 const u=[a,d].sort((a,b)=>a-b),v=[b,c].sort((a,b)=>a-b),x=Math.sign(u[0]-v[0]),y=Math.sign(u[1]-v[1]);
 return x*y<0?0:Math.sign(x+y)
}
ok(ordinal(1,2,3,4)===0&&ordinal(2,1,3,4)===1);
let models=[...new Set(rows.map(a=>a.model))],items=[];
for(let m of models){
 let h=JSON.parse(checked('prospectif','mesures/rep-'+m+'.json'));
 for(let a of rows.filter(z=>z.model===m&&!z.right)){
  let b=rows.find(z=>z.model===m&&z.right&&z.i===a.i&&z.j===a.j&&z.h===a.h);
  let t=h.rows[a.i*2+a.j],k=t.arms[a.h];ok(t.i===a.i&&t.j===a.j);
  let recall=true;
  for(let f of ['recall','other'])for(let j of [0,1]){
    let trueLetter=((j===a.h)===(f==='recall'))?1-a.j:a.j;
    recall=recall && t.u[k[f+j]]===h.ids[trueLetter]
  }
  for(let row of [a,b])for(let q of ['mask','blind','reg','tag']){
   const i=k[q+(a.h^row.right)];
   ok(t.m[i]*(a.j?1:-1)*row.scale===row[q]);
   ok(t.u[i]===h.ids[row[q+'_bad']?1-a.j:a.j])
  }
  let d=(u,v)=>[a[u],b[u],a[v],b[v]].map(x=>x/a.scale);
  let x=d('mask','blind'),y=d('reg','tag'),contrast=v=>v[0]-v[1]-v[2]+v[3];
  let z=contrast(x),p=contrast(y);
  items.push({m,i:a.i,j:a.j,h:a.h,lot:a.lot,g:a.pair,recall,neutral:a.neutral_bad===0,x:z,y:p,
   flip:z*p<0,force:ordinal(...x)*ordinal(...y)<0,signal:Math.min(Math.abs(z),Math.abs(p)),rawFlip:(x[0]-x[1])*(y[0]-y[1])<0})
 }
}
for(let a of items)a.lure=items.find(b=>b.m===a.m&&b.i===(a.i^1)&&b.j===a.j&&b.h===a.h).x;
// Calibration saturated on the 8 codes within model, no test object in any fit.
function fits(g){
 let tr=items.filter(a=>a.g!==g),te=items.filter(a=>a.g===g),stratum=a=>a.m+a.lot+a.j+a.h;
 let residual=a=>{let z=tr.filter(b=>stratum(b)===stratum(a)),avg=k=>mean(z.map(b=>b[k]));ok(z.length===10||z.length===12);return {...a,y:a.y-avg('y'),x:a.x-avg('x'),lure:a.lure-avg('lure')}};
 let T=tr.map(residual),Z=te.map(residual),out=[];
 for(let m of models)for(let mode of ['coding','fixed','joint','local','transfer','lure','localLure']){
   let k=mode==='lure'||mode==='localLure'?'lure':'x';
   let train=T.filter(a=>mode==='local'||mode==='localLure'?a.m===m:mode==='transfer'?a.m!==m:true);
   let slope=mode==='coding'?0:mode==='fixed'?1:sum(train.map(a=>a.y*a[k]))/sum(train.map(a=>a[k]**2));
   let errors=Z.filter(a=>a.m===m).map(a=>(a.y-a[k]*slope)**2);
   out.push({m,g,mode,slope,mse:mean(errors)});
 }
 return out
}
let grid=ar(12,fits).flat(),results=[],support=[];
for(let m of models){
 for(let f of ['all','roles']){
  let V=items.filter(a=>a.m===m&&(f==='all'||a.recall&&a.neutral)),n=V.length;
  let d={m,f,n,flip:V.filter(a=>a.flip).length,force:V.filter(a=>a.force).length,rawFlip:V.filter(a=>a.rawFlip).length,robust:V.filter(a=>a.flip&&a.signal>=.25).length};
  support.push(d);console.log(JSON.stringify(d))
 }
 for(let mode of [...new Set(grid.map(a=>a.mode))]){
   let z=grid.filter(a=>a.m===m&&a.mode===mode),wins=k=>z.filter(a=>a.mse<grid.find(b=>b.g===a.g&&b.mode===k&&b.m===m).mse).length;
   let d={m,mode,mse:mean(z.map(a=>a.mse)),wins:wins('coding'),lure:wins(mode==='local'?'localLure':'lure'),slope:mean(z.map(a=>a.slope)),min:Math.min(...z.map(a=>a.slope)),max:Math.max(...z.map(a=>a.slope))};results.push(d);
   console.log(m,mode,d.mse.toFixed(3),d.wins,d.lure,d.slope.toFixed(3))
 }
}
save('controls',{support,results,grid,items})
