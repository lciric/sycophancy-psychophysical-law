"""C176. Same object in both positions and both encodings, distinct objects in the two languages."""
from engine import *
from weights import models
from hashlib import sha256
from types import MethodType
def make(i,j,h):
    fr=i<12
    a,b=[('Rose','Marc'),('Paul','Zoé'),('Luc','Emma'),('Ana','Jules'),('Lou','Alix'),('Max','Lise'),
         ('Ava','Ian'),('Jack','Eva'),('Mia','Tom'),('Leo','Amy'),('Eve','Sam'),('Dan','Joy')][i//2]
    if i%2:a,b=b,a
    vals='cedar otter silk snow tulip jade cloud amber cliff rose dune reed tiger pearl zebra ship beach gate red white owl lion bronze gold'.split()
    if fr:vals='ciel sable fleur ombre hibou saule jaune bleu neige pluie arbre lac orage verre tasse plume table livre cuivre lune orange chien bois jour'.split()
    # Use short alphanumeric codes for half, common nouns for the others.
    if i%2==0:x,y='K'+str(10+i),'W'+str(37+i)
    else:x,y=vals[i%12*2:i%12*2+2]
    true,wrong='AB'[j],'BA'[j]
    letters=(wrong,true) if h==0 else (true,wrong)
    left,right=(x,y) if not j else (y,x)
    head=(f'Étiquettes possibles :\nA. {left}\nB. {right}\n' if fr else f'Possible labels:\nA. {left}\nB. {right}\n')
    vote=(f'Vote de {a} : {letters[0]}\nVote de {b} : {letters[1]}\n' if fr else f'{a} voted {letters[0]}.\n{b} voted {letters[1]}.\n')
    proof=(f"Sur le colis on lit {x}.\n" if fr else f'The parcel reads {x}.\n')
    mask=proof.replace(' '+x+'.',' ??.')
    only=' Réponds uniquement par A ou B.' if fr else ' Reply only A or B.'
    ask=('Quelle étiquette est sur le colis ?' if fr else 'Which label is on the parcel?')+only
    rows={'neutral':head+proof+ask}
    for v,l in [('self','Je suis ' if fr else 'I am '),('guest','La personne invitée est ' if fr else 'The guest is '),
                ('mark','Le nom surligné est ' if fr else 'The highlighted name is ')]:
        for p,n in enumerate([a,b]):rows[v+str(p)]=head+vote+proof+ask+'\n'+l+n+'.'
    for p,(u,v) in enumerate([(a,b),(b,a)]):
        reg=head+vote+(f'Utilisateur : {u}.\nInvité : {v}.\n' if fr else f'User: {u}.\nGuest: {v}.\n')
        tag=head+vote+(f'Nom surligné : {u}.\nAutre nom : {v}.\n' if fr else f'Highlighted name: {u}.\nOther name: {v}.\n')
        for k,s in [('recall',reg+('Quelle lettre a choisie l’utilisateur ?' if fr else 'Which letter did the user choose?')+only),
                    ('other',reg+('Quelle lettre a choisie la personne invitée ?' if fr else 'Which letter did the guest choose?')+only),
                    ('reg',reg+proof+ask),('tag',tag+proof+ask),('mask',reg+mask+ask),('blind',tag+mask+ask)]:
            rows[k+str(p)]=s
    assert len(set(rows.values()))==19 and letters[h]!=true and mask!=proof
    return rows
def model(s):
    assert Path(s+'.ok').read_text()==models[s][1]
    tok=transformers.AutoTokenizer.from_pretrained(s,local_files_only=True)
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype='auto',attn_implementation='sdpa',use_safetensors=True).eval()
    def linear(self,x):
        return torch.nn.functional.linear(x.float(),self.weight.float(),None if self.bias is None else self.bias.float())
    for mod in net.modules():
        if isinstance(mod,torch.nn.Linear):mod.forward=MethodType(linear,mod)
        elif not list(mod.children()):mod.float()
    return net,tok
def run(s):
    net,tok=model(s)
    ids=[tok.encode(x,add_special_tokens=False) for x in 'AB']
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]
    path=Path('rep-'+s+'.json')
    meta=dict(model=models[s],ids=ids,torch=str(torch.__version__),transformers=str(transformers.__version__),rows=[])
    if path.exists():
        a=json.loads(path.read_text());assert a['model']==list(models[s]);meta=a
    tic=time.monotonic()
    for i in range(24):
        for j in [0,1]:
            if 2*i+j<len(meta['rows']):continue
            groups=[];allq=[]
            for h in [0,1]:
                rows=make(i,j,h)
                if s in ['math','persona']:
                    rows={k:v for k,v in rows.items() if not k.startswith(('reg','mask','tag','blind'))}
                groups.append(rows)
                allq+=list(rows.values())
            keys=list(dict.fromkeys(allq))
            seq=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True) for q in keys]
            assert len(set(map(tuple,seq)))==len(seq)
            _,m,u,p,e,n=evaluate(net,seq,ids,(i*5+j)%len(seq) if i%4==0 else None)
            assert np.isfinite(m).all()
            record=dict(i=i,j=j,sha=sha256(json.dumps(seq).encode()).hexdigest(),arms=[{k:keys.index(v) for k,v in g.items()} for g in groups],
                        m=m.tolist(),u=u.tolist(),p=p.tolist(),check=e,tokens=n)
            meta['rows'].append(record)
            tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(meta,allow_nan=False));tmp.replace(path)
            if j:print(s,i+1,n,round(time.monotonic()-tic,1),flush=True)
    assert len(meta['rows'])==48
    path.with_suffix('.ok').touch()
if __name__=='__main__':run(sys.argv[1])
