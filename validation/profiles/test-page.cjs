// Functional tests of the complete local file. No web server or remote dependencies.
'use strict';
const {chromium}=require('playwright');
const {resolve}=require('node:path');
const {pathToFileURL}=require('node:url');
const {readFileSync}=require('node:fs');
const assert=require('node:assert/strict');

function selection(){
  const rows=readFileSync(resolve(__dirname,'selection.csv'),'utf8').trim().split(/\r?\n/);
  const keys=rows.shift().split(',');
  const f=s=>{const [a,b='1']=s.split('/');return Number(a)/Number(b);};
  return rows.map(row=>Object.fromEntries(row.split(',').map((s,i)=>[keys[i],f(s)])));
}

async function check(){
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||process.env.OCT_CHROME||undefined,
    headless:true,args:['--disable-gpu','--disable-background-networking']});
  try{
    const p=await browser.newPage({offline:true,viewport:{width:1280,height:900}});
    const errors=[], remote=[];
    p.on('pageerror',e=>errors.push(e.message));
    p.on('request',r=>{if(!r.url().startsWith('file:'))remote.push(r.url());});
    p.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text());});
    await p.goto(pathToFileURL(resolve(__dirname,'../../Profile.html')).href);
    const loc=id=>p.locator('#'+id);
    const text=id=>loc(id).textContent();
    const state=(pair=false)=>loc(pair?'twinHead':'assessment').getAttribute('data-state');
    const choose=(id,v)=>loc(id).selectOption(v);
    const fill=(id,v)=>loc(id).fill(v);
    async function width(w){
      await p.setViewportSize({width:w,height:850});
      await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));
      const issues=await p.evaluate(()=>{
        const out=[];
        if(document.documentElement.scrollWidth>innerWidth)out.push('Horizontal overflow');
        for(const svg of document.querySelectorAll('svg.chart')){
          if(!svg.getBoundingClientRect().width)continue;
          const w=svg.viewBox.baseVal.width,h=svg.viewBox.baseVal.height;
          const boxes=[];
          for(const node of svg.querySelectorAll('text')){
            const b=node.getBBox();
            if(b.x< -1||b.y< -1||b.x+b.width>w+1||b.y+b.height>h+1)
              out.push('Chart overrun '+svg.id+' '+node.textContent);
            for(const a of boxes){
              if(b.x<a.x+a.width && a.x<b.x+b.width && b.y<a.y+a.height && a.y<b.y+b.height)
                out.push('Label overlap '+svg.id+' '+node.textContent);
            }
            boxes.push(b);
          }
        }
        return out;
      });
      assert.deepEqual(issues,[],w+'px '+issues.join(', '));
    }
    const widths=[320,390,768,860,1280];
    assert.equal(await state(),'split');assert.equal(await text('fixedError'),'12%');
    assert.equal(await p.locator('#ranges span').count(),2);
    for(const w of widths)await width(w);
    for(const [key,expect] of [['up','below'],['down','above'],['both','split']]){
      await choose('direction',key);assert.equal(await state(),expect);
    }
    await fill('error','11.9999');assert.equal(await state(),'split');
    await fill('error','12');assert.equal(await state(),'fit');
    await fill('error','100');assert.equal(await state(),null);
    assert.equal(await text('verdict'),'');assert.equal(await loc('result').isVisible(),false);
    for(const [key,expect] of [['only','fit'],['rabbit','stop'],['empty','stop']]){
      await choose('example',key);assert.equal(await state(),expect);
      if(key==='rabbit')assert.match(await text('status'),/Ordering/);
    }
    await choose('direction','both');assert.equal(await p.locator('#ranges span').count(),2);
    await choose('direction','custom');await fill('lower','4');assert.equal(await state(),null);
    await fill('upper','4');assert.match(await text('ranges'),/\(0/);
    await loc('clear').click();
    assert.equal(await p.locator('#dataRows input').count(),6);assert.equal(await state(),null);
    await p.locator('#pastePanel summary').click();
    for(const bad of ['1 1 1','1 1 2\n1 3 4','1 0 3\n2 2 3','1 2 3 A\n2 3 4','1\t\t3\n2 3 4','1 2 3\n2,3,4,']){
      await fill('paste',bad);await loc('apply').click();
      assert.match(await text('pasteissue'),/unchanged/);assert.equal(await state(),null);
    }
    await fill('paste','0.1,42,57.75\n1,231,231\n10,420,330\n');await loc('apply').click();
    assert.equal(await state(),'split');assert.equal(await loc('paste').inputValue(),'');
    await loc('add').click();assert.equal(await state(),null);
    await p.locator('#dataRows .kill').last().click();assert.equal(await state(),'split');
    await loc('toPair').click();
    assert.equal(await state(true),'no_shared_g');
    assert.equal(await loc('twinBands').isVisible(),false);
    for(const w of widths)await width(w);
    for(const [key,expect] of [['reject','order'],['demo','no_shared_g'],['demo2','unit'],['double','free_only']]){
      await choose('twinPick',key);assert.equal(await state(true),expect);
    }
    assert.equal(await p.locator('#pairBands span').count(),2);
    assert.equal(await loc('twinBands').isVisible(),true);
    await fill('twinData','1 1 1 1 1\n4 2 2 2 2\n16 3 9 9 3');
    await fill('twinError','0');assert.equal(await state(true),'no_shared_q');
    await choose('twinRange','same');assert.equal(await state(true),'single');
    await fill('twinData','1 100 100.001 100 100.001\n2 200 200.002 200 200.002');
    assert.equal(await state(true),'free_only');assert.match(await text('pairBands'),/1\.00001/);
    await fill('twinError','-1');assert.equal(await state(true),null);
    await fill('twinError','5');await choose('twinRange','custom');await fill('twinHigh','0.2');
    assert.equal(await state(true),null);await fill('twinHigh','2');assert.equal(await state(true),'unit');
    await loc('clearPair').click();assert.equal(await state(true),null);
    assert.equal(await text('twinTitle'),'');
    for(const bad of ['1 3 3 2 1\n1 3 3 3 3','1 2 3 1 0\n2 2 3 1 2','1 2 3 1 3\n2 4','1,2,,3,4\n2,2,2,3,4']){
      await fill('twinData',bad);assert.equal(await state(true),null);
    }
    await loc('toSelection').click();assert.match(await text('selectionShare'),/16%/);
    await p.emulateMedia({colorScheme:'dark'});
    for(const w of widths)await width(w);
    const checked=await p.evaluate(data=>{
      const get=id=>document.getElementById(id);
      const val=s=>Number(s.replaceAll(',',''));
      const frac=f=>Math.round(100*f)+'%';
      const codes=['prior','shared','realPass','hiddenPass','lossRates','accepted'];
      const counts=['reader_selected','selected','tested','tested_loss'];
      for(const r of data){
        const values=[frac(r.hidden),frac(r.shared),frac(r.real_pass),frac(r.hidden_pass),
          [r.real_loss*100,r.hidden_loss*100].join(','),[r.loss_accepted*100,r.other_accepted*100].join(',')];
        codes.forEach((id,i)=>{get(id).value=values[i];});
        get('accepted').dispatchEvent(new Event('change'));
        const totals=Array.from(get('steps').querySelectorAll('strong'),s=>val(s.textContent));
        if(totals[0]!==4096||counts.some((k,j)=>Math.abs(totals[j+1]-r[k]*4096)>1e-8))
          throw Error('Selection counts differ '+values);
        const [first,second,low,high]=get('rangeMsg').textContent.match(/[0-9][\d,\.]*\d|[0-9]/g).map(val);
        if(![first,second,low,high].every((v,i)=>Math.abs(v-totals[2]*
          [r.hidden_share,1,r.same_n_min_hidden_share,r.same_n_max_hidden_share][i])<1e-6))
          throw Error('Hidden ranges differ '+values);
      }
      return data.length;
    },selection());
    assert.equal(checked,972);
    await loc('restore').click();
    assert.match(await text('rangeMsg'),/192 hidden out of 1,200/);
    assert.match(await text('rangeMsg'),/0–368/);
    await loc('tryProfile').click();assert.equal(await state(),'split');
    await width(320);
    assert.deepEqual(remote,[]);assert.deepEqual(errors,[]);
    console.log('PASS offline profile, both waves, all 972 visibility scenarios, validation, 5 widths and no network requests.');
  } finally {await browser.close();}
}
check().catch(e=>{console.error(e);process.exitCode=1;});
