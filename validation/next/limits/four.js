'use strict';
(()=>{
 const W=WaveCheck,E=EyeCheck;
 const el=id=>document.getElementById(id);
 const put=(id,text)=>el(id).textContent=text;
 const options={
   balanced:'Fictional. In cohort 1 the mean peak falls by 10 µV in A and 30 in B. Cohort 0 shows the same 20 µV background difference.',
   minus:'Fictional. Keep cohort 1 fixed. Neither background changes in cohort 0. The interaction is now negative.',
   plus:'Fictional. Keep cohort 1 fixed. In cohort 0 only B changes, by −40 µV. The interaction is now positive.',
   back:'Fictional. Try one gain per background and one per cohort. They group different measurements together.',
   coh:'Fictional. This switches the intermediate cells in the preceding example. The gain assignments change roles.',
   local:'Local records. Keep the original roster on site. Include every accepted eye from one comparable study.'
 };
 const models={
   common:'All eyes',background:'Each background',cohort:'Each cohort',cell:'Each of four groups',
   animal:'Each animal',eye:'Each eye'
 };
 const states={peak:'No peak fit',over:'Over shift limit',gain:'Gain only',fits:'Fits with shift'};
 function row(id,labels){
   const tr=document.createElement('tr');
   labels.forEach((x,i)=>{
     const td=document.createElement(i?'td':'th');
     if(!i)td.scope='row';
     td.textContent=x;tr.append(td);
   });
   el(id).append(tr);return tr;
 }
 function reset(){
   if(!el('fourPane').hidden)el('print').disabled=true;
   el('fourTable').hidden=el('fourTest').hidden=true;
   for (const id of ['fourStates','contrasts','fourFlag','fourError','rosterCounts'])el(id).replaceChildren();
   for (const id of ['fourRows','fourGain','fourLimit'])el(id).removeAttribute('aria-invalid');
   put('fourTitle','Check the table and limits');
   put('fourExplanation','Select Test the interaction after entering all four groups. Earlier results no longer apply.');
 }
 function run(){
   reset();
   let focus='fourGain';
   try{
     const G=el('fourGain').value,U=el('fourLimit').value;
     if(W.cmp(W.parse(G),W.one)<0)throw Error('G must be at least one.');
     focus='fourLimit';W.parse(U);focus='fourRows';
     const {arms,states:s}=E.evaluate(E.read(el('fourRows').value,true),G,U,true);
     const {A,B,interaction:c}=E.contrast(arms);
     const signed=x=>(x.n>0n?'+':'')+W.show(x);
     const label=(name,d)=>row('contrasts',[name,...d.map(signed)]);
     label('A1 − A0',A);label('B1 − B0',B);label('B − A',c);
     put('rosterCounts','Animals / eyes by group. '+E.cells.map(k=>k+' '+arms[k].n+' / '+arms[k].eyes).join('   ·   '));
     const yes=x=>x==='gain'||x==='fits';
     for(const mode of E.FOUR){
        row('fourStates',[models[mode],states[s[mode]]]).lastElementChild.dataset.fit=yes(s[mode])?'yes':'no';
     }
     put('fourFlag',E.FOUR.filter(k=>yes(s[k])).length+' of 6 fit');
     put('fourTitle',signed(c[2])+' µV on the peak');
     const meaning=!c[0].n&&!c[1].n?'Both recorded interactions are zero. No recording adjustment is required.':
       yes(s.common)?'One shared gain allows both corrected interactions to be zero. Check the shift assumption too.':
       yes(s.background)!==yes(s.cohort)?(yes(s.background)?'A gain per background works. A gain per cohort fails.':'A gain per cohort works. A gain per background fails.'):
       yes(s.eye)?'The conclusion depends on how the recording scales are shared. Check the gain assignments below.':
       'No tested recording model can set both interactions to zero at these limits.';
     put('fourExplanation',meaning+' Peak is the b-wave amplitude minus the a-wave depth.');
     el('fourTable').hidden=el('fourTest').hidden=false;
     if(!el('fourPane').hidden)el('print').disabled=false;
   }catch(e){
     reset();el(focus).setAttribute('aria-invalid','true');
     put('fourError',e.message);put('fourTitle','Check the highlighted input');
     put('fourExplanation','No interaction is available for the current entries.');
   }
 }
 function mark(k){el('fourSample').value=k;put('fourNote',options[k]);}
 function load(k){
   mark(k);
   const mix=k==='back'||k==='coh',own=k==='local';
   const b=[300,290,{balanced:280,minus:300,plus:260}[k],270];
   const x=k==='back'?[100,200,100,245]:[100,100,200,245];
   const lines=E.cells.map((cell,i)=>{
      const y=i===3?200:x[i];
      return [cell,'M'+(i+1),'L',...(mix?[x[i],2*x[i],y,2*y]:[100,300,100,b[i]])].join(',');
   });
   el('fourRows').value=E.header4+'\n'+(own?'':lines.join('\n'));
   el('fourGain').value=own?'':mix?'1.25':'1';
   el('fourLimit').value=own?'':'0';
   if(own)reset();else run();
 }
 el('fourSample').addEventListener('change',e=>load(e.target.value));
 el('runFour').addEventListener('click',run);
 el('clearFour').addEventListener('click',()=>{load('local');el('fourRows').focus();});
 for(const id of ['fourRows','fourGain','fourLimit'])el(id).addEventListener('input',()=>{
    if(id==='fourRows')mark('local');
    reset();
 });
 window.addEventListener('beforeprint',()=>{
   if(el('fourPane').hidden)return;
   document.querySelectorAll('.printedValue').forEach(x=>x.remove());
   for(const id of ['fourGain','fourLimit']){
     const span=document.createElement('span');span.className='printedValue';
     span.textContent=el(id).value;el(id).after(span);
   }
 });
 load('balanced');
})();
