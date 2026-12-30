// Optional, offline UI tests. All examples are fictional and calculated by hand.
const assert = require('node:assert/strict')
const path = require('node:path')
const {pathToFileURL} = require('node:url')
const {chromium} = require('playwright')
const file = process.argv[2] ? path.resolve(process.argv[2]) : path.resolve(__dirname, '../../../Review.html')
const url = pathToFileURL(file).href
const header = 'group,unit,animal,eye,a0,b0,a1,b1,scan0,scan1,i0,i1,s0,s1,early,matched,v0a,v0b,v1a,v1b,trace'
const row = (n,a0,b0,a1,b1,scan,trace) =>
  ['A','U'+n,'M'+n,'R',a0,b0,a1,b1,scan,1,'','','','','','?','?','?','?','?',trace].join(',')
const reversal = 'Direction reverses with the scan requirement.'
const different = 'The omitted subset differs in direction.'
const norm = text => text.replace(/−/g,'-').replace(/\s+/g,' ').trim()
const numbers = text => text.match(/[+-]\d+(?:\.\d+)?|—/g) || []

;(async()=>{
  const browser = await chromium.launch({headless:true,executablePath:process.env.OCT_CHROME || undefined,
    args:['--disable-background-networking','--disable-gpu']})
  try {
    const page = await browser.newPage({offline:true})
    page.setDefaultTimeout(7000)
    const issues = []
    page.on('pageerror',e=>issues.push(e.message))
    page.on('console',e=>{ if(e.type()==='error')issues.push(e.text()) })
    page.on('request',q=>{ if(q.url()!==url)issues.push('unexpected request') })
    page.on('dialog',d=>d.accept())
    await page.goto(url)
    await page.click('#review')
    async function submit(rows){
      await page.fill('#raw',[header,...rows].join('\n'))
      await page.click('#run')
      assert(!await page.isVisible('#error'),await page.innerText('#error'))
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'page overflows')
    }
    async function check(rows,b,p,notice,accepted){
      await submit(rows)
      assert.equal(await page.locator('#coverageNotice').count(),1,'missing coverage notice')
      const summary=norm(await page.innerText('#coverageNotice'))
      const first=summary.search(/b-wave/i)
      const second=summary.search(/\bP\b|\bpeak\b/i)
      assert(first>=0 && second>first,summary)
      const left=summary.slice(first,second), right=summary.slice(second)
      assert.deepEqual(numbers(left),b,left)
      assert.deepEqual(numbers(right),p,right)
      for(const msg of [reversal,different]){
        assert.equal(left.includes(msg),notice===msg,left)
        assert(!right.includes(msg),right)
      }
      const table=await page.locator('#accepted tr').evaluateAll(list=>
        list.map(tr=>Array.from(tr.cells,c=>c.textContent.trim())))
      for(const [label,expected] of Object.entries(accepted)){
        const matches=table.filter(cells=>cells[0].includes(label))
        assert.equal(matches.length,1,label+' missing or repeated in accepted-only table')
        assert.deepEqual(matches[0].slice(-3).map(norm),expected,label)
      }
      const traceAlert=norm(await page.innerText('#accepted'))
      assert.equal(traceAlert.includes('Dropping unverified traces reverses the b-wave and estimated peak'),rows[1].endsWith(',?'),traceAlert)
    }
    async function gradeOnly(){
      const records=[]
      // One eye per animal, no ERG amplitudes, every field readable and matched.
      for(const [group,fall,n,events] of [['A',1,1,0],['A',0,4,1],['B',1,4,3],['B',0,1,1]]){
        for(let i=0;i<n;i++){
          const k='M'+records.length
          records.push([group,k,k,'R','','','','',1,1,2,2-fall,0,+(i<events),'',1,1,1,1,1,'?'].join(','))
        }
      }
      await submit(records)
      const report=norm(await page.innerText('#answers'))
      assert.match(report,/Electrical results are withheld/)
      assert.match(report,/No eye meets the full criteria/)
      assert.match(report,/Pooling reverses the direction seen in each group for all graded, comparable views/)
      assert.match(report,/Possible gap from \+20 to \+20 percentage points/)
      const lines=await page.locator('#answers tr').evaluateAll(list=>list.map(tr=>tr.innerText))
      const actual=lines.map(norm)
      for(const expected of [
        'All graded 10 10 5 3/5 2/5 +20','Comparable views 10 10 5 3/5 2/5 +20',
        'Group A 5 5 4 0/1 1/4 -25','Comparable · A 5 5 4 0/1 1/4 -25',
        'Group B 5 5 1 3/4 1/1 -25','Comparable · B 5 5 1 3/4 1/1 -25',
        'A 1 4 -25 to -25','B 4 1 -25 to -25'
      ])assert(actual.includes(expected),expected)
    }

    for(const width of [1280,768,375,320]){
      await page.setViewportSize({width,height:840})
      // Trace status changes the result even with perfect scan coverage.
      await check([row(1,-20,100,-20,90,1,1),row(2,-20,100,-20,130,1,'?')],
        ['+10','+10','—'],['+10','+10','—'],null,
        {'All accepted':['0','-10','-10'],'Both scans':['0','-10','-10'],'Omitted':['—','—','—']})

      // Changing the scan rule reverses b but leaves P changes positive.
      const paired = row(2,-60,110,-60,120,1,1)
      await check([row(1,-60,110,-10,80,0,1),paired],
        ['-10','+10','-30'],['+15','+10','+20'],reversal,
        {'All accepted':['-25','-10','+15'],'Both scans':['0','+10','+10'],'Omitted':['-50','-30','+20']})

      // The omitted direction differs but the retained direction
      // still agrees with the whole roster.
      await check([row(1,-60,110,-10,105,0,1),paired],
        ['+2.5','+10','-5'],['+27.5','+10','+45'],different,
        {'All accepted':['-25','+2.5','+27.5'],'Both scans':['0','+10','+10'],'Omitted':['-50','-5','+45']})
      await gradeOnly()
    }
    assert.deepEqual(issues,[])
    console.log('PASS 4 widths, accepted-only comparison, b-wave reversal with positive peak, omitted-only control, grade-only pooling reversal')
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
