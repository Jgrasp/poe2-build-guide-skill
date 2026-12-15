window.gearRender=(()=>{
 const GD=JSON.parse(document.getElementById('gearData').textContent);
 const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
 const grid=document.getElementById('gGrid');
 return i=>{const s=GD.stages[i];if(!s)return;
  document.getElementById('gTitle').textContent=`Équipement à porter · palier ${i+1}`;
  document.getElementById('gFocus').innerHTML='<b>À privilégier : </b>'+esc(s.focus);
  grid.innerHTML=s.slots.map(sl=>{const b0=sl.bases[0];
   return `<div class="gSlot">
    <div class="gHead">${b0&&b0.img?`<img src="${b0.img}" alt="" loading="lazy">`:''}<div><b>${esc(sl.label)}</b><span>${sl.bases.length>1?sl.bases.length+' bases possibles':'base conseillée'}</span></div></div>
    <ul class="gBases">${sl.bases.map(b=>`<li>${b.img?`<img src="${b.img}" alt="" loading="lazy">`:''}<span>${esc(b.fr)}<i>${esc(b.en)} · niv. ${b.lvl}${b.es?` · ${b.es} BE de base`:''}${b.implicit?' · '+esc(b.implicit):''}</i></span></li>`).join('')}</ul>
    <ol class="gLines">${sl.lines.map(l=>`<li class="${l.key?'key':''}"><span class="gPS ${l.ps==='Suffixe'?'S':''}">${l.ps==='Suffixe'?'S':'P'}</span>${esc(l.txt)}<small>« ${esc(l.affix)} » · ${esc(l.why)}</small></li>`).join('')}</ol>
    ${sl.note?`<div class="gNote">${esc(sl.note)}</div>`:''}
   </div>`}).join('')}
})();
