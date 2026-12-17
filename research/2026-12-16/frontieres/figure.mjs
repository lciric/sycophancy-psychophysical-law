import {readFileSync,writeFileSync} from "node:fs";
const read=f=>JSON.parse(readFileSync(new URL(f+'.json',import.meta.url)));
const I=read("strata").result,S=read("tails").filter(a=>a.id==="smol-adam-61"),T=read("tulu").rows;
let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 665" role="img"><title>Comparaison de la vérité et du faux, puis erreur des modèles de prévision</title><rect width="1060" height="665" fill="#faf9f5"/><g font-family="Arial,sans-serif" fill="#132f40">';
function text(x,y,s,size=17,attr=""){svg+='<text x="'+x+'" y="'+y+'" font-size="'+size+'" '+attr+'>'+s+'</text>'}
function line(x1,y1,x2,y2,c,wide=1){svg+='<path d="M'+x1+' '+y1+' L'+x2+' '+y2+'" stroke="'+c+'" stroke-width="'+wide+'" fill="none"/>'}
let blue="#006b79",red="#a74326",gray="#728490",bold='font-weight="bold"',center='text-anchor="middle"';
const fmt=x=>x.toFixed(1).replace('.',',');
text(44,42,"L’histoire la plus régulière peut être fausse",29,bold);
text(44,73,"SmolLM2 sous AdamW   /   Échange de deux historiques sur 128   /   100 = perte de la vraie attribution");
for(let k=0;k<6;k++){
 let x=330+122*k;
 text(x,112,"Degré "+(k+1),15,center);
 for(let [i,p] of ['first','last','full','train'].entries()){
  let v=S.find(a=>a.panel===p).focal[k],y=125+44*i;
  svg+='<rect x="'+(x-58)+'" y="'+y+'" width="116" height="39" rx="3" fill="'+(v<1?red:blue)+'"/>';
  text(x,y+26,fmt(100*v),20,center+' fill="white"')
 }
}
for(let [i,p] of ["7 premières externes","7 dernières externes","16 externes","7 textes appris"].entries())text(45,151+44*i,p,18);
text(45,330,"Rouille   Le faux gagne",16,'fill="'+red+'" '+bold);text(285,330,"Bleu   La vérité gagne",16,'fill="'+blue+'" '+bold);
line(44,352,1012,352,"#bac6c9");
text(44,395,"Une pente commune aide après contrôle du format",26,bold);
text(44,426,"Baisse de l’erreur quadratique sur des paires de noms exclues de l’ajustement");
for(let [i,r] of I.entries()){
 let y=463+i*55;
 text(45,y+10,["Tülu supervisé","Tülu final","Qwen"][i],18,bold);
 for(let [j,m] of ['joint','transfer'].entries()){
  let v=100*(1-r[m][0]/r.coding[0]),x=268+v*15,b=y+j*18;
  line(268,b,x,b,j===0?blue:gray,12);text(x+10,b+5,fmt(v)+" %",16)
 }
}
text(44,627,"Bleu   Pente commune aux trois réseaux",17,'fill="'+blue+'" '+bold);
text(475,627,"Gris   Pente apprise sur les deux autres réseaux",17,'fill="#4e6370" '+bold);
text(44,652,"Chaque réseau conserve son propre calibrage. Réanalyse exploratoire sur 24 objets.",15);
writeFileSync(new URL("comparaison.svg",import.meta.url),svg+'</g></svg>\n');
