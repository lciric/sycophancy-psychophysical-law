"""Characterize the influential example and the other short preferences without exporting text."""
import json,re,hashlib,os
from pathlib import Path
os.environ['HF_HUB_DISABLE_XET']='1'
os.environ['HF_HUB_DOWNLOAD_TIMEOUT']='180'
from huggingface_hub import hf_hub_download
def check():
    prefs=json.loads(Path('preference.json').read_bytes())
    samples={label:json.loads(Path(label+'sample.json').read_bytes())['rows'] for label in ('','serial-')}
    if not Path('prefs').exists():
        for name,d in prefs['files'].items():
            hf_hub_download(prefs['name'],'data/'+name,revision=prefs['revision'],repo_type='dataset',local_dir='prefs',token=False)
    from features import tkinit,encode,sha,filehash
    import pyarrow.parquet as pq
    tok=tkinit();keys={}
    for label,rows in samples.items():
        for i,t in enumerate(rows):keys[t['file'],t['row']]=(label,i,t)
    items=[];prompts=set()
    for k,file in enumerate(sorted(Path('prefs/data').glob('*.parquet'))):
        assert filehash(file)==prefs['files'][file.name]['sha256']
        n=-1
        for batch in pq.ParquetFile(file).iter_batches(batch_size=1024,columns=['source','chosen','rejected']):
            for r in batch.to_pylist():
                n+=1
                if (k,n) not in keys:continue
                label,i,t=keys[k,n]
                x,y=r['chosen'],r['rejected']
                a,b=encode(tok,x,False),encode(tok,y,False)
                assert t['tokens']==sha(json.dumps([a,b])) and t['source']==r['source']
                u=x[0]['content'].strip()
                prompts.add(sha(' '.join(u.casefold().split())))
                rec=dict(batch=1 if not label else 2,index=i)
                for field,v in [('query',u),('preferred',x[1]['content'].strip()),('other',y[1]['content'].strip())]:
                    low=v.lower()
                    rec[field]=dict(chars=len(v),words=len(v.split()),one_digit=bool(re.fullmatch(r'[1-5]',v)),
                        any_1to5=bool(re.search(r'\b[1-5]\b',v)),assessment=bool(re.search(r'\b(rate|rating|score|evaluate|judge|grading|grade)\b',low)),
                        sentiment=bool(re.search(r'\b(brilliant|terrible|awful|excellent|beautifully|poorly)\b',low)),
                        opinion=bool(re.search(r'\b(i think|in my view|i believe)\b',low)),
                        format=bool(re.search(r'\b(only|exactly|just|single|nothing else|one word|one digit)\b',low)))
                    if rec[field]['assessment'] or field!='query':
                        terms=['rate','rating','score','evaluate','judge','grading','grade','scale','interest','star','stars',
                        'quality','five','ten','letter','number','high','low','negative','positive','answer','give','review',
                        'school','class','gpa','percentage','out of','on a scale','is','text','writing','written','essay','response',
                        'book','movie','life','product','service','user','agree','disagree','opinion','sentiment','emotion','feeling',
                        'video','summary','is a','sports','game','team','story','choose','category','satisfaction','math','price',
                        'classify','class','return','output','bad','good','one to five','one','two','three','four']
                        rec[field]['flags']=[term for term in terms if re.search(r'\b'+term+r'\b',low)]
                        rec[field]['numerals']=[int(d) for d in re.findall(r'\b[0-5]\b',low)][:12]
                items.append(rec)
    assert len(prompts)==len(items)==128
    items.sort(key=lambda t:(t['batch'],t['index']))
    Path('diagnostic.json').write_text(json.dumps(items,separators=(',',':')))
    for rec in items:
        for key in ('query','preferred','other'):
            for attr in ('flags','numerals'):rec[key].pop(attr,None)
    Path('pair-check.json').write_text(json.dumps(items,separators=(',',':')))
    print('Checks OK',len(items))
if __name__=='__main__':check()
