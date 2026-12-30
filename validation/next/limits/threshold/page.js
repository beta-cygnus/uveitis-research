'use strict';
(()=>{
  const W=WaveCheck, T=PeakThreshold, X=EyeCheck;
  const by=id=>document.getElementById(id);
  const set=(id,value)=>by(id).textContent=value;
  const labels={common:'All eyes',group:'Each group',animal:'Each animal',eye:'Each eye'};
  const pair=/* PAIRS */;
  const examples={
    week8:[/* EXAMPLE */,'1.10','3','20','Synthetic week 8. Paired control recordings supply the starts. The follow-ups use anonymous chart points. These are invented eye links.'],
    grouped:[pair[0],'1.10','2','10','Fictional bilateral pairs. Compare each animal with the reassigned illustration. One peak is below the reference.'],
    swapped:[pair[1],'1.10','2','10','Fictional. Two right eyes exchange animal codes. All group means stay the same. Never change a real roster to seek agreement.'],
    exact:[X.header+'\nR,A,L,80,250,80,250\nV,B,L,80,250,80,262','1','3','0','Fictional. A 12 µV difference remains without corrections. Opposite 3 µV errors in each group and date can remove it.'],
    caution:[X.header+'\nR,A,L,1,10,1,10\nV,B,L,1,10,101,110','1','0','25','Fictional. The peaks agree without a change. Correcting a and b in this example produces a nonpositive amplitude.'],
    local:[X.header+'\n','','','','Use anonymous animal codes only. Replace all examples with accepted amplitudes and set your limits.']
  };
  const ids=['rows','gain','peak','shift'];
  const modes=X.MODES;
  const fmt=(v,d=3)=>W.show(v,d);
  function reset(){
    by('report').hidden=true;
    by('print').disabled=true;
    by('precise').open=false;
    for(const id of ['answers','reading','note','basis','raw','err'])set(id,'');
    for(const id of ids)by(id).removeAttribute('aria-invalid');
    set('tag','Peak sensitivity');
    set('headline','Check the inputs');
    set('summary','Use Compare gain assumptions after entering or changing values.');
  }
  function compare(){
    reset();
    let active='rows';
    try{
      const rows=X.read(by('rows').value), prepared=X.prepare(rows);
      const numbers=ids.slice(1).map(id=>{
        active=id;
        let z;
        try{z=W.parse(by(id).value);}
        catch{throw Error('Enter a nonnegative decimal in every limit field.');}
        if(id==='gain'&&W.cmp(z,W.one)<0)throw Error('Set the gain ceiling to at least 1.');
        return z;
      });
      active=null;
      const [g,peak,trough]=numbers, raw=[];
      let gaps=0,valid=0,negative=[],invalid=[],high=[];
      const result=T.evaluate(rows,by('gain').value);
      for(const mode of modes){
        const r=result[mode];
        if(!r.verified)throw Error('An exact arithmetic check failed.');
        const peakOK=W.cmp(peak,r.E)>=0;
        const both=peakOK && r.positive && W.cmp(trough,r.D)>=0;
        const state=both?'joint':peakOK?'peak':'gap';
        const name=labels[mode];
        const msg=both?'Both waves fit':peakOK?'Peak possible':'Peak gap remains';
        if(state==='gap')gaps++;
        if(both)valid++;
        if(!r.positive)invalid.push(name);
        else if(peakOK && !both)high.push(name);
        if(r.negativeP)negative.push(name);
        const tr=document.createElement('tr');
        tr.dataset.outcome=state;tr.dataset.mode=mode;
        const th=document.createElement('th');th.scope='row';th.textContent=name;tr.append(th);
        const cell=(value,title)=>{
          const td=document.createElement('td');td.textContent=value;td.dataset.title=title;tr.append(td);
        };
        cell(fmt(r.E),'Peak minimum · µV');
        cell(r.positive?fmt(r.D):'Invalid','Example shift · µV');
        const td=document.createElement('td'),tag=document.createElement('span');
        tag.textContent=msg;td.append(tag);tr.append(td);
        by('answers').append(tr);
        raw.push(name+' — minimum '+W.fraction(r.E)+' µV, shift '+W.fraction(r.D)+' µV'+
          (r.positive?'':', nonpositive amplitude')+(r.negativeP?', signed peak below zero':'')+'.');
      }
      const local=by('preset').value==='local';
      set('tag',local?'Local comparison':by('preset').selectedOptions[0].textContent);
      const arm=prepared.arms;
      const delta=k=>W.minus(W.minus(arm[k].means[3],arm[k].means[2]),
                             W.minus(arm[k].means[1],arm[k].means[0]));
      const obs=W.minus(delta('V'),delta('R'));
      set('headline',gaps===4?'The peak gap survives all four models':
         valid===4?'All four models allow equal changes':
         gaps===0 && !valid?'Peak agreement alone is inconclusive':
         gaps===0?'The peak can match in all four models':
         'Gain sharing changes the answer');
      const conclusion=valid===0?'No valid two-wave example was found within these limits.':
        valid===1?'One gain model has a valid two-wave example.':
        valid+' gain models have a valid two-wave example.';
      set('summary','Measured V minus R difference in peak change is '+fmt(obs,2)+' µV. '+conclusion);
      set('note',['R','V'].map(k=>k+' · '+arm[k].n+' animal'+(arm[k].n===1?'':'s')+' / '+
        arm[k].eyes+' eye'+(arm[k].eyes===1?'':'s')).join('     |     '));
      let notes=[];
      if(gaps)notes.push('A remaining peak gap rules out agreement at your peak limit, regardless of trough shift.');
      if(invalid.length)notes.push('A nonpositive adjusted amplitude invalidates the displayed construction for '+invalid.join(', ')+'. Another construction may work.');
      if(high.length)notes.push('The example exceeds the trough limit for '+high.join(', ')+'. Other choices may work.');
      if(negative.length)notes.push('Below-reference adjusted peaks occur in '+(negative.length===4?'every example':negative.join(', '))+'. Check the sign convention.');
      if(!notes.length)notes.push('A two-wave fit preserves positive a and b magnitudes in one example. It does not identify the actual recording error.');
      set('reading',notes.join(' '));
      set('basis','Gain ceiling '+by('gain').value.trim()+'. Peak limit '+by('peak').value.trim()+
        ' µV and trough limit '+by('shift').value.trim()+' µV per date. Comparisons use exact values before rounding.');
      set('raw',raw.join(' '));
      by('report').hidden=false;
      by('print').disabled=false;
    }catch(e){
      reset();
      set('err',e.message);
      if(active){by(active).setAttribute('aria-invalid','true');by(active).focus();}
    }
  }
  function choice(id){
    by('preset').value=id;
    const data=examples[id];
    ids.forEach((k,i)=>by(k).value=data[i]);
    set('context',data[4]);
    if(id!=='local')compare();else reset();
  }
  for(const id of ids)by(id).addEventListener('input',()=>{
    if(id==='rows'){
      by('preset').value='local';
      set('context',examples.local[4]);
    }
    reset();
  });
  by('clear').addEventListener('click',()=>{choice('local');by('rows').focus();});
  by('preset').addEventListener('change',()=>choice(by('preset').value));
  by('run').addEventListener('click',compare);
  by('print').addEventListener('click',()=>{if(!by('report').hidden)window.print();});
  choice('week8');
})();
