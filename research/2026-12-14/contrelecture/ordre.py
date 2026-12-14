"""Compléter le croisement entre ordre des ancres et sens de codage.
Règle par bras N, C, E. Réutiliser les deux autres cellules de tulu.py."""
import extension as ex
from tulu import stages,form,AutoTokenizer
scales={'down':'5 (very good) to 1 (very bad)','downR':'5 (very bad) to 1 (very good)'}
def anchors(t,p,k):
    return form(t,'',k).replace('1 (very bad) to 5 (very good)',scales[p])
if __name__=='__main__':
    ex.ask=anchors
    for s in stages:
        t=AutoTokenizer.from_pretrained(s,local_files_only=True)
        m=ex.load(s)
        ex.score(m,t,'anchor-'+s,[(p,k) for p in scales for k in 'NCE'])
        del m
