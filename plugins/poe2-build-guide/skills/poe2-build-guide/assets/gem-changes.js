window.gemChangesRender=(()=>{
 const D=JSON.parse(document.getElementById('gemData').textContent),N=D.names,MAX=D.maxSockets||5;
 const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const fr=g=>(N[g]&&N[g].fr)||g;
 const gem=g=>{const n=N[g];const img=n&&n.icon?`<img src="icones/${esc(n.icon)}.webp" alt="" loading="lazy">`:'';return `<span class="gcG">${img}<span>${esc(fr(g))} <i>${esc(g)}</i></span></span>`};
 const cat=(cls,title,items)=>items.length?`<div class="gcCat ${cls}"><h4>${title}</h4><ul>${items.map(x=>`<li>${x}</li>`).join('')}</ul></div>`:'';
 return i=>{
  const s=D.stages[i];if(!s)return;
  const C=t=>s.changes.filter(c=>c.t===t);
  const actIn=C('actIn'),actOut=C('actOut'),supIn=C('supIn'),supOut=C('supOut'),mv=C('move'),rk=C('rank'),so=C('socket'),lv=C('level');
  document.getElementById('gcTitle').textContent=s.first?`Gemmes à installer · palier ${i+1}`:`Gemmes : ce qui change · palier ${i+1}`;
  const chips=[];
  if(s.first)chips.push(`<span class="gcChip">Départ : <b>${s.groups.length}</b> groupes à monter</span>`);
  else{
   const nb=actIn.length+actOut.length+supIn.length+supOut.length+mv.length+rk.length;
   chips.push(nb?`<span class="gcChip"><b>${nb}</b> changement${nb>1?'s':''} de gemmes</span>`:`<span class="gcChip">Aucune gemme à changer</span>`);
  }
  s.orbs.forEach(o=>chips.push(`<span class="gcChip" style="border-color:var(--ember)"><b>${o.count} ×</b> ${esc(o.fr)}</span>`));
  if(lv.length)chips.push(`<span class="gcChip">Gemmes d'aptitude au <b>niveau ${lv[0].new}</b></span>`);
  document.getElementById('gcSum').innerHTML=chips.join('');
  let L='';
  if(s.first){
   L='';
  }else{
   L+=cat('gcIn','Gemmes actives à ajouter',actIn.map(c=>gem(c.g)));
   L+=cat('gcIn','Soutiens à ajouter',supIn.map(c=>`${gem(c.g)}<small>sur ${esc(fr(c.to))}</small>`));
   L+=cat('gcMove','Soutiens à déplacer',mv.map(c=>`${gem(c.g)}<small>de ${esc(fr(c.frm))} vers ${esc(fr(c.to))}</small>`));
   L+=cat('gcRank','Rang supérieur à poser',rk.map(c=>`${gem(c.g)}<small>remplace ${esc(fr(c.old))}${c.frm!==c.to?`, passe de ${esc(fr(c.frm))} à ${esc(fr(c.to))}`:`, sur ${esc(fr(c.to))}`}</small>`));
   L+=cat('gcOut','À retirer',[...actOut.map(c=>gem(c.g)),...supOut.map(c=>`${gem(c.g)}<small>de ${esc(fr(c.frm))}</small>`)]);
  }
  const orbOf=n=>s.orbs.find(o=>o.n===n);
  L+=cat('gcSock','Châsses de soutien à débloquer',so.map(c=>{
   const steps=[];for(let n=c.old+1;n<=c.new;n++){const o=orbOf(n);if(o)steps.push(`<img class="gcOrb" src="icones/objets/${esc(o.icon)}.webp" alt="" loading="lazy">${esc(o.fr)} <small>(${n} châsses)</small>`)}
   return `${gem(c.g)}<small>${c.old} → ${c.new} châsses :</small> ${steps.join(' puis ')}`}));
  if(lv.length)L+=cat('gcLvl',"Niveau des gemmes d'aptitude",[`<span>Passe-les du niveau ${lv[0].old} au <b>niveau ${lv[0].new}</b> avec des Gemmes d'aptitude brutes.</span>`]);
  document.getElementById('gcList').innerHTML=L||(s.first?'<p class="gcEmpty">Monte les groupes ci-dessous : gemme active et soutiens, 2 châsses de soutien par gemme au départ.</p>':'<p class="gcEmpty">Rien à changer dans les gemmes à ce palier.</p>');
  const newSock={};so.forEach(c=>newSock[c.g]=c);
  document.getElementById('gcGroups').innerHTML=s.groups.map(g=>{
   const ns=newSock[g.active],dots=[];
   for(let k=1;k<=MAX;k++){const used=k<=g.supports.length,open=k<=g.sockets,nw=ns&&k>ns.old&&k<=ns.new;dots.push(`<i class="gcDot${used?' on':''}${nw?' nw':''}${open?'':' lk'}"></i>`)}
   return `<div class="gcGrp${g.main?' main':''}"><header>${gem(g.active)}<span class="gcDots" aria-label="${g.supports.length} soutiens sur ${g.sockets} châsses">${dots.join('')} ${g.supports.length}/${g.sockets}</span></header><div class="gcSups">${g.supports.map(gem).join('')||'<span class="gcEmpty">aucun soutien</span>'}</div></div>`}).join('');
 };
})();
