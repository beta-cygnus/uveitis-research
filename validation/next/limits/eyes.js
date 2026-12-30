'use strict';
(()=>{
 const el=id=>document.getElementById(id);
 const set=(id,s)=>el(id).textContent=s;
 const W=WaveCheck,E=EyeCheck;
 const mdx=/* PRESETS */;
 const demo=E.header+'\nR,A1,L,100,300,100,300\nR,A2,L,300,500,300,500\nV,B1,L,100,300,108,324\nV,B2,L,300,500,276,460';
 const data={...mdx,small:demo,together:demo.replace('A2,L','A1,R').replace('B2,L','B1,R'),local:E.header+'\n'};
 const notes={
   small:'Fictional. Four animals contribute one eye each. Two gains differ in group V. No extra trough shift was added.',
   together:'Fictional. Same signals as the four-animal example. Now two eyes belong to each animal. Check which model changes.',
   local:'Local rows. Review the full roster and accepted traces before pasting. Replace all example rows. The table is never sent or saved.',
   mdx8:'Simulated week 8. These invented follow-ups reproduce group means using independent controls as hypothetical starts. These are not the original eyes.',
   mdx12:'Simulated week 12. Same starting groups as week 8. This is a construction from group means, with invented profiles and hypothetical gains.'
 };
 const model={common:'All eyes',group:'Each group',animal:'Each animal',eye:'Each eye'};
 const result={peak:'No peak fit',over:'Over shift limit',fits:'Fits with shift',gain:'Gain only'};
 const ok=x=>x==='fits'||x==='gain';
 const visual=x=>W.show(x);
 function append(id,labels){
   const tr=document.createElement('tr');
   labels.forEach((v,i)=>{
     const c=document.createElement(i?'td':'th');
     if(!i)c.scope='row';
     c.textContent=v;tr.append(c);
   });
   el(id).append(tr);return tr;
 }
 function mark(key){
   el('eyeSample').value=key;set('eyeNote',notes[key]);
 }
 function showTab(eye){
   el('fourPane').hidden=true;el('showFour').setAttribute('aria-pressed','false');
   el('groupPane').hidden=eye;el('eyePane').hidden=!eye;
   el('showEye').setAttribute('aria-pressed',String(eye));
   el('showGroup').setAttribute('aria-pressed',String(!eye));
   el('print').disabled=eye?el('profileTable').hidden:el('detailsPanel').hidden;
 }
 function clearReport(){
   if(!el('eyePane').hidden)el('print').disabled=true;
   el('eyeStates').replaceChildren();el('eyeMeans').replaceChildren();
   el('profileTable').hidden=el('armTable').hidden=true;
   set('eyeFlag','');set('eyeError','');set('distanceInfo','');
   set('eyeTitle','Check the rows and limits');
   set('eyeExplanation','Select Compare gain models to update the result. Earlier results no longer apply.');
   for(const key of ['eyeGain','eyeLimit','eyeRows'])el(key).removeAttribute('aria-invalid');
 }
 function run(){
   clearReport();
   let field='eyeGain';
   try{
     const G=el('eyeGain').value,U=el('eyeLimit').value;
     if(W.cmp(W.parse(G),W.one)<0)throw Error('G must be at least one.');
     field='eyeLimit';W.parse(U);
     field='eyeRows';
     const {arms,states}=E.evaluate(E.read(el('eyeRows').value),G,U);
     el('profileTable').hidden=el('armTable').hidden=false;
     if(!el('eyePane').hidden)el('print').disabled=false;
     const first=E.MODES.find(m=>ok(states[m]));
     const titles={common:'A common gain can fit',group:'Separate group gains allow a fit',
       animal:'One gain per animal can fit',eye:'Only separate eye gains fit'};
     const notesByMode={
       common:'One gain across the entire roster can equalize both changes under these limits. This does not show that the gain changed.',
       group:'Check the allocation of groups across sessions. Sharing a single gain across the roster rules out this explanation.',
       animal:'One gain per group fails here. One per animal can work. Check individual recordings and how the animals were grouped by session.',
       eye:'Sharing a gain between fellow eyes fails. Check whether the same recording scale should apply to both sides.'
     };
     set('eyeFlag',E.MODES.filter(k=>ok(states[k])).length+' of 4 fit');
     set('eyeTitle',first?titles[first]:(states.eye==='peak'?'The peak still differs':'The shift limit is too small'));
     set('eyeExplanation',first?notesByMode[first]:(states.eye==='peak'?
        'Even independent gains for each eye cannot equalize the peak changes. A trough shift shared by the two waves cannot alter this peak.':
        'Even with separate gains per eye, no allowed combination equalizes both changes. This only excludes the tested recording model.'));
     for (const m of E.MODES){
       append('eyeStates',[model[m],result[states[m]]]).lastElementChild.dataset.fit=ok(states[m])?'yes':'no';
     }
     const metric=(label,fn)=>append('eyeMeans',[label,...[arms.R,arms.V].map(fn)]);
     metric('Animals / eyes',a=>a.n+' / '+a.eyes);
     ['First a','First b','Later a','Later b'].forEach((s,i)=>metric(s+' (µV)',a=>visual(a.means[i])));
     metric('Distance D',a=>a.D?W.show(a.D,4):'—');
     set('distanceInfo',arms.R.D&&arms.V.D?
       'D compares each eye’s share of the later a and peak responses. The fit uses the actual rows.':
       'D needs nonnegative later peaks with a positive group mean. The calculation retains all signed peaks.');
   }catch(e){
     clearReport();
     el(field).setAttribute('aria-invalid','true');
     set('eyeError',e.message);
     set('eyeTitle','Check the highlighted input');
     set('eyeExplanation','No model result is available for this table.');
   }
 }
 function load(key){
   mark(key);el('eyeRows').value=data[key];
   const sim=key.startsWith('mdx');
   el('eyeGain').value=sim?'1.15':key==='local'?'':'1.10';
   el('eyeLimit').value=sim?'20':key==='local'?'':'0';
   key==='local'?clearReport():run();
 }
 el('showFour').addEventListener('click',()=>{
   el('fourPane').hidden=false;el('eyePane').hidden=true;el('groupPane').hidden=true;
   for(const id of ['showGroup','showEye','showFour'])
     el(id).setAttribute('aria-pressed',String(id==='showFour'));
   el('print').disabled=el('fourTable').hidden;
 });
 el('showGroup').addEventListener('click',()=>showTab(false));
 el('showEye').addEventListener('click',()=>showTab(true));
 el('eyeSample').addEventListener('change',ev=>load(ev.target.value));
 el('clearEye').addEventListener('click',()=>{load('local');el('eyeRows').focus();});
 el('runEye').addEventListener('click',run);
 for(const id of ['eyeRows','eyeGain','eyeLimit'])el(id).addEventListener('input',()=>{
   if(id==='eyeRows')mark('local');
   clearReport();
 });
 window.addEventListener('beforeprint',()=>{
   if(el('eyePane').hidden)return;
   document.querySelectorAll('.printedValue').forEach(e=>e.remove());
   for(const id of ['eyeGain','eyeLimit']){
     const t=document.createElement('span');t.className='printedValue';t.textContent=el(id).value;el(id).after(t);
   }
 });
 window.addEventListener('afterprint',()=>document.querySelectorAll('.printedValue').forEach(e=>e.remove()));
 load('small');
})();
