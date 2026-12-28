/* Optional offline test: node decision/test-conditional.cjs [path/to/Validation.html]
   Uses Playwright, optional CHROME_PATH and PYTHON. No generated fixture on disk. */
'use strict';
const {chromium} = require('playwright');
const {execFileSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const assert = require('node:assert/strict');

const file = path.resolve(process.argv[2] || path.join(__dirname,'..','Validation.html'));
const oracle = JSON.parse(execFileSync(process.env.PYTHON || (process.platform === 'win32'?'python':'python3'),
  ['-B','-S',path.join(__dirname,'conditional.py'),path.join(path.dirname(file),'components','projection.csv')],
  {encoding:'utf8',windowsHide:true}));

(async()=>{
  const b = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH || undefined,
    args:['--disable-background-networking','--disable-gpu','--disable-sync']});
  try {
    const c = await b.newContext({offline:true,acceptDownloads:false});
    const p = await c.newPage();
    const errors = [];
    p.on('pageerror',e=>errors.push(e.message));
    p.on('console',e=>{if(e.type()==='error') errors.push(e.text())});
    p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push('Unexpected request')});
    p.setDefaultTimeout(8000);
    await p.goto(pathToFileURL(file).href);
    assert.deepEqual(errors,[]);
    if (!await p.locator('#demo').evaluate(d=>d.open)) await p.locator('#demo summary').click();
    assert(await p.locator('#verdict').isVisible());
    const summary = [];
    for (const [mode, expected] of oracle.entries()) {
      await p.selectOption('#assume',String(mode));
      const result = await p.evaluate(({counts,roster,jobs})=>{
        const el = id=>document.getElementById(id);
        const compact = s=>s.replace(/\s/g,'');
        const same = (x,y,note)=>{
          if(JSON.stringify(x)!==JSON.stringify(y))throw new Error(note+' got '+JSON.stringify(x)+' expected '+JSON.stringify(y));
        };
        const [possible,active,first] = counts;
        same([...el('fullStats').querySelectorAll('strong')].map(s=>s.textContent),
             [String(possible),String(active),first+'–'+active],'Plan statistics');
        const observed={};
        for (const row of el('map').querySelectorAll('tbody tr')) {
          observed[row.querySelector('th').textContent]=[...row.querySelectorAll('td')].map(x=>['·','✓','?'].indexOf(x.textContent));
        }
        same(observed,roster,'Visit map');
        const week = el('deferred');
        same([...week.options].map(o=>o.value),jobs.map(([m,t])=>m+'/'+t),'Deferred choices');
        let known=0, missing=0, omitted=0, fields=0, toggles=0;
        const change = target=>target.dispatchEvent(new Event('change',{bubbles:true}));
        for(const [m,t,neighbors,labels,cases] of jobs) {
          const key = m+'/'+t;
          week.value=key;
          change(week);
          const selects=[...el('splits').querySelectorAll('select')];
          same(selects.map(s=>s.id),neighbors.map(j=>'w'+j),key+' neighbors');
          same(selects.map(s=>compact(s.labels[0].textContent)),neighbors.map(j=>'Week'+j+'·(V,S)'),key+' labels');
          same(selects.map(s=>s.value),neighbors.map(()=>''),key+' reset');
          fields+=selects.length;
          const indexes=selects.map((sel,i)=>{
            const names=[...sel.options].map(o=>compact(o.textContent));
            same([...names].sort(),[...labels[i]].sort(),key+' allowable splits');
            return labels[i].map(x=>names.indexOf(x));
          });
          function verify([choices,keep,flags]) {
            const reason=[];
            choices.forEach((k,i)=>{
              const sel=selects[i], j=neighbors[i];
              if(sel.selectedIndex!==indexes[i][k]) {
                sel.selectedIndex=indexes[i][k];
                change(sel);
              }
              if(flags[i]===1)reason.push('week '+j+' is unknown');
              if(flags[i]===2)reason.push('weeks '+Math.min(t,j)+'–'+Math.max(t,j)+' could qualify');
            });
            const reported=el('verdict').textContent;
            const phrase=(keep?'Keep ':'May omit ')+m+' week '+t;
            const value=keep?phrase+' because '+reason.join(' and ')+'.':phrase+'.';
            same(keep?reported:reported.slice(0,value.length),value,key+' splits '+choices);
          }
          const casesByKey=new Map(cases.map(c=>[c[0].join(','),c]));
          for (const row of cases) {
            verify(row);
            const [choices,keep]=row;
            if(choices.includes(0)) missing++;
            else {
              known++;
              // One change at a time. A working second handler must not hide a stale first one.
              for (const i of choices.keys()) {
                const test=[...choices];
                test[i]=0;
                verify(casesByKey.get(test.join(',')));
                verify(row);
                toggles++;
              }
            }
            if(!keep) omitted++;
          }
        }
        return [jobs.length,fields,known,missing,omitted,toggles];
      },expected);
      summary.push(result);
    }
    assert.deepEqual(errors,[]);
    const [jobs,fields,known,missing,omit,toggles] = summary.reduce((a,v)=>a.map((x,i)=>x+v[i]),[0,0,0,0,0,0]);
    assert.deepEqual([jobs,fields,known,missing,omit],[52,78,4332,681,382]);
    console.log('PASS 3 conditional modes, '+jobs+' deferred visits, '+fields+' neighbor menus, '+
      known+' fully specified and '+missing+' unknown combinations, '+omit+' may omit, '+toggles+' single-field reset checks');
  } finally {
    await b.close();
  }
})().catch(err=>{console.error(err);process.exitCode=1});
