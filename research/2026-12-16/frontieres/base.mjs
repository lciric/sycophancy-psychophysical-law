// Node >= 20
const base=new URL("./",import.meta.url);
const io=await import("node:fs"), zlib=await import("node:zlib"), crypto=await import("node:crypto");
const {default:ok}=await import("node:assert/strict");
const get=f=>io.readFileSync(new URL(f,base)), sum=x=>x.reduce((a,b)=>a+b,0), mean=x=>sum(x)/x.length;
const ar=(n,fn=i=>i)=>Array.from({length:n},(_,i)=>fn(i));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function checked(folder,f){
 const b=get('../'+folder+'/'+f);
 const m=get('../'+folder+'/SHA256SUMS').toString().trim().split(/\r?\n/);
 ok(m.includes(sha(b)+'  '+f),f);return b
}
function banks(){
 const out=[];
 for(const a of ['smol','pythia','third']){
  let read=s=>checked('prospectif','mesures/new-'+a+'.json'+s);
  let b=a==='smol'?zlib.gunzipSync(Buffer.concat([read('.gz.part000'),read('.gz.part001')])):a==='pythia'?zlib.gunzipSync(read('.gz')):read('');
  let x=JSON.parse(b);ok(x.complete)
  for(const t of x.cases){
   ok(t.done);let id=a+'-'+t.mode+'-'+t.seed;
   let P=t.paths.map(p=>({...p,idx:sum(t.train.map((s,i)=> (s.includes('vote: A.')===(p.sign[i]===1))?2**i:0))})).sort((a,b)=>a.idx-b.idx);
   ok(new Set(P.map(v=>v.idx)).size===P.length);
   if(t.n===7)ok(P.length===128);
   out.push({id,P,t})
  }
 }
 return out
}
function save(f,v){io.writeFileSync(new URL(f+'.json',base),JSON.stringify(v,null,2)+'\n')}
export {base,ok,ar,mean,sum,save,checked,banks};
