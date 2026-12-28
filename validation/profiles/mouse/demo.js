'use strict';
(() => {
  const curves = /* COUNTS */;
  const el = id => document.getElementById(id);
  const text = (id,t) => { el(id).textContent=String(t); };
  const svg=el('plot');
  const ns='http://www.w3.org/2000/svg';
  const scales=['lower','upper'];
  const left=31, right=16;
  let shape='', mapX=x=>x, mapY=y=>y, track=[];
  function add(kind,attrs,label){
    const n=document.createElementNS(ns,kind);
    for(const [k,v] of Object.entries(attrs)) n.setAttribute(k,v);
    if(label!==undefined)n.textContent=label;
    svg.appendChild(n);
    return n;
  }
  function rebuild(w,h,error,mode){
    svg.replaceChildren();
    const top=9,base=h-45;
    mapX=i=>left+(w-left-right)*i/99;
    mapY=n=>base-(base-top)*n/120;
    for(const v of [0,30,60,90,120]){
      add('line',{x1:left,x2:w-right,y1:mapY(v),y2:mapY(v),class:'grid'});
      add('text',{x:left-6,y:mapY(v)+4,'text-anchor':'end',class:'axis'},v);
    }
    for(const v of [0,25,50,75,99]){
      add('text',{x:mapX(v),y:base+17,'text-anchor':'middle',class:'axis'},v+'%');
    }
    add('text',{class:'axis',x:(w+left-right)/2,y:h-4,'text-anchor':'middle'},'Reduction applied in software');
    const line=add('line',{y1:top,y2:base,stroke:'var(--mute)','stroke-width':1.4,'stroke-dasharray':'3 3'});
    for(const [i,split] of scales.entries()){
      const points=curves[split][error].rows.map((row,index)=>
        mapX(index).toFixed(2)+','+mapY(row[mode]).toFixed(2)).join(' ');
      const style={points,fill:'none',stroke:i?'var(--b)':'var(--a)','stroke-width':3,
        'stroke-linejoin':'round','stroke-linecap':'round'};
      if(i)style['stroke-dasharray']='7 5';
      add('polyline',style);
    }
    track=[line,
      add('circle',{r:6.5,fill:'var(--a)',stroke:'white','stroke-width':1.5}),
      add('rect',{width:8,height:8,fill:'var(--b)',stroke:'white','stroke-width':1.2})];
  }

  function update(){
    const error=el('error').value, p=Number(el('loss').value);
    const mode=Number(el('direction').value==='nominal');
    const w=svg.clientWidth, h=svg.clientHeight;
    const key=[error,mode,w,h].join('/');
    if(shape!==key){
      rebuild(w,h,error,mode);
      shape=key;
    }
    text('amount',p+'%');
    el('loss').setAttribute('aria-valuetext',p+' percent');
    text('current','At '+p+'% reduction');
    for(const n of [25,75]) el('set'+n).setAttribute('aria-pressed',String(p===n));
    const x=mapX(p);
    track[0].setAttribute('x1',x);
    track[0].setAttribute('x2',x);
    for (const [i,s] of scales.entries()){
      const group=curves[s][error],r=group.rows[p];
      const columns={Hits:r[mode], N:group.eyes, Total:r[mode], Matched:r[2],Direct:r[3],
        Mice:r[4+mode],Both:r[6+mode],Animals:group.mice,Pairs:group.both};
      for(const [k,v] of Object.entries(columns))text(s+k,v);
      const y=mapY(r[mode]);
      track[i+1].setAttribute('transform',i?'translate('+(x-4)+' '+(y-4)+')':'translate('+x+' '+y+')');
    }
    const g=curves.lower[error], a=g.rows[p], b=curves.upper[error].rows[p];
    const relative=((1-(100-Number(error))/(100+Number(error)))*100);
    const cutoff=relative.toFixed(2).replace(/\.00$/,'');
    text('contrast','The matched rule requires a drop greater than '+cutoff+'%'+
         (Number(error)?' (rounded).':'.')+' Both simpler checks use only the last two peaks after eligibility is established.');
    text('exclusions',g.eyes+' of 120 eyes fit the unmodified nominal order in both comparisons. The second row requires two eligible eyes.');
    const title='At '+p+'% digital reduction, '+a[mode]+' lower and '+b[mode]+' upper eyes exclude an unchanged scale among '+g.eyes+' eligible eyes per split.';
    svg.setAttribute('aria-label',title);
    let summary;
    if(p===0)summary='Before any change, the nominal order must fit. Ineligible eyes stay out of both comparisons.';
    else if(!mode && p>25 && a[8]){
      const n=a[8], start=g.rows[25][0];
      summary='Of the '+start+' lower-level eyes flagged at 25%, '+n+(n===1?' now fits':' now fit')+' an unchanged scale again, but only if the light direction reverses.';
    }else if(!mode && p===25 && error==='10'){
      summary='The same 45 eyes are flagged by the simpler brighter-pair rule at matched error. Now try 75%.';
    }else if(mode){
      summary='Ruling out a decrease in effective light adds '+(a[1]-a[0])+' lower and '+(b[1]-b[0])+' upper flags. That restriction needs separate evidence.';
    }else{
      summary='Allowing a decrease in effective light removes '+(a[1]-a[0])+' lower and '+(b[1]-b[0])+' upper flags compared with the same-or-higher setting.';
    }
    text('interpret',summary);
  }
  function setLoss(v){el('loss').value=String(v);update();}
  for(const p of [25,75])el('set'+p).addEventListener('click',()=>setLoss(p));
  el('loss').addEventListener('input',update);
  el('error').addEventListener('change',update);
  el('direction').addEventListener('change',update);
  svg.addEventListener('click',e=>{
    const rect=svg.getBoundingClientRect();
    const x=e.clientX-rect.left-left;
    setLoss(Math.min(99,Math.max(0,Math.round(99*x/(rect.width-left-right)))));
  });
  new ResizeObserver(update).observe(svg);
  update();
})();
