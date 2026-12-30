'use strict';
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('url'), path=require('node:path');
const root=path.resolve(__dirname,'../../..');
const url=pathToFileURL(path.resolve(process.argv[2]||path.join(root,'Waves.html'))).href;
const capture=process.argv[3];
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.OCT_CHROME||undefined,
    args:['--disable-background-networking','--disable-gpu']});
  const errors=[],requests=[];
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1280,height:960}});
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
    page.on('request',r=>{if(r.url()!==url)requests.push(r.url())});
    await page.goto(url,{waitUntil:'load'});
    const text=id=>page.locator('#'+id).innerText();
    const state=()=>page.locator('#out').getAttribute('data-state');
    const check=async (name)=>{
      const over=await page.evaluate(()=>{
        const all=[...document.querySelectorAll('header,main,section,th,td,button,input,select,textarea,h1,h2,p,details,summary,label')];
        return all.filter(e=>e.getBoundingClientRect().width>0 && (
          e.getBoundingClientRect().right>innerWidth+1 || e.getBoundingClientRect().left< -1 ||
          (e.scrollWidth>e.clientWidth+2 && !['SELECT'].includes(e.nodeName))))
          .map(e=>[e.tagName,e.id,e.scrollWidth,e.clientWidth]);
      });
      assert.deepEqual(over,[],name+JSON.stringify(over));
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    };
    const cases=[
      ['split','over','40.58 µV'],['split8','stop',''],['ou','fit','6.33 µV'],
      ['ou45','stop',''],['mixed','over','4.00 µV'],['plain','fit','0.00 µV'],['own','incomplete','']
    ];
    let n=0;
    for (let w of [1280,1000,810,768,600,430,375,320]){
      await page.setViewportSize({width:w,height:960});
      for(const [key,st,amt] of cases){
        await page.selectOption('#sample',key);
        assert.equal(await state(),st,key);
        if(amt)assert.equal(await text('amount'),amt);
        if(st==='over'||st==='fit'){
          await page.locator('#fitdata summary').click();
          assert(await page.locator('#witness').isVisible());
        }
        await check(key+' '+w);
        if(capture && key==='split' && [1280,375,320].includes(w)){
          await page.screenshot({path:path.join(capture,'Waves'+w+'.png'),fullPage:true});
        }
        n++;
      }
    }
    await page.click('#showEye');
    const table=()=>page.locator('#eyeStates td').allTextContents();
    const eyeTests=[
      ['small',['Over shift limit','Over shift limit','Gain only','Gain only']],
      ['together',['Over shift limit','Over shift limit','Over shift limit','Gain only']],
      ['mdx8',null],['mdx12',null],['local',[]]
    ];
    let eyeLayouts=0;
    for(const w of [1280,1000,810,768,600,430,375,320]){
      await page.setViewportSize({width:w,height:960});
      for(const [key,answer] of eyeTests){
        await page.selectOption('#eyeSample',key);
        const actual=await table();
        if(answer)assert.deepEqual(actual,answer,key);
        else {
          assert.deepEqual(actual.slice(2),['Fits with shift','Fits with shift']);
          assert(['No peak fit','Over shift limit'].includes(actual[1]));
        }
        await check('individual '+key+' '+w);
        if(capture&&w===1280&&key!=='local')
          await page.pdf({path:path.join(capture,'eyes-'+key+'.pdf'),format:'A4'});
        if(capture && key==='mdx12' && [1280,375,320].includes(w))
          await page.screenshot({path:path.join(capture,'Eyes'+w+'.png'),fullPage:true});
        eyeLayouts++;
      }
    }
    await page.selectOption('#eyeSample','small');
    const initial=await page.inputValue('#eyeRows');
    await page.fill('#eyeRows',initial+'\nR,A1,L,1,2,1,2');
    assert.deepEqual(await table(),[]);assert(await page.locator('#print').isDisabled());
    await page.click('#runEye');assert.match(await text('eyeError'),/Repeated/);
    await page.fill('#eyeRows',initial.replaceAll(',','\t'));
    await page.click('#runEye');
    assert.deepEqual(await table(),eyeTests[0][1]);assert.equal(await page.inputValue('#eyeSample'),'local');
    await page.fill('#eyeLimit','4');await page.click('#runEye');
    assert.deepEqual(await table(),['Fits with shift','Fits with shift','Gain only','Gain only']);
    await page.fill('#eyeGain','0.99');await page.click('#runEye');
    assert.deepEqual(await table(),[]);assert(await page.locator('#print').isDisabled());
    await page.click('#clearEye');assert.equal(await page.inputValue('#eyeGain'),'');
    assert.equal(await page.inputValue('#eyeRows'),'group,animal,eye,a0,b0,a1,b1\n');
    await page.click('#showFour');
    let fourLayouts=0;
    const tests4=[
      ['balanced','0.00',6],['minus','−20.00',0],['plus','+20.00',0],
      ['back','−45.00',4],['coh','−45.00',4],['local',null,0]
    ];
    for(const w of [1280,1000,810,768,600,430,375,320]){
      await page.setViewportSize({width:w,height:960});
      for(const [k,v,n] of tests4){
        await page.selectOption('#fourSample',k);
        if(v)assert.equal(await text('fourTitle'),v+' µV on the peak');
        assert.equal(await page.locator('#fourStates td[data-fit=yes]').count(),n);
        assert.equal(await page.locator('#print').isDisabled(),k==='local');
        await check('four groups '+k+' '+w);
        if(capture&&w===1280&&k!=='local')
          await page.pdf({path:path.join(capture,'four-'+k+'.pdf'),format:'A4'});
        if(capture && k==='minus' && [1280,375,320].includes(w))
          await page.screenshot({path:path.join(capture,'Four'+w+'.png'),fullPage:true});
        fourLayouts++;
      }
    }
    await page.selectOption('#fourSample','plus');
    await page.fill('#fourGain','1.1');await page.fill('#fourLimit','2.16');
    assert(await page.locator('#print').isDisabled());
    await page.click('#runFour');
    assert.equal((await page.locator('#fourStates td').allTextContents())[3],'Fits with shift');
    await page.fill('#fourRows',(await page.inputValue('#fourRows')).split('\n').slice(0,4).join('\n'));
    await page.click('#runFour');
    assert(await page.locator('#print').isDisabled());
    assert.equal(await page.locator('#fourStates tr').count(),0);
    assert.equal(await page.inputValue('#fourSample'),'local');
    await page.click('#clearFour');
    assert.equal(await page.inputValue('#fourLimit'),'');
    await page.click('#showEye');assert(await page.locator('#print').isDisabled());
    await page.click('#showGroup');
    assert.equal(await page.locator('[aria-pressed=true]').count(),1);
    console.log('PASS',fourLayouts,'four-cell layouts and required comparators');
    console.log('PASS',eyeLayouts,'individual eye layouts, display, parsing, stale result prevention, both date examples');
    await page.selectOption('#sample','mixed');
    await page.check('#common');
    assert.equal(await text('amount'),'4.00 µV');
    await page.selectOption('#sample','split');
    await page.check('#common');
    assert.equal(await state(),'stop');
    await page.check('#distinct');
    await page.fill('#budget','41');
    assert.equal(await state(),'fit');
    await page.fill('#budget','40.58');
    assert.equal(await state(),'over');
    assert.match(await text('reason'),/rounding/);
    await page.fill('#gain','0.95');
    assert.equal(await state(),'incomplete');
    assert(await page.locator('#print').isDisabled());
    await page.fill('#gain','1.15');
    await page.fill('#r0a','-100');assert.equal(await state(),'incomplete');
    assert.equal(await page.inputValue('#sample'),'own');
    await page.fill('#r0a','1000');
    assert(await page.locator('#negative').isVisible());
    await page.click('#clear');
    assert.equal(await state(),'incomplete');
    for(const id of ['witness','changes','amount','fitnote','equal','negative']){
      assert.equal(await page.locator('#'+id).textContent(),'');
    }
    assert.equal(await page.locator('input:focus').getAttribute('id'),'r0a');
    for(const [i,v] of ['100','110','5','15','1','11','1','11','1','94'].entries()){
      await page.fill('#'+['r0a','r0b','r1a','r1b','v0a','v0b','v1a','v1b','gain','budget'][i],v);
    }
    assert.equal(await text('amount'),'94.00 µV');
    assert.equal(await text('ribbon'),'On the boundary');
    if(capture){
      await page.setViewportSize({width:1280,height:960});
      for(const key of ['split','split8','ou','ou45','plain','mixed']){
        await page.selectOption('#sample',key);
        await page.pdf({path:path.join(capture,'print-'+key+'.pdf'),format:'A4'});
        assert.equal(await page.locator('.printedValue').count(),0);
      }
    }
    await page.emulateMedia({media:'print'});
    assert(await page.locator('#reportLabel').isVisible());
    assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
    await page.emulateMedia({media:'screen'});
    await page.fill('#r0a','912.375');
    await page.click('#showEye');
    await page.fill('#eyeRows','two-group-canary');
    await page.click('#showFour');
    await page.fill('#fourRows','four-cell-canary');
    assert.equal(await page.inputValue('#eyeRows'),'two-group-canary');
    await page.reload();
    assert.equal(await state(),'over');
    assert.equal(await page.inputValue('#eyeSample'),'small');
    assert.equal(await page.inputValue('#fourSample'),'balanced');
    assert.notEqual(await page.inputValue('#r0a'),'912.375');
    for(const id of ['eyeRows','fourRows']){
      const rows=await page.inputValue('#'+id);
      assert(!rows.includes('canary') && rows.split('\n').length>=5);
    }
    console.log('PASS reload resets all three views');
    assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
    console.log('PASS',n,'offline example layouts, exact boundary and modes, validation, clearing, no external requests');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
