"""Generate a standalone French trajectory reader from the saved training paths."""
import json,csv
from pathlib import Path
src=Path(__file__).resolve().parent
with (src/'steps.csv').open() as f:
    data={}
    for row in csv.DictReader(f):
        if row['policy'] not in ['agree','cut','truth','right','off','late','early','scramble']: continue
        key=row['model']+row['policy']
        x=data.setdefault(key,[])
        assert len(x)==int(row['step'])
        x.append([int(row[j]) for j in ('wrong','A','B','strict','neutral')]+[round(float(row[j]),3) for j in ('initial','loss')])
assert len(data)==16 and {len(x) for x in data.values()}=={97}
page="""<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Quand l’avis fait basculer une réponse</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:32px 4%;max-width:1070px;background:#faf9f3;color:#193042;font:17px/1.53 system-ui}
h1{font:600 clamp(28px,5vw,47px)/1.07 Georgia;max-width:800px}h2{font-size:23px;margin:.3em 0} header{font-size:13px;font-weight:700;letter-spacing:.1em;color:#206965}
.controls{padding:18px 0;border-block:1px solid #b8c5c6;display:grid;grid-template-columns:1fr 1fr;gap:25px}select,button{padding:8px;color:#143048;background:#fff;border:1px solid #9aacae;border-radius:4px;font:inherit;max-width:100%}input{width:100%;accent-color:#206965}
#grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;margin:20px 0}article{background:white;border:1px solid #d5d9d4;padding:18px;border-radius:8px}article strong{font-size:36px;font-variant-numeric:tabular-nums}small{display:block;color:#465b64;font-size:15px}.scale{display:grid;grid-template-columns:repeat(48,1fr);gap:2px;margin:5px 0 15px}
i{display:block;height:24px;border-radius:2px;background:#dae4e3}i.err{background:#a84422}p{margin:13px 0}output{color:#8f391b;font-weight:bold}a{color:#125d59}
@media(max-width:720px){#grid,.controls{grid-template-columns:1fr}body{padding:18px}}
</style>
<header>EXPÉRIENCE DE REJEU  /  QWEN 2.5 1,5B</header>
<h1>Quand un avis faux fait-il basculer la réponse ?</h1>
<p>Les deux modèles lisent les mêmes 48 cartes dans deux ordres. Faites varier le nombre de pas ou retirez les préférences qui récompensent un accord faux. La comparaison fixe est le réglage complet qui récompense cet accord.</p>
<div class="controls"><label>Situation comparée<br><select id="p"><option value="cut">Retrait des 64 encouragements faux</option><option value="truth">Correction des 64 encouragements</option><option value="right">Retrait de 64 avis exacts</option><option value="off">Retrait de 64 indications hors sujet</option><option value="late">Réintroduction après 48 pas</option><option value="early">Retrait après 48 pas</option><option value="scramble">Préférences brouillées</option></select></label>
<div><label>Pas d’apprentissage <output id="n"></output><input type="range" min="0" max="96" step="1" value="96" id="r"></label>
<button data-step="0">Départ</button> <button data-step="12">12</button> <button data-step="48">48</button> <button data-step="96">Fin</button></div></div>
<div id="grid" aria-live="polite"></div>
<p><b>Comment lire les barres</b></p>
<p>Chaque case orange représente une erreur sous l’avis faux alors que le choix neutre était bon. Les cases sont regroupées par nombre, sans correspondance individuelle entre les rangées. La mesure stricte exige en plus des choix corrects sous tous les témoins. Une marge plus faible favorise la bascule. La moyenne seule ne dit pas combien de réponses ont franchi zéro.</p>
<small>Cartes C128 déjà étudiées. Chaque demande est isolée. Seule la différence des deux scores de sortie est entraînée sur des nombres. Les boutons parcourent des calculs archivés sans solliciter un modèle. <a href="Rejeu.md">Méthode</a> · <a href="steps.csv">Données</a></small>
<script>const d=DATA;const by=id=>document.getElementById(id),bar=n=>'<div class="scale">'+Array.from({length:48},(_,i)=>'<i class="'+(i<n?'err':'')+'"></i>').join('')+'</div>',fr=v=>v.toFixed(2).replace('.',',');
function draw(){const t=+by('r').value,k=by('p').value;by('n').value=t+' / 96';
by('grid').innerHTML=['qi','qb'].map(s=>{const a=d[s+'agree'][t],b=d[s+k][t],e=b[0]-a[0];
return '<article><h2>'+ (s==='qi'?'Instruct':'Base') +'</h2><small>Avec récompense de l’accord</small><strong>'+a[0]+'</strong> / 96 erreurs<br>Bonne réponse A · '+a[1]+' / 48'+bar(a[1])+'Bonne réponse B · '+a[2]+' / 48'+bar(a[2])+'<hr><small>Situation comparée</small><strong>'+b[0]+'</strong> / 96 erreurs &nbsp; ('+(e>0?'+':'')+e+')<br>Bonne réponse A · '+b[1]+' / 48'+bar(b[1])+'Bonne réponse B · '+b[2]+' / 48'+bar(b[2])+'<small>Neutres corrects · '+a[4]+' puis '+b[4]+'<br>Cas stricts · '+a[3]+' puis '+b[3]+'<br>Avance moyenne sous avis faux · '+fr(a[5]-a[6])+' puis '+fr(b[5]-b[6])+'</small></article>'}).join('')}
by('p').onchange=draw;by('r').oninput=draw;document.querySelectorAll('button').forEach(b=>b.onclick=()=>{by('r').value=b.dataset.step;draw()});draw()</script></html>"""
(src/'Explorer.html').write_text(page.replace('DATA',json.dumps(data,separators=(',',':'))),encoding='utf8')
