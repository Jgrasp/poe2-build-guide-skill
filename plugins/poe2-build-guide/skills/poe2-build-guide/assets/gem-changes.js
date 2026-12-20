window.gemChangesRender=(()=>{
 const D=JSON.parse(document.getElementById('gemData').textContent),N=D.names,MAX=D.maxSockets||5;
 const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const fr=g=>(N[g]&&N[g].fr)||g;
 const gem=g=>{const n=N[g];const img=n&&n.icon?`<img src="icones/${esc(n.icon)}.webp" alt="" loading="lazy">`:'';return `<span class="gcG">${img}<span>${esc(fr(g))} <i>${esc(g)}</i></span></span>`};
 const T=(cls,txt)=>`<em class="gcT ${cls}">${esc(txt)}</em>`;
 return i=>{
  const s=D.stages[i];if(!s)return;
  const C=t=>s.changes.filter(c=>c.t===t);
  const actIn=C('actIn'),actOut=C('actOut'),supIn=C('supIn'),supOut=C('supOut'),mv=C('move'),rk=C('rank'),so=C('socket'),lv=C('level');
  document.getElementById('gcTitle').textContent=s.first?`Gemmes à installer · palier ${i+1}`:`Gemmes : ce qui change · palier ${i+1}`;
  // Résumé
  const chips=[];
  if(s.first)chips.push(`<span class="gcChip">Départ : <b>${s.groups.length}</b> groupes à monter</span>`);
  else{
   const nb=actIn.length+actOut.length+supIn.length+supOut.length+mv.length+rk.length;
   chips.push(nb?`<span class="gcChip"><b>${nb}</b> changement${nb>1?'s':''} de gemmes</span>`:`<span class="gcChip">Aucune gemme à changer</span>`);
  }
  s.orbs.forEach(o=>chips.push(`<span class="gcChip" style="border-color:var(--ember)"><b>${o.count} ×</b> ${esc(o.fr)}</span>`));
  document.getElementById('gcSum').innerHTML=chips.join('');
  // Étiquettes posées sur les gemmes des groupes
  const tag={};
  if(!s.first){
   actIn.forEach(c=>tag[c.g]=T('new','nouvelle'));
   supIn.forEach(c=>tag[c.g]=T('new','nouveau'));
   mv.forEach(c=>tag[c.g]=T('mv',`vient de ${fr(c.frm)}`));
   rk.forEach(c=>tag[c.g]=T('rk',`remplace ${fr(c.old)}`)+(c.frm!==c.to?' '+T('mv',`vient de ${fr(c.frm)}`):''));
  }
  // Ce qui ne se voit pas dans les groupes : retraits, orbes, niveau
  const steps=[];
  if(s.first)steps.push(`<li>Monte les groupes ci-dessous. Chaque gemme a 2 Châsses de Gemme de soutien au départ.</li>`);
  actOut.forEach(c=>steps.push(`<li class="out">Retire ${gem(c.g)}</li>`));
  supOut.forEach(c=>steps.push(`<li class="out">Retire ${gem(c.g)} de ${esc(fr(c.frm))}</li>`));
  const orbOf=n=>s.orbs.find(o=>o.n===n);
  so.forEach(c=>{for(let n=c.old+1;n<=c.new;n++){const o=orbOf(n);if(o)steps.push(`<li><img class="gcOrb" src="icones/objets/${esc(o.icon)}.webp" alt="" loading="lazy">${esc(o.fr)} sur ${gem(c.g)} → ${n} châsses</li>`)}});
  if(lv.length)steps.push(`<li>Monte tes Gemmes d'aptitude au <b>niveau ${lv[0].new}</b> (Gemmes d'aptitude brutes)</li>`);
  document.getElementById('gcSteps').innerHTML=steps.join('');
  // Groupes : ceux qui changent en cartes, les autres sur une ligne
  const newSock={};so.forEach(c=>newSock[c.g]=c);
  const changed=g=>s.first||tag[g.active]||newSock[g.active]||g.supports.some(x=>tag[x]);
  const card=g=>{
   const ns=newSock[g.active],dots=[];
   for(let k=1;k<=MAX;k++){const used=k<=g.supports.length,open=k<=g.sockets,nw=ns&&k>ns.old&&k<=ns.new;dots.push(`<i class="gcDot${used?' on':''}${nw?' nw':''}${open?'':' lk'}"></i>`)}
   const sups=g.supports.map(x=>`<li>${gem(x)}${tag[x]||''}</li>`).join('')||'<li class="gcEmpty">aucun soutien</li>';
   return `<div class="gcGrp${g.main?' main':''}"><div class="gcHead">${gem(g.active)}${tag[g.active]||''}</div><div class="gcDots" aria-label="${g.supports.length} soutiens sur ${g.sockets} châsses">${dots.join('')} ${g.supports.length}/${g.sockets} châsses${ns?' '+T('sock',`+${ns.new-ns.old} châsse`):''}</div><ul class="gcSups">${sups}</ul></div>`};
  const ch=s.groups.filter(changed),same=s.groups.filter(g=>!changed(g));
  document.getElementById('gcGroups').innerHTML=ch.map(card).join('')||'<p class="gcEmpty">Aucun groupe ne change.</p>';
  document.getElementById('gcSame').innerHTML=same.length?`Sans changement : ${same.map(g=>esc([g.active,...g.supports].map(fr).join(' + '))).join(' · ')}`:'';
 };
})();
