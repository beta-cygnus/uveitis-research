// Optional Playwright check. All rows are fictional. No server is started.
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url')
const assert=require('node:assert/strict'),{chromium}=require('playwright')
const file=path.resolve(__dirname,'../../../Review.html')
const url=pathToFileURL(file).href
const cases=JSON.parse(fs.readFileSync(path.join(__dirname,'cases.json'),'utf8'))
;(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.OCT_CHROME||undefined,
    args:['--disable-background-networking','--disable-gpu']})
 try{
  const page=await browser.newPage({offline:true}),issues=[]
  page.setDefaultTimeout(7000)
  page.on('pageerror',e=>issues.push(e.message))
  page.on('console',e=>{if(e.type()==='error')issues.push(e.text())})
  page.on('request',q=>{if(q.url()!==url)issues.push('unexpected request')})
  page.on('dialog',d=>d.accept())
  await page.goto(url)
  const click=q=>page.click(q)
  const text=q=>page.locator(q).innerText()
  const fit=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  const submit=async csv=>{await page.fill('#raw',csv);await click('#run')}
  const header=await page.evaluate(()=>engine().extended)
  for(const width of [1280,768,375,320]){
    await page.setViewportSize({width,height:840})
    await click('#reference')
    for(const [signal,expected] of [['DA10',['−2.25','+1.75']],['DA3',['+4.5','+12']],['LA3',['−3.43','−13.65']]]){
      await click('[data-signal="'+signal+'"]')
      for(const scope of ['all','central','both']){
        await click('[data-coverage="'+scope+'"]')
        const value=await text('#selection')
        assert(value.includes('Mean b change '+expected[+(scope==='both')]+' µV'),value)
        assert(value.includes(scope==='both'?'3/4 eyes':'4/4 eyes'))
        await fit()
      }
    }
    await click('#kiel')
    assert.equal(await page.isVisible('#study'),false)
    for(const day of [10,13])for(const omit of [0,1]){
      await click('[data-day="'+day+'"]')
      await click('[data-omit="'+omit+'"]')
      const bound=await text('[data-band="all"] .kValue')
      assert.equal(bound,(day===10?['−0.1949 to −0.1796','−0.2395 to −0.1275']:['+0.065 to +0.126','+0.0205 to +0.1832'])[omit])
      for (const floor of [0,1]){
        await click('[data-floor="'+floor+'"]')
        const unordered=await text('[data-contrast="0"]')
        const ranked=await text('[data-contrast="1"]')
        assert(unordered.includes(day===13 || (omit && floor)?'Either direction':'More required'),unordered)
        assert(ranked.includes(day===10?'More required':omit && floor?'Either direction':'Less required'),ranked)
        if(day===10&&!omit)assert(unordered.includes('+5.885 to +41.375'),unordered)
        if(day===13&&!omit)assert(ranked.includes('≤ −13.275'),ranked)
        await fit()
      }
    }
    await click('#review');await click('#demo')
    assert.match(await text('#answers'),/Fictional example/)
    assert.match(await text('#answers'),/1 eye in 1 animal shows/)
    await fit()
    await page.selectOption('#direction','lower')
    assert.match(await text('#answers'),/structural decrease/)
    await fit()
  }
  await page.setViewportSize({width:1024,height:800})
  await click('#clear')
  assert.equal(await text('#answers'),'')
  await click('#help summary')
  await click('#blank')
  assert.equal((await page.inputValue('#raw')).trim(),cases.header)
  await click('#full')
  assert.equal((await page.inputValue('#raw')).trim(),header)
  for(const row of cases.invalid){
    await submit(row.csv)
    assert(await page.isVisible('#error'),row.name)
    assert.equal(await text('#answers'),'')
  }
  for(const row of cases.valid){
    await submit(row.csv)
    assert(!await page.isVisible('#error'),row.name)
    assert.match(await text('#answers'),/Local table/)
  }
  await submit(cases.valid[0].csv)
  assert.match(await text('#answers'),/All reported −1.67.*Both scans \+3/)
  assert.match(await text('#answers'),/1 animal and 1 unit shared/)
  const unitTest=[header,...[1,2,3,4].map(k=>['A','U'+k,'PRIVATE'+k,'L',-30,90,-10,70,
    +(k<3),1,3,1,1,2,'',1,1,1,1,1,k===1?1:'?'].join(','))].join('\n')
  await submit(unitTest)
  assert.match(await text('#answers'),/has just one unit/)
  assert(!(await text('#answers')).includes('PRIVATE'))
  await page.emulateMedia({media:'print'})
  assert(!(await page.isVisible('#raw')))
  assert(!(await text('body')).includes('PRIVATE'))
  assert(await page.isVisible('#answers'))
  await page.emulateMedia({media:'screen'})
  await page.fill('#raw',header+'\n')
  assert.equal(await text('#answers'),'')
  assert(!(await page.isVisible('#print')))
  await page.fill('#raw','<img src=x onerror="throw Error(1)">')
  await click('#run')
  assert(await page.isVisible('#error'))
  assert.equal(await page.locator('img').count(),0)
  assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0)
  await page.reload()
  assert.equal(await page.inputValue('#raw'),'')
  assert.deepEqual(issues,[])
  console.log('PASS 4 widths, 9 Oxford and 8 Kiel settings, extended review, both headers, 24 fixtures, print, invalidation, no external requests or storage')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
