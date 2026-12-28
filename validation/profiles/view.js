// Local visual report. Decisions come from the exact engine, never rounded labels.
(() => {
'use strict';
const el = id => document.getElementById(id);
const set = (id,value) => { el(id).textContent = value; };
const examples = {
  cross: {
    rows:[['0.1','42','57.75'],['1','231','231'],['10','420','330']],
    text:'Fictional. The middle peak stays at 231 µV. The other peaks move in opposite directions.', range:'both', e:'5'
  },
  only: {
    rows:[['0.1','42','77'],['1','231','308'],['10','420','440']],
    text:'Fictional. Later input doubles while the response curve stays fixed.', range:'up', e:'0'
  },
  rabbit: {
    rows:[['0.1','89.54','38.55'],['0.3','69.44','48.18'],['1','131.21','91.05'],
          ['3','130.98','181.81'],['10','145.59','182.44']],
    text:'Public control from Bach. One rabbit eye, two recording blocks. Quality unknown.', range:'both', e:'10'
  },
  empty: {
    rows:[['1','1','2'],['3','4','6']],
    text:'Fictional. Gains of 2× and 1.5× conflict when the input is fixed. Try either direction.',range:'same',e:'0'
  },
  local: {
    rows:[['','',''],['','','']],
    text:'Use authorised positive peaks only. Verify eye, visits, wave, quality and units first. No identifiers.',range:'both',e:'5'
  }
};
const ranges = {both:['0.5','2'], up:['1','2'], down:['0.5','1'], same:['1','1']};
const labels = ['Strength','Earlier peak','Later peak'];
const dec = /^(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,6})?$/;
const err = /^(?:0|[1-9][0-9]?)(?:\.[0-9]{1,4})?$/;
const pct = f => {
  const value = 100*f;
  if (value > 0 && value < 0.005) return '<0.01%';
  if (value > 99.995 && value < 100) return '>99.99%';
  return String(Number(value.toFixed(2)))+'%';
};
const num = (v,sig=5) => v===0 ? '0' : v>=1e5 || v<1e-3 ?
  v.toExponential(2).replace(/\.?0+e/,'e') : String(Number(v.toPrecision(sig)));
function scaleLabel(v,allowsOne){
  const rounded = num(v);
  if(rounded === '1' && v!==1) return String(v);
  if(rounded === '1' && !allowsOne) return '≈1';
  return rounded;
}
const rows = () => Array.from(el('dataRows').rows);
const extract = () => rows().map(row => Array.from(row.querySelectorAll('input'),i=>i.value.trim()));
function markLocal(){
  el('example').value='local';
  set('exampleNote',examples.local.text);
}
function cleanPaste(){
  el('paste').value=''; el('pastePanel').open=false; set('pasteissue','');
}
function loadExample(key){
  const ex=examples[key];
  el('example').value=key;
  set('exampleNote',ex.text);
  el('direction').value=ex.range; el('error').value=ex.e;
  el('lower').value='0.5'; el('upper').value='2';
  el('dataRows').replaceChildren();
  for(const row of ex.rows) addRow(row);
  cleanPaste();
  updateRows();
}
function addRow(values){
  const row=el('dataRows').insertRow();
  for (const value of values){
    const input=document.createElement('input');
    input.value=value; input.inputMode='decimal'; input.autocomplete='off';
    input.spellcheck=false; input.placeholder='–';
    input.addEventListener('input',()=>{markLocal();solve();});
    row.insertCell().append(input);
  }
  const button=document.createElement('button');
  button.type='button';button.className='kill';button.textContent='×';
  button.addEventListener('click',()=>{
    const index=row.sectionRowIndex;
    if (rows().length<=2) return;
    row.remove();markLocal();updateRows();
    const next=rows()[Math.min(index,rows().length-1)];
    next.querySelector('input').focus();
  });
  row.insertCell().append(button);
}
function updateRows(){
  const all=rows();
  all.forEach((row,i)=>{
    row.querySelectorAll('input').forEach((v,j)=>v.setAttribute('aria-label',labels[j]+' row '+(i+1)));
    const button=row.querySelector('button');
    button.disabled=all.length<=2;
    button.setAttribute('aria-label','Remove row '+(i+1));
  });
  el('add').disabled=all.length>=16;
  set('rowTotal',all.length+' of 16 rows');
  solve();
}
function validate(data){
  if(data.length<2||data.length>16) throw Error('Use 2 to 16 matched rows.');
  data.forEach((r,i)=>{
    if(r.length!==3) throw Error('Row '+(i+1)+' needs exactly three numbers.');
    for (const [j,v] of r.entries()){
      if(!dec.test(v)||Number(v)<=0) throw Error(labels[j]+' in row '+(i+1)+' must be a positive plain decimal. Enter up to 8 whole and 6 fractional digits.');
    }
    if(i&&Number(r[0])<=Number(data[i-1][0])) throw Error('Strengths must be in strictly increasing order. Check row '+(i+1)+'.');
  });
}
function pasteRows(){
  try {
    let src=el('paste').value;
    if(src.length>2048 || /[^\x09\x0a\x0d\x20-\x7e]/.test(src)) throw Error('Paste a small table of plain numbers only.');
    src=src.replace(/\r\n?/g,'\n').replace(/\n+$/,'');
    const vals=src.split('\n').map(line=>{
      if(line.includes(',') && line.includes('\t')) throw Error('Use just one delimiter per row.');
      if(line.includes(',') || line.includes('\t')) return line.split(line.includes(',')?',':'\t').map(v=>v.trim());
      return line.trim().split(/ +/);
    });
    validate(vals); el('dataRows').replaceChildren();
    vals.forEach(addRow);markLocal();cleanPaste();updateRows();
  } catch(ex){set('pasteissue',ex.message+' Original rows are unchanged.');}
}
function assumptions(){
  const option=el('direction').value;
  el('custom').hidden=option!=='custom';
  const [qmin,qmax]=ranges[option] || [el('lower').value.trim(),el('upper').value.trim()];
  if(![qmin,qmax].every(s=>dec.test(s)&&Number(s)>0)||Number(qmin)>Number(qmax))
    throw Error('Use two positive input factors, lower first. Up to 8 whole and 6 fractional digits.');
  const e=el('error').value.trim();
  if(!err.test(e)) throw Error('Use an error from 0 to below 100%, up to four decimal places.');
  const [w,f='']=e.split('.');
  return {qmin,qmax,e:'0.'+w.padStart(2,'0')+f};
}
function verdict(m){
  if(!m.ordered) return ['Stop · Ordering','A visit fails the rising-curve check',
    'At least one peak falls too far as the stimulus increases. Check the response branch, waveform and recording quality before comparing visits.','stop'];
  if(m.intervals.length===0) return ['Stop · Incompatible profiles','No common scale fits',
    'The visits each pass on their own. Together they require a different input range, tolerance or response model. No direction follows.','stop'];
  if(m.fixed) return ['Fixed scale possible','An unchanged scale fits',
    'A horizontal input change within the selected range can explain the peaks at this tolerance. The data do not establish a light change or preserved retinal function.','fit'];
  if(m.below&&m.above) return ['Fixed scale excluded','Either direction still fits',
    'An unchanged response scale cannot explain these peaks. Both smaller and larger response scales are compatible. These peaks alone cannot identify the direction.','split'];
  if(m.below) return ['Fixed scale excluded','Only lower scales fit',
    'Every allowed response scale is below one under these assumptions. A technical gain change or reversible response could also contribute.','below'];
  return ['Fixed scale excluded','Only higher scales fit',
    'Every allowed response scale is above one under these assumptions. A change of recording gain can produce this pattern.','above'];
}
function knotGuide(mode){
  const example=el('example').value;
  if(example==='cross'){
    if(mode==='split') return 'Try “Same or higher” under input. The upper range disappears. A grade alone cannot justify that choice.';
    if(mode==='below'||mode==='above') return 'Try “Either direction” at 5% error. Opposite response changes then fit exactly the same three pairs.';
    if(mode==='fit') return 'At the default input range, 12% error is enough to admit scale 1. This boundary describes these readings only.';
  }
  if(example==='rabbit') return 'These five values per visit are a control. A nonmonotone b-wave or peak selection can defeat this model even in a rabbit recording control.';
  return 'Screen the quality and ordering first. Independent evidence is needed to constrain effective input. The scale includes instrument gain and cannot identify injury.';
}
function describe(m){
  const [tag,title,body,mode]=verdict(m);
  el('assessment').classList.toggle('caution',mode==='stop');
  el('assessment').dataset.state=mode;
  set('status',tag);set('verdict',title);set('meaning',body);
  set('inOrder',pct(m.within));set('fixedError',pct(m.minimum));
  el('ranges').replaceChildren();
  if(!m.intervals.length) set('ranges','No feasible scale for these settings.');
  for(const [a,b] of m.intervals){
    if(el('ranges').childNodes.length){
      const separator=document.createElement('em');separator.textContent='or';el('ranges').append(separator);
    }
    const item=document.createElement('span');
    item.textContent=(a===0?'(0':'['+scaleLabel(a,m.fixed))+' – '+(b===null?'∞)':scaleLabel(b,m.fixed)+']');
    el('ranges').append(item);
  }
  set('rounding',m.intervals.length ? 'Log scale. Rounded bounds can look identical near a threshold. The verdict uses unrounded values.' : 'Stop before interpreting the direction of change.');
  set('guide',knotGuide(mode));
}
let current=null;
function solve(){
  try {
    const inputs=assumptions(), data=extract();
    validate(data);
    const [s,x,y]=[0,1,2].map(i=>data.map(row=>row[i]));
    const m=window.ProfileEngine.analyze({s,x,y,...inputs});
    current={s:s.map(Number),x:x.map(Number),y:y.map(Number),m};
    set('issue','');el('prompt').hidden=true;el('result').hidden=false;
    describe(m);draw();
  }catch(ex){
    current=null;el('result').hidden=true;el('prompt').hidden=false;
    set('issue',ex.message);set('how',ex.message);
    el('peaks').replaceChildren();el('bands').replaceChildren();
    ['verdict','meaning','ranges','fixedError','inOrder','guide','status','rounding'].forEach(id=>set(id,''));
    el('assessment').removeAttribute('data-state');
  }
}
function svg(elm,kind,attrs,caption) {
  const node=document.createElementNS('http://www.w3.org/2000/svg',kind);
  for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
  if(caption!==undefined) node.textContent=caption;
  elm.append(node); return node;
}
function canvas(id,height){
  const c=el(id),width=Math.max(160,Math.round(c.getBoundingClientRect().width));
  c.replaceChildren();c.setAttribute('viewBox','0 0 '+width+' '+height);
  c.setAttribute('width',width);c.setAttribute('height',height);
  return {c,width};
}
function label(c,x,y,v,anchor='middle'){
  return svg(c,'text',{x,y,fill:'currentColor','text-anchor':anchor,'font-size':12},v);
}
function line(c,x1,y1,x2,y2,color='var(--line)',style={}){
  svg(c,'line',{x1,y1,x2,y2,stroke:color,...style});
}
function drawPeaks({s,x,y},id='peaks'){
  const {c,width:w}=canvas(id,210);
  const top=Math.max(...x,...y)*1.08, ticks=[0,1,2,3,4].map(i=>top*i/4);
  const left=Math.max(30,Math.max(...ticks.map(t=>num(t,3).length))*7.2+12);
  const right=w-(num(s.at(-1),4).length*3.8+6);
  const position=z=> left+(right-left)*Math.log(z/s[0])/Math.log(s.at(-1)/s[0]);
  const py=v=>175-156*v/top;
  for(const t of ticks){
    line(c,left,py(t),right,py(t));
    label(c,left-9,py(t)+4,num(t,3),'end');
  }
  let end=-1;
  s.forEach((z,i)=>{
    const x=position(z),v=num(z,4),half=3.8*v.length;
    line(c,x,175,x,180,'var(--muted)');
    if(i===0||i===s.length-1||(x-half>end+6&&x+half<right-num(s.at(-1),4).length*3.8-8)){
      label(c,x,198,v);end=x+half;
    }
  });
  for(const [j,v] of [x,y].entries()){
    const color=j?'var(--later)':'var(--accent)';
    const path=s.map((z,i)=>position(z)+','+py(v[i])).join(' ');
    svg(c,'polyline',{points:path,stroke:color,fill:'none','stroke-linejoin':'round','stroke-width':2.5,
                      'stroke-dasharray':j?'7 4':'none'});
  }
  for(const [j,v] of [x,y].entries()){
    const color=j?'var(--later)':'var(--accent)';
    s.forEach((z,i)=>{
      const xx=position(z),yy=py(v[i]);
      if(j) svg(c,'rect',{x:xx-3.7,y:yy-3.7,width:7.4,height:7.4,fill:color});
      else svg(c,'circle',{cx:xx,cy:yy,r:5.2,fill:color});
    });
  }
  c.setAttribute('aria-label',s.map((z,i)=>'Strength '+z+', earlier '+x[i]+', later '+y[i]+' microvolts').join('. '));
}
function drawBands(parts,id='bands'){
  el(id).toggleAttribute('hidden',!parts.length);
  if(!parts.length){el(id).replaceChildren();return;}
  const {c,width:w}=canvas(id,64);
  const vals=parts.flat().filter(v=>v!==null&&v>0).concat([0.9,1.1]);
  let lo=Math.log(Math.min(...vals)), hi=Math.log(Math.max(...vals));
  const margin=(hi-lo)*0.11;
  lo-=margin;hi+=margin;
  const x=z=>22+(w-44)*(Math.log(z)-lo)/(hi-lo);
  line(c,14,26,w-14,26,'var(--soft)',{'stroke-width':8,'stroke-linecap':'round'});
  for(const [a,b] of parts){
    const start=a===0?15:x(a), stop=b===null?w-15:x(b);
    svg(c,'rect',{x:start-0.5,y:20,width:Math.max(2,stop-start+1),height:12,rx:3,fill:'var(--accent)'});
    if(a===0) svg(c,'polygon',{points:'7,26 17,17 17,35',fill:'var(--accent)'});
    if(b===null) svg(c,'polygon',{points:(w-7)+',26 '+(w-17)+',17 '+(w-17)+',35',fill:'var(--accent)'});
  }
  line(c,x(1),9,x(1),41,'var(--ink)',{'stroke-width':1.8});
  label(c,x(1),55,'1×');
  if(x(1)>90) label(c,12,55,'Lower','start');
  if(w-x(1)>90) label(c,w-12,55,'Higher','end');
}
function draw(){
  if(!current||el('profile').hidden) return;
  drawPeaks(current);drawBands(current.m.intervals);
}
function reflect(){
  const val=id=>parseFloat(el(id).value)/100;
  const pair=id=>el(id).value.split(',').map(v=>Number(v)/100);
  const hidden=val('prior'), share=val('shared');
  const field=[val('realPass'),val('hiddenPass')];
  const loss=pair('lossRates'), accepted=pair('accepted');
  const base=[4096*(1-hidden),4096*hidden];
  const both=[0.75,0.5].map(p=>(1-share)*p*p+share*p);
  const times=(a,b)=>a.map((v,i)=>v*b[i]);
  const total=arr=>arr[0]+arr[1];
  const reader=times(base,both), selected=times(reader,field);
  const high=base.map((n,i)=>n*Math.min(both[i],field[i]));
  const low=base.map((n,i)=>n*Math.max(0,both[i]+field[i]-1));
  const passed=total(selected);
  const range=[Math.max(low[1],passed-high[0]),Math.min(high[1],passed-low[0])];
  const before=times(selected,loss), after=before.map(v=>v*accepted[0]);
  const tested=after.map((v,i)=>v+(selected[i]-before[i])*accepted[1]);
  const n=v=>v.toLocaleString('en-US',{maximumFractionDigits:4});
  set('selectionShare',pct(selected[1]/passed)+' could be earlier hidden findings');
  set('rangeMsg','The example has '+n(selected[1])+' hidden out of '+n(passed)+'. Allowing dependence between reader and field decisions gives '+n(range[0])+'–'+n(range[1])+' hidden at this total, with the same class margins.');
  const steps=el('steps');steps.replaceChildren();
  function step(name,values){
    const box=document.createElement('div');box.className='step';
    const row=document.createElement('div');row.className='stage';row.textContent=name;
    const num=document.createElement('strong');num.textContent=n(total(values));row.append(num);
    const track=document.createElement('div');track.className='track';track.setAttribute('aria-hidden','true');
    values.forEach((v,i)=>{
      const bar=document.createElement('div');bar.className=i?'hiddenpart':'real';
      bar.style.width=(100*v/4096)+'%';track.append(bar);
    });
    const info=document.createElement('div');info.className='sub';
    info.textContent=n(values[0])+' real grade rises · '+n(values[1])+' hidden';
    box.append(row,track,info);steps.append(box);
  }
  step('Apparent rises',base);step('Both readers see a rise',reader);step('Field also passes',selected);
  step('Accepted ERG pair',tested);step('Simulated 25% scale loss',after);
  set('qualityMsg','Among selected records, the share with a scale loss goes from '+pct(total(before)/passed)+' to '+pct(total(after)/total(tested))+' after technical exclusions. With twice the input, all '+n(total(after))+' accepted losses miss a 20% fall at the middle peak. The three-strength check excludes an unchanged scale at 5% tolerance.');
}
const twinSets={
  differ:{text:'Bach control · Rank 5, right eye. The two waves require different response scales at the starting settings.',
    rows:'0.1 51.44 112.27 220.67 161.9\n0.3 125.59 195.59 248.45 217.66\n1 183.05 229.08 298.52 326.96\n3 216.09 294.38 349.97 354.52\n10 220.95 294.77 368.71 366.74'},
  double:{text:'Bach control · Rank 4, right eye. Cross-block identity is disputed. Use only as a sensitivity example.',
    rows:'0.1 88.81 79.62 127.36 102.78\n0.3 132.53 166.97 136.5 136.16\n1 182.72 231.12 211.25 202.28\n3 213.57 265.56 275.45 283.73\n10 226.76 278.24 279.1 328.3'},
  reject:{text:'Bach control · Rank 1, right eye. Inspect the two weakest b-wave peaks at the first visit.',
    rows:'0.1 70.76 46.44 89.54 38.55\n0.3 118.19 119.92 69.44 48.18\n1 142.56 149.71 131.21 91.05\n3 193.2 203.43 130.98 181.81\n10 212.56 184.96 145.59 182.44'},
  demo:{text:'Fictional. Each wave alone admits an unchanged scale at zero error, but the two shifts disagree.',rows:'1 2 1 2 3\n3 4 2 4 6'},
  demo2:{text:'Fictional. Input doubles for both waves with unchanged curves.',rows:'0.1 42 77 21 38.5\n1 231 308 115.5 154\n10 420 440 210 220'},
  local:{text:'Use authorised numeric data only. Keep missing and rejected records in a separate roster.',rows:''}
};
let paired=null;
function resetTwin(k){
  el('twinPick').value=k;el('twinData').value=twinSets[k].rows;
  set('twinNote',twinSets[k].text);
  el('twinRange').value='both';el('twinLow').value='0.5';el('twinHigh').value='2';
  el('twinError').value=k==='demo2'?'0':'10';
  solveTwin();
}
function twinVerdict(m){
  if(m.status==='order')return ['Stop · Order',m.order.every(Boolean)?'Both waves fail ordering':(m.order[0]?'The a-wave':'The b-wave')+' fails ordering',
    'At least one visit fails before comparing the waves. Inspect the response branch and trace quality first.'];
  if(m.status==='single')return ['Stop · Single-wave model','A single wave already fails',
    'At least one wave cannot fit any response scale within this input range. The joint test cannot isolate a recording factor.'];
  if(m.status==='no_shared_q')return ['No shared input','The waves need different input shifts',
    'Each wave can fit individually, but no single input multiplier works for both, even with separate gains.'];
  if(m.status==='no_shared_g')return ['Different scales needed','One recording gain cannot fit both waves',
    'A shared input shift works if the waves can scale separately. Check waveform quality and response shape before interpreting the difference.'];
  if(m.status==='unit')return ['Fixed scale possible','Both waves allow an unchanged scale',
    'One input shift can fit both waves without changing either vertical scale. Other explanations may fit as well.'];
  if(m.below&&m.above)return ['Common scale · Two directions','A common change fits in either direction',
    'A single vertical change can fit both waves. A scale of one is excluded, while smaller and larger scales are both possible.'];
  return ['Common change needed',m.below?'A lower common scale fits':'A higher common scale fits',
    'Both waves can share a single response scale. Its direction is conditional on these settings. Recording gain can affect both waves.'];
}
function showPair(){
  if(!paired||el('pair').hidden)return;
  const {a,b,m}=paired;
  drawPeaks(a,'peakA');drawPeaks(b,'peakB');drawBands(m.gains,'twinBands');
}
function pairChecks(m){
  const [tag,headline,detail]=twinVerdict(m);
  set('twinFlag',tag);set('twinTitle',headline);set('twinMeaning',detail);
  el('twinHead').dataset.state=m.status;
  el('twinHead').classList.toggle('caution',!m.common);
  const checks=el('checks');checks.replaceChildren();
  const good=!m.order.some(Boolean), possible=good&&!m.single.some(Boolean);
  const labels=[
    ['Rising order within each visit',good?'Both pass':(m.order.every(Boolean)?'Both fail':(m.order[0]?'a':'b')+' fails')],
    ['Fit each wave separately',good?(possible?'Both pass':(m.single.every(Boolean)?'Both fail':(m.single[0]?'a':'b')+' fails')):'—'],
    ['Shared input shift, separate scales',possible?(m.separate?'Fits':'Fails'):'—'],
    ['Shared input shift and scale',m.separate?(m.common?'Fits':'Fails'):'—'],
    ['Shared input shift, scale fixed at 1',m.common?(m.unit?'Fits':'Fails'):'—']
  ];
  for(const [name,pass] of labels){
    const row=document.createElement('div'),value=document.createElement('strong');
    row.textContent=name;value.textContent=pass;row.append(value);checks.append(row);
  }
  const out=el('pairBands');out.replaceChildren();
  for(const [i,[a,b]] of m.gains.entries()){
    if(i){const sep=document.createElement('em');sep.textContent='or';out.append(sep);}
    const item=document.createElement('span');
    item.textContent=(a===0?'(0':'['+scaleLabel(a,m.unit))+' – '+(b===null?'∞)':scaleLabel(b,m.unit)+']');out.append(item);
  }
  set('pairCaution',m.common?'Possible common scales on a log axis. Rounded limits can hide a difference from 1. The fixed-scale decision above uses exact values.':
    'No compatible common scale at the selected limits. A failure cannot identify tissue injury.');
}
function solveTwin(){
  try{
    const option=el('twinRange').value;
    el('twinExtra').hidden=option!=='custom';
    const [qmin,qmax]=ranges[option] || [el('twinLow').value.trim(),el('twinHigh').value.trim()];
    if(![qmin,qmax].every(v=>dec.test(v)&&Number(v)>0)||Number(qmin)>Number(qmax))throw Error('Check the two input factors. Enter positive limits, lower first.');
    const raw=el('twinError').value.trim();
    if(!err.test(raw))throw Error('Use an error from 0 to below 100%, up to four decimal places.');
    const [whole,part='']=raw.split('.');
    const e='0.'+whole.padStart(2,'0')+part;
    const source=el('twinData').value;
    if(source.length>4096||/[^\x09\x0a\x0d\x20-\x7e]/.test(source)) throw Error('Use a small table of plain decimal numbers only.');
    const lines=source.replace(/\r\n?/g,'\n').replace(/\n+$/,'').split('\n');
    if(lines.length<2||lines.length>16)throw Error('Use 2–16 rows, each with five positive numbers.');
    const data=lines.map((v,i)=>{
      if(v.includes(',')&&v.includes('\t'))throw Error('Choose one separator within each row.');
      const r=v.includes(',')||v.includes('\t')?v.split(v.includes(',')?',':'\t').map(x=>x.trim()):v.trim().split(/ +/);
      if(r.length!==5||r.some(n=>!dec.test(n)||Number(n)<=0))throw Error('Row '+(i+1)+' needs five positive decimals with up to 8 whole and 6 fractional digits.');
      return r;
    });
    const [s,xa,ya,xb,yb]=[0,1,2,3,4].map(j=>data.map(r=>r[j]));
    if(s.some((v,i)=>i&&Number(v)<=Number(s[i-1])))throw Error('Use strictly increasing strengths.');
    const m=window.PairEngine.analyze({s,xa,ya,xb,yb,qmin,qmax,e});
    paired={m,a:{s:s.map(Number),x:xa.map(Number),y:ya.map(Number)},
              b:{s:s.map(Number),x:xb.map(Number),y:yb.map(Number)}};
    set('twoIssue','');el('twinPrompt').hidden=true;el('twinResult').hidden=false;
    pairChecks(m);showPair();
  }catch(ex){
    paired=null;el('twinPrompt').hidden=false;el('twinResult').hidden=true;
    set('twoIssue',ex.message);set('twoHelp',ex.message);el('twinHead').removeAttribute('data-state');
    for(const id of ['twinFlag','twinTitle','twinMeaning','checks','pairBands','peakA','peakB','twinBands'])set(id,'');
  }
}
el('twinPick').onchange=()=>resetTwin(el('twinPick').value);
el('twinData').oninput=()=>{el('twinPick').value='local';set('twinNote',twinSets.local.text);solveTwin();};
el('clearPair').onclick=()=>{resetTwin('local');el('twinData').focus();};
el('twinRange').onchange=solveTwin;
for(const id of ['twinLow','twinHigh','twinError'])el(id).addEventListener('input',solveTwin);
function switchView(view){
  for (const [key,id] of [['profile','toProfile'],['pair','toPair'],['selection','toSelection']]){
    el(key).hidden=key!==view;
    el(id).setAttribute('aria-pressed',String(key===view));
  }
  if(view==='selection'){
    el('tryProfile').textContent=el('example').value==='local'?'Replace local profile with the example →':'Inspect the simulated profile →';
    reflect();
  }
  if(view==='pair')showPair();
  if(view==='profile')draw();
}
el('toProfile').onclick=()=>switchView('profile');
el('toPair').onclick=()=>switchView('pair');
el('toSelection').onclick=()=>switchView('selection');
el('tryProfile').onclick=()=>{loadExample('cross');switchView('profile');el('toProfile').focus();};
el('example').onchange=()=>loadExample(el('example').value);
el('add').onclick=()=>{
  if(rows().length>=16) return;
  markLocal();addRow(['','','']);updateRows();rows().at(-1).querySelector('input').focus();
};
el('clear').onclick=()=>{loadExample('local');rows()[0].querySelector('input').focus();};
el('apply').onclick=pasteRows;
el('direction').onchange=solve;
for(const id of ['lower','upper','error']) el(id).addEventListener('input',solve);
const rules=Array.from(el('selection').querySelectorAll('select'));
for(const field of rules) field.addEventListener('change',reflect);
el('restore').onclick=()=>{
  rules.forEach((field,i)=>{field.selectedIndex=[1,1,1,1,0,0][i];});
  reflect();
};
window.addEventListener('resize',()=>{draw();showPair();});
resetTwin('differ');
loadExample('cross');
reflect();
})();
