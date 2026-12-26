window.gearRender=(()=>{
 const GD=JSON.parse(document.getElementById('gearData').textContent);
 const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
 const grid=document.getElementById('gGrid');
 // même Bouclier d'énergie de base que la 1re (bases d'armure) : aussi bonne
 const eq=(sl,b)=>b.es>0&&b.es===sl.bases[0].es;
 const line=l=>`<li><span class="gPS ${l.ps==='Suffixe'?'S':''}">${l.ps==='Suffixe'?'S':'P'}</span>${esc(l.txt)}${l.why?`<small>${esc(l.why)}</small>`:''}</li>`;
 // objet unique conseillé : il remplace bases et affixes de l'emplacement
 const uniq=sl=>{const u=sl.unique,so=u.socket;return `<div class="gSlot gUniq">
    <div class="gHead">${u.img?`<img src="${u.img}" alt="" loading="lazy">`:''}<div><b>${esc(sl.label)}</b><span>unique conseillé${u.price?' · '+esc(u.price):''}</span></div></div>
    <div class="gUName"><b>${esc(u.fr)}</b><i>${esc(u.en)} · ${esc(u.base_fr)} (${esc(u.base_en)})${u.lvl?` · niv. ${u.lvl}`:''}</i></div>
    <ul class="gLines gULines">${u.lines.map(l=>`<li>${esc(l.txt)}${l.why?`<small>${esc(l.why)}</small>`:''}</li>`).join('')}</ul>
    ${so?`<div class="gSock">${so.img?`<img src="${so.img}" alt="" loading="lazy">`:''}<span><b>${esc(so.fr)}</b> dans la châsse${so.txt?' : '+esc(so.txt):''}${so.why?`<small>${esc(so.why)}</small>`:''}</span></div>`:''}
    ${sl.note?`<div class="gNote">${esc(sl.note)}</div>`:''}
   </div>`};
 return i=>{const s=GD.stages[i];if(!s)return;
  document.getElementById('gTitle').textContent=`Équipement à porter · palier ${i+1}`;
  document.getElementById('gFocus').innerHTML=esc(s.focus);
  grid.innerHTML=s.slots.map(sl=>{if(sl.unique)return uniq(sl);const b0=sl.bases[0],mn=sl.lines.filter(l=>l.min),mx=sl.lines.filter(l=>!l.min);
   return `<div class="gSlot">
    <div class="gHead">${b0&&b0.img?`<img src="${b0.img}" alt="" loading="lazy">`:''}<div><b>${esc(sl.label)}</b><span>${sl.bases.length<2?'base conseillée':esc(sl.pickText||(sl.pick==='all'?'à porter ensemble':sl.pick==='any'?'au choix':'la 1re est prioritaire'))}</span></div></div>
    <ul class="gBases">${sl.bases.map((b,k)=>`<li class="${sl.pick==='first'&&sl.bases.length>1?(k&&!eq(sl,b)?'alt':'top'):''}">${sl.pick==='first'&&sl.bases.length>1?`<em class="gPick">${!k?'prioritaire':eq(sl,b)?'équivalente':'sinon'}</em>`:sl.pick==='all'&&sl.bases.length>1?`<em class="gPick n">${k+1}</em>`:''}${b.img?`<img src="${b.img}" alt="" loading="lazy">`:''}<span>${esc(b.fr)}<i>${esc(b.en)} · niv. ${b.lvl}${b.es?` · ${b.es} BE de base`:''}${b.implicit?' · '+esc(b.implicit):''}</i></span></li>`).join('')}</ul>
    <div class="gMin"><h5>Minimum</h5>${mn.length?`<ul class="gLines">${mn.map(line).join('')}</ul>`:`<p class="gNone">${esc(sl.minNote||'Rien d\'obligatoire : prends la pièce qui a le plus de lignes utiles ci-dessous.')}</p>`}</div>
    ${mx.length?`<details class="gMax"><summary>Si tu as les moyens <i>(${mx.length} ligne${mx.length>1?'s':''})</i></summary><ul class="gLines">${mx.map(line).join('')}</ul></details>`:''}
    ${sl.note?`<div class="gNote">${esc(sl.note)}</div>`:''}
   </div>`}).join('')}
})();
