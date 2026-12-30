'use strict';
(()=>{
const by=id=>document.getElementById(id);
const W=WaveCheck;
const sources={
 split:{R:['363.172007','700.153735','328.575232','606.053735'],V:['328.494045','630.175171','290.752110','607.875171'],G:'1.15',U:'20',
   note:'Constructed week 12. Shayan chart changes are added to hypothetical starting means from two groups of five control mice in Liber et al. These starting voltages were not measured in Shayan.'},
 split8:{R:['363.172007','700.153735','333.915808','598.853735'],V:['328.494045','630.175171','318.080822','636.875171'],G:'1.15',U:'20',
   note:'Constructed week 8. Same starting groups as the week-12 simulation, with different changes from Shayan. Test this week separately.'},
 ou:{R:['102.032112','285.712156','89.040927','191.587897'],V:['101.698922','270.337478','59.370820','128.648971'],G:'1.20',U:'10',
   note:'Ou et al., Figure 1. Control and diabetic retinal means from day 0 to 180. An adjacent Bristol study. Allowing ±0.50 PDF point per coordinate puts the peak contrast between −36.68 and +0.03 µV. This worksheet uses the central readings.'},
 ou45:{R:['97.687948','269.033897','89.040927','191.587897'],V:['130.182334','349.190774','59.370820','128.648971'],G:'1.20',U:'10',
   note:'Ou et al., Figure 1. Same final visit. Day 45 is an alternative reference selected after inspection. This is a sensitivity check in diabetic retina.'},
 mixed:{R:['200','400','200','400'],V:['200','400','192','392'],G:'1.10',U:'0',
   note:'Synthetic trap. Two eyes start at (100, 300) and (300, 500) in each group. Group 1 stays fixed. Group 2 gains are 1.08 and 0.92. The added marking shifts are zero, despite a positive group minimum.'},
 plain:{R:['100','220','95','215'],V:['110','240','105','235'],G:'1',U:'0',
   note:'Synthetic check. Both groups change by the same amount on both waves.'},
 own:{R:['','','',''],V:['','','',''],G:'',U:'',
   note:'Local values. Keep animal identifiers and original records outside this worksheet. Review the roster and historical calibration before interpreting.'}
};
const ids=[['r0a','r0b','r1a','r1b'],['v0a','v0b','v1a','v1b']];
const names=['Group 1','Group 2'], signs=['a','b','Peak'];
const put=(id,s)=>{by(id).textContent=s;};
function row(dest,cells){
 const tr=document.createElement('tr');
 for(const [i,label] of cells.entries()){
   const td=document.createElement(i?'td':'th');
   if(!i)td.scope='row';
   if(typeof label==='string')td.textContent=label;else td.append(label);
   tr.append(td);
 }
 by(dest).append(tr);return tr;
}
for(let a=0;a<2;a++)for(let d=0;d<2;d++){
  const name=names[a]+' · '+(d?'later':'first');
  const fields=ids[a].slice(2*d,2*d+2).map((id,i)=>{
    const input=document.createElement('input');
    input.type='text';input.id=id;input.autocomplete='off';input.inputMode='decimal';
    input.setAttribute('aria-label',name+' '+signs[i]+' wave in microvolts');
    input.spellcheck=false;
    return input;
  });
  const tr=row('entries',[name,...fields]);
  if(a===1 && d===0)tr.className='start';
}
const all=[...ids.flat(),'gain','budget'];
const setName=key=>{
 by('sample').value=key;
 put('origin',sources[key].note);
 put('reportLabel',by('sample').selectedOptions[0].textContent);
};
const show=(x,n=2)=>W.show(x,n);
const signed=(x,n=2)=>(x.n>0n?'+':'')+show(x,n);
const eq=(a,b)=>W.cmp(a,b)===0;
const tiny=x=>x && x.n && Math.abs(Number(x.n)/Number(x.d))<0.005;
function minimum(x){
 if (!x)return 'No fit';
 return (tiny(x.U)?'<0.01':show(x.U))+' µV';
}
function message(state,badge,title,number,desc,body,other=''){
 by('out').dataset.state=state;
 for(const [id,s] of Object.entries({ribbon:badge,headline:title,amount:number,descriptor:desc,reason:body,other}))put(id,s);
 by('amount').hidden=!number;by('other').hidden=!other;
}
function update(){
 const raw=id=>by(id).value.trim();
 const missing=all.filter(id=>!raw(id)).length;
 let bad=false;
 for(const id of all){
  let ok=true;
  if(raw(id)){
   try{
    const v=W.parse(raw(id));
    if(id==='gain')ok=W.cmp(v,W.parse('1'))>=0;
    else if(id!=='budget')ok=v.n>0n;
   }catch{ok=false;}
  }
  by(id).setAttribute('aria-invalid',String(!ok)); bad ||= !ok;
 }
 for(const id of ['changes','witness','fitnote','equal','negative'])by(id).replaceChildren();
 by('detailsPanel').hidden=true;
 by('print').disabled=true;
 if(bad||missing){
  put('interval','Use a ceiling of at least 1 and a nonnegative net shift limit.');
  message('incomplete','Not calculated',bad?'Check the highlighted values':'Enter both visits','','',
    bad?'Use decimal points and at most 32 characters per entry. Wave magnitudes must be positive. The ceiling must be 1 or greater and the trough limit cannot be negative.':
    'Complete the eight wave magnitudes, gain ceiling and net trough limit. No previous result applies to an incomplete set.');
  return;
 }
 const [R,V]=ids.map(row=>row.map(raw)),G=raw('gain'),limit=W.parse(raw('budget')),same=by('common').checked;
 const inputG=W.parse(G);
 put('interval','Each gain can range from '+show({n:inputG.d,d:inputG.n},4)+' to '+show(inputG,4)+' times the original scale.');
 const base=W.solve(R,V,G,same),alt=W.solve(R,V,G,!same);
 const other=(same?'If gain can differ by group':'With one gain for both groups')+
   (alt?', the minimum net allowance is '+minimum(alt)+'.':', no trough allowance can equalize both waves.');
 const prefix='Minimum net trough allowance per group';
 if(!base){
    message('stop','No gain fit','The peak still differs','','',
      'No permitted gain can erase the difference in peak changes. Increasing the shared trough allowance cannot change that peak.',other);
 }else{
   const fits=W.cmp(base.U,limit)<=0;
   const edge=eq(base.U,limit);
   const tag=edge?'On the boundary':fits?'Compatible':'Over limit';
   message(fits?'fit':'over',tag,fits?'A joint fit exists':'The group model exceeds the limit',minimum(base),prefix,
     (fits?'One set of allowed recording changes can make the two groups agree on both changes. This does not show that the recording changed.':
       'The same gain must work on both waves. Even the smallest net shift exceeds your '+show(limit)+' µV allowance. This does not identify a biological cause.')+
      (edge?' The minimum equals your limit.':'')+(!edge&&show(base.U)===show(limit)?' These values differ before rounding.':''),other);
 }
 by('detailsPanel').hidden=false;
 by('print').disabled=false;
 const changes=W.contrasts(R,V,G),r=W.contrasts(['1','1','1','1'],R,G),v=W.contrasts(['1','1','1','1'],V,G);
 signs.forEach((s,k)=>row('changes',[k===2?'Peak':s+' wave',signed(r[k]),signed(v[k]),signed(changes[k])]));
 const signedP=[R,V].some(a=>[0,2].some(i=>W.cmp(W.parse(a[i+1]),W.parse(a[i]))<=0));
 by('negative').hidden=!signedP;
 put('negative',signedP?'At least one mean peak is zero or negative. The calculation keeps its sign. Confirm polarity. Group means alone cannot test varying gains by mouse or eye.':'');
 by('fitdata').hidden=!base;
 if(base){
   put('fitnote',W.cmp(base.U,limit)>0?'A mathematical example at the minimum required allowance, outside the current limit.':'One mathematical example within the current limit.');
   row('witness',['Gain',show(base.gR,6),show(base.gV,6)]);
   row('witness',['Net shift (µV)',signed(base.uR,5),signed(base.uV,5)]);
   put('equal','In this fit both groups change by '+signed(base.delta[0],4)+' µV on a and '+signed(base.delta[1],4)+' µV on b. The displayed fit is rounded.');
 }
}
function load(key){
 const obj=sources[key];setName(key);
 ids.flat().forEach((id,i)=>by(id).value=[...obj.R,...obj.V][i]);
 by('gain').value=obj.G;by('budget').value=obj.U;
 by('distinct').checked=true;by('fitdata').open=false;update();
}
for(const id of all)by(id).addEventListener('input',()=>{
 if(id!=='gain'&&id!=='budget')setName('own');
 update();
});
by('sample').addEventListener('change',e=>load(e.target.value));
for(const id of ['common','distinct'])by(id).addEventListener('change',update);
by('clear').addEventListener('click',()=>{load('own');by('r0a').focus();});
by('print').addEventListener('click',()=>window.print());
let wasOpen=false;
window.addEventListener('beforeprint',()=>{
 if(by('groupPane').hidden)return;
 update();wasOpen=by('fitdata').open;by('fitdata').open=true;
 document.querySelectorAll('.printedValue').forEach(el=>el.remove());
 for (const id of all){
   const span=document.createElement('span');span.className='printedValue';
   span.textContent=by(id).value.trim();by(id).after(span);
 }
});
window.addEventListener('afterprint',()=>{if(by('groupPane').hidden)return;by('fitdata').open=wasOpen;document.querySelectorAll('.printedValue').forEach(el=>el.remove());});
load('split');
})();
