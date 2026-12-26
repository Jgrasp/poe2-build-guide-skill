window.treeUpdate=(()=>{
 const TD=JSON.parse(document.getElementById('treeData').textContent),R=TD.radii;
 if(TD.ascFr){document.getElementById('tAscTitle').textContent='Ascendance '+TD.ascFr;document.getElementById('tAscSvg').setAttribute('aria-label',"Arbre d'ascendance "+TD.ascFr)}
 if(TD.classFr)document.getElementById('tSvg').setAttribute('aria-label','Arbre de passifs ('+TD.classFr+'), passifs pris en surbrillance');
 const stageOf={};TD.stages.forEach((s,i)=>s.forEach(id=>{if(!(id in stageOf))stageOf[id]=i}));
 const finalSet=new Set(TD.stages.flat().map(String));
 const RAD={s:110,k:100,n:74,j:62,m:42},ARAD={s:34,k:40,n:40,j:26,m:22};
 const AT=TD.attr||{},ATN={int:['I','Intelligence'],str:['F','Force'],dex:['D','Dextérité']};
 const DEF=(()=>{const c={};Object.values(AT).forEach(v=>c[v]=(c[v]||0)+1);return Object.keys(c).sort((a,b)=>c[b]-c[a])[0]})();
 const atLab=id=>AT[id]&&AT[id]!==DEF;
 function arc(a,b,o){
  const r=R[Math.abs(o)];const dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy);
  if(!o||!r||d>=2*r||d===0)return `M${a.x} ${a.y}L${b.x} ${b.y}`;
  const p=Math.sqrt(r*r-d*d/4)*(o>0?1:-1),cx=a.x+dx/2+p*(dy/d),cy=a.y+dy/2-p*(dx/d);
  const sw=((a.x-cx)*(b.y-cy)-(a.y-cy)*(b.x-cx))>0?1:0;
  return `M${a.x} ${a.y}A${r} ${r} 0 0 ${sw} ${b.x} ${b.y}`}
 const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
 const lab=n=>n.fr||n.n;
 function build(svg,nodes,rad,labelIf){
  let e='',c='',l='';const seen=new Set(),placed=[];
  for(const[id,n]of Object.entries(nodes)){
   for(const[cid,o]of n.c){const k=+id<cid?id+'-'+cid:cid+'-'+id;if(seen.has(k)||!nodes[cid])continue;seen.add(k);e+=`<path data-a="${id}" data-b="${cid}" d="${arc(n,nodes[cid],o)}"/>`}
   const at=rad===RAD&&AT[id];
   c+=`<circle data-id="${id}" class="${n.t}${at?' at-'+at:''}" cx="${n.x}" cy="${n.y}" r="${rad[n.t]}"/>`;
   if(at)l+=`<text data-id="${id}" class="atl at-${at}" x="${n.x}" y="${n.y+rad[n.t]*.55}" text-anchor="middle">${ATN[at][0]}</text>`;
   if(labelIf(id,n)){const txt=rad===RAD&&atLab(id)?'+5 '+ATN[AT[id]][1]:lab(n),fs=rad===RAD?230:62,w=txt.length*fs*.47,g=rad[n.t]+fs*.25;
    const cand=[[n.x,n.y-g,'middle'],[n.x,n.y+g+fs*.8,'middle'],[n.x+g,n.y+fs*.3,'start'],[n.x-g,n.y+fs*.3,'end'],[n.x,n.y-g-fs,'middle'],[n.x,n.y+g+fs*1.8,'middle']];
    const box=([x,y,a])=>{const x0=a==='middle'?x-w/2:a==='start'?x:x-w;return[x0,y-fs*.8,x0+w,y+fs*.2]};
    const hit=b=>placed.some(p=>b[0]<p[2]&&b[2]>p[0]&&b[1]<p[3]&&b[3]>p[1]);
    const ch=cand.find(c=>!hit(box(c)))||cand[0];placed.push(box(ch));
    l+=`<text data-id="${id}"${rad===RAD&&atLab(id)?` class="atn at-${AT[id]}"`:''} x="${ch[0]}" y="${ch[1]}" text-anchor="${ch[2]}">${esc(txt)}</text>`}}
  svg.innerHTML=`<g class="tE">${e}</g><g class="tN">${c}</g><g class="tL">${l}</g>`;
  const xs=Object.values(nodes).map(n=>n.x),ys=Object.values(nodes).map(n=>n.y);
  return {E:[...svg.querySelectorAll('.tE path')],C:[...svg.querySelectorAll('.tN circle')],L:[...svg.querySelectorAll('.tL text')],bb:[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)]}}
 const svg=document.getElementById('tSvg'),asvg=document.getElementById('tAscSvg'),view=document.getElementById('tView'),tip=document.getElementById('tTip'),tipA=document.getElementById('tTipA');
 const isBig=n=>n.t==='n'||n.t==='k';
 const M=build(svg,TD.nodes,RAD,(id,n)=>(isBig(n)&&finalSet.has(id))||atLab(id));
 const A=build(asvg,TD.asc,ARAD,(id,n)=>n.t==='n');
 const ab=[A.bb[0]-300,A.bb[1]-120,A.bb[2]+300,A.bb[3]+70];asvg.setAttribute('viewBox',`${ab[0]} ${ab[1]} ${ab[2]-ab[0]} ${ab[3]-ab[1]}`);
 let vb;const setVB=()=>svg.setAttribute('viewBox',vb.join(' '));
 function fit(ids){const P=ids.map(i=>TD.nodes[i]).filter(Boolean);const xs=P.map(n=>n.x),ys=P.map(n=>n.y),m=700;
  const x0=Math.min(...xs)-m,y0=Math.min(...ys)-m,w=Math.max(...xs)+m-x0,h=Math.max(...ys)+m-y0;
  const ar=(view.clientWidth/view.clientHeight)||1.6;let W=w,H=h;if(W/H<ar)W=H*ar;else H=W/ar;
  vb=[x0-(W-w)/2,y0-(H-h)/2,W,H];setVB()}
 fit([...finalSet]);
 function zoomAt(f,px,py){const r=view.getBoundingClientRect();const fx=(px-r.left)/r.width,fy=(py-r.top)/r.height;
  const W=Math.min(Math.max(vb[2]*f,1200),24000),k=W/vb[2],H=vb[3]*k;vb=[vb[0]+(vb[2]-W)*fx,vb[1]+(vb[3]-H)*fy,W,H];setVB()}
 view.addEventListener('wheel',e=>{e.preventDefault();zoomAt(e.deltaY>0?1.18:1/1.18,e.clientX,e.clientY)},{passive:false});
 const pts=new Map();let lastD=0,moved=false;
 view.addEventListener('pointerdown',e=>{view.setPointerCapture(e.pointerId);pts.set(e.pointerId,[e.clientX,e.clientY]);moved=false;view.classList.add('drag');if(pts.size===2){const[a,b]=[...pts.values()];lastD=Math.hypot(a[0]-b[0],a[1]-b[1])}});
 view.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId))return hover(e);const p=pts.get(e.pointerId);const dx=e.clientX-p[0],dy=e.clientY-p[1];
  pts.set(e.pointerId,[e.clientX,e.clientY]);
  if(pts.size===1){if(Math.abs(dx)+Math.abs(dy)>2)moved=true;const r=view.getBoundingClientRect(),s=Math.max(vb[2]/r.width,vb[3]/r.height);vb[0]-=dx*s;vb[1]-=dy*s;setVB();tip.style.display='none'}
  else if(pts.size===2){moved=true;const[a,b]=[...pts.values()];const d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(lastD&&d)zoomAt(lastD/d,(a[0]+b[0])/2,(a[1]+b[1])/2);lastD=d}});
 const up=e=>{pts.delete(e.pointerId);if(pts.size<2)lastD=0;if(!pts.size)view.classList.remove('drag');if(!moved&&e.type==='pointerup')hover(e)};
 view.addEventListener('pointerup',up);view.addEventListener('pointercancel',up);
 view.addEventListener('pointerleave',()=>{if(!pts.size)tip.style.display='none'});
 const center=f=>{const r=view.getBoundingClientRect();zoomAt(f,r.left+r.width/2,r.top+r.height/2)};
 document.getElementById('tIn').onclick=()=>center(1/1.4);document.getElementById('tOut').onclick=()=>center(1.4);
 let cur=0;document.getElementById('tFit').onclick=()=>fit(TD.stages[cur].map(String));
 function tipHTML(id,n){const fr=!!n.fs;const st=stageOf[+id];
  return `<b>${esc(lab(n))}</b>${n.fr?`<span class="en">${esc(n.n)}</span>`:''}<ul>${(fr?n.fs:n.s).map(s=>`<li>${esc(s)}</li>`).join('')}</ul>${!fr&&n.s.length?'<span class="en">(texte anglais de PoB)</span>':''}${AT[id]?`<div class="atc at-${AT[id]}">À régler sur : <b>${ATN[AT[id]][1]}</b></div>`:''}${st!==undefined?`<div class="st">Pris au palier ${st+1}${goneAt(+id,st)}</div>`:''}`}
 function goneAt(id,st){for(let j=st+1;j<TD.stages.length;j++)if(!TD.stages[j].includes(id))return `, rendu au palier ${j+1}`;return ''}
 function place(t,box,e){const r=box.getBoundingClientRect();let x=e.clientX-r.left+14,y=e.clientY-r.top+14;
  if(x+t.offsetWidth>r.width)x=Math.max(4,e.clientX-r.left-t.offsetWidth-14);if(y+t.offsetHeight>r.height)y=Math.max(4,e.clientY-r.top-t.offsetHeight-14);t.style.left=x+'px';t.style.top=y+'px'}
 let hl=null;
 function hover(e){const t=document.elementFromPoint(e.clientX,e.clientY);const c=t&&t.closest?t.closest('#tSvg circle'):null;
  if(hl&&hl!==c){hl.classList.remove('hl');hl=null}
  if(!c){tip.style.display='none';return}
  const id=c.dataset.id;c.classList.add('hl');hl=c;tip.innerHTML=tipHTML(id,TD.nodes[id]);tip.style.display='block';place(tip,view,e)}
 const aBox=asvg.parentNode;
 asvg.addEventListener('pointermove',e=>{const c=e.target.closest('circle');if(!c){tipA.style.display='none';return}tipA.innerHTML=tipHTML(c.dataset.id,TD.asc[c.dataset.id]);tipA.style.display='block';place(tipA,aBox,e)});
 asvg.addEventListener('pointerdown',e=>{const c=e.target.closest('circle');if(!c){tipA.style.display='none';return}tipA.innerHTML=tipHTML(c.dataset.id,TD.asc[c.dataset.id]);tipA.style.display='block';place(tipA,aBox,e)});
 asvg.addEventListener('pointerleave',()=>{tipA.style.display='none'});
 function paint(G,on,nw,allLabels,out){
  G.C.forEach(c=>{const id=c.dataset.id;c.classList.toggle('on',on.has(id));c.classList.toggle('new',nw.has(id));c.classList.toggle('out',out.has(id))});
  G.L.forEach(t=>{const id=t.dataset.id;t.classList.toggle('on',allLabels||on.has(id));t.classList.toggle('new',nw.has(id));t.classList.toggle('out',out.has(id))});
  G.E.forEach(p=>{const a=p.dataset.a,b=p.dataset.b,o=on.has(a)&&on.has(b);p.classList.toggle('on',o);p.classList.toggle('new',o&&(nw.has(a)||nw.has(b)))})}
 // attribut des nœuds « +5 » propre au palier (un nœud peut changer d'attribut à une refonte)
 const setAttr=i=>{const SA=(TD.attrS||[])[i];if(!SA)return;Object.entries(SA).forEach(([id,a])=>{if(AT[id]===a)return;AT[id]=a;
  svg.querySelectorAll(`[data-id="${id}"]`).forEach(el=>{const L=el.classList;if(!(el.tagName==='circle'||L.contains('atl')||L.contains('atn')))return;
   L.remove('at-int','at-str','at-dex');L.add('at-'+a);if(L.contains('atl'))el.textContent=ATN[a][0];if(L.contains('atn')){el.textContent='+5 '+ATN[a][1];el.style.display=a===DEF?'none':''}})})};
 return i=>{cur=i;setAttr(i);const on=new Set(TD.stages[i].map(String)),prev=new Set(i?TD.stages[i-1].map(String):[]);const nw=new Set([...on].filter(x=>!prev.has(x))),out=new Set([...prev].filter(x=>!on.has(x)));
  paint(M,on,nw,false,out);paint(A,on,nw,true,out);
  const outN=[...out].map(id=>TD.nodes[id]).filter(n=>n&&n.t!=='s'),outBig=outN.filter(isBig);
  const newBig=[...nw].map(id=>TD.nodes[id]||TD.asc[id]).filter(n=>n&&isBig(n));
  const mainCount=[...on].filter(id=>TD.nodes[id]&&TD.nodes[id].t!=='s').length;
  document.getElementById('tTitle').textContent=`Arbre de passifs · palier ${i+1}`;
  const cnt={};[...nw].forEach(id=>{if(AT[id])cnt[AT[id]]=(cnt[AT[id]]||0)+1});
  const atTxt=Object.keys(ATN).filter(k=>cnt[k]).map(k=>`<b>${cnt[k]}</b> en <b class="at-${k}">${ATN[k][1]}</b>`).join(', ');
  document.getElementById('tSum').innerHTML=`${outN.length?`<b class="tOut">Refonte : rends ${outN.length} points</b> (en rouge), puis prends les ${outN.length===[...nw].filter(id=>TD.nodes[id]).length?'':'nouveaux '}nœuds verts. Notables rendus : ${outBig.map(n=>`<b>${esc(lab(n))}</b>`).join(', ')}.<br>`:''}<b>${mainCount}</b> points dans l'arbre, dont <b>${[...nw].filter(id=>TD.nodes[id]&&TD.nodes[id].t!=='s').length}</b> nouveaux à ce palier.${newBig.length?`<br>Nouveaux notables et ascendance : ${newBig.map(n=>`<b>${esc(lab(n))}</b>`).join(', ')}.`:''}${atTxt?`<br>Nouveaux nœuds d'attribut « +5 à n'importe quel Attribut » : ${atTxt}. Le choix se fait quand tu prends le nœud.${DEF?` Sauf étiquette contraire dans l'arbre, ils vont tous en <b class="at-${DEF}">${ATN[DEF][1]}</b>.`:''}`:''}`}
})();
