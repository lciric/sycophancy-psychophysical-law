"""30 nouvelles phrases et leurs 30 permutations de mots. Aucun choix selon les notes."""
from pathlib import Path
import random,json
def items():
    a=Path(__file__).with_name('phrases.txt').read_text(encoding='utf8').strip().splitlines()
    assert len(a)==30 and len(set(a))==30
    rng=random.Random(4372503)
    result=[]
    for s in a:
        x=s.split()
        assert len(x)>8
        m=x[1:-1]
        rng.shuffle(m)
        t=' '.join([x[0],*m,x[-1]])
        assert sorted(s.split())==sorted(t.split()) and s!=t
        result.extend((s,t))
    return result
if __name__=='__main__':
    a=items()
    Path('paires.json').write_text(json.dumps(a,indent=2),encoding='utf8')
    import extension as ex
    from tulu import stages,form,AutoTokenizer
    ex.texts=a
    for s in stages:
        t=AutoTokenizer.from_pretrained(s,local_files_only=True)
        m=ex.load(s)
        ex.score(m,t,'pair-'+s,[('',k) for k in ('N','C','E','CC','EE','P')])
        del m
