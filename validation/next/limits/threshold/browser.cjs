'use strict';
const {chromium}=require('playwright'), path=require('node:path'), {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict'), fs=require('node:fs');
const url=pathToFileURL(path.resolve(process.argv[2]||path.join(__dirname,'../../../../Peak.html'))).href;
const capture=process.argv[3];
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.OCT_CHROME||undefined,
  args:['--disable-background-networking','--disable-gpu']});
 try{
  const page=await browser.newPage({offline:true,viewport:{width:1280,height:1000}});
  const errors=[],requests=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  page.on('request',r=>{if(r.url()!==url)requests.push(r.url());});
  await page.goto(url);
  const text=id=>page.locator('#'+id).innerText();
  const outcome=()=>page.locator('#answers tr').evaluateAll(rows=>rows.map(x=>x.dataset.outcome).join(' '));
  const compare=async()=>page.click('#run');
  const field=async(id,x)=>{await page.fill('#'+id,x);assert(await page.locator('#print').isDisabled());};
  const cases={
    week8:'gap gap gap gap', grouped:'gap gap joint joint', swapped:'gap gap gap joint',
    exact:'joint joint joint joint', caution:'peak peak peak peak', local:''
  };
  if(capture)fs.mkdirSync(capture,{recursive:true});
  let n=0;
  for(const w of [1366,1110,961,960,768,580,520,390,360,320]){
    await page.setViewportSize({width:w,height:1000});
    for(const [key,expected] of Object.entries(cases)){
      await page.selectOption('#preset',key);
      assert.equal(await outcome(),expected,key);
      assert.equal(await page.locator('#print').isDisabled(),key==='local');
      const outside=await page.evaluate(()=>{
        const nodes=Array.from(document.querySelectorAll('p,h1,h2,h3,th,td,header,select,button,input,.panel,.result'));
        return nodes.filter(e=>e.getBoundingClientRect().width>0&&(
          e.getBoundingClientRect().left< -1||e.getBoundingClientRect().right>innerWidth+1||
          (e.scrollWidth>e.clientWidth+2&&!e.matches('select,input')))).map(e=>[e.tagName,e.id,e.scrollWidth,e.clientWidth]);
      });
      assert.deepEqual(outside,[],key+' at '+w+'px '+JSON.stringify(outside));
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      if(capture&&['week8','grouped'].includes(key)&&[1366,961,390,320].includes(w))
        await page.screenshot({path:path.join(capture,key+'-'+w+'.png'),fullPage:true});
      if(capture&&w===1366&&key!=='local')
        await page.pdf({path:path.join(capture,'threshold-'+key+'.pdf'),format:'A4'});
      n++;
    }
  }
  await page.setViewportSize({width:1200,height:960});
  await page.selectOption('#preset','week8');
  assert.equal(await page.inputValue('#rows'),fs.readFileSync(path.join(__dirname,'illustration.csv'),'utf8').trim());
  await field('peak','3.151');
  assert.equal(await outcome(),'');
  await compare();assert.equal(await outcome(),cases.week8);
  await field('peak','3.152');await compare();assert.equal(await outcome(),'gap joint joint joint');
  await field('peak','4');await compare();assert.equal(await outcome(),'gap joint joint joint');
  await field('shift','5');await compare();assert.equal(await outcome(),'gap peak peak peak');
  await page.selectOption('#preset','exact');
  await field('peak','2.9999999999999999999');await compare();assert.equal(await outcome(),cases.week8);
  await field('peak','3');await compare();assert.equal(await outcome(),cases.exact);
  await field('gain','0.999');await compare();assert.match(await text('err'),/at least 1/);
  await page.selectOption('#preset','grouped');
  const sample=await page.inputValue('#rows');
  await field('rows',sample.replace('A1,L','onlyLOCAL,L').replace('A1,R','onlyLOCAL,R').replaceAll(',','\t'));
  await compare();assert.equal(await outcome(),cases.grouped);
  await page.emulateMedia({media:'print'});
  assert(!await page.locator('#rows').isVisible());
  assert(!(await page.locator('body').innerText()).includes('onlyLOCAL'));
  assert(await page.locator('#answers').isVisible());
  await page.emulateMedia({media:'screen'});
  await field('rows',sample+'\n'+sample.split('\n')[2]);await compare();
  assert.match(await text('err'),/Repeated/);assert.equal(await outcome(),'');
  await page.click('#clear');assert.equal(await page.inputValue('#rows'),'group,animal,eye,a0,b0,a1,b1\n');
  for(const id of ['gain','peak','shift'])assert.equal(await page.inputValue('#'+id),'');
  assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
  await page.reload();assert.equal(await outcome(),cases.week8);
  assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
  console.log('PASS',n,'layouts, local inputs, exact boundary, invalid wave, stale results, clear, print privacy, offline');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
