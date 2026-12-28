/* Offline browser replay on invented animal data. No remote data or app state required. */
"use strict";
const {chromium}=require("playwright");
const {pathToFileURL}=require("url"), path=require("path"), fs=require("fs");
const assert=require("node:assert/strict");
const html=process.argv[2]||path.join(__dirname,"..","Validation.html");
const fixture=path.join(__dirname,"..","window","fictional");
const keys=["roster","scores","views","erg"];
const samples=Object.fromEntries(keys.map(k=>[k,fs.readFileSync(path.join(fixture,k+".csv"),"utf8")]));
const asFile=(k,s)=>({name:"canary-"+k+".csv",mimeType:"text/csv",buffer:Buffer.from(s,"utf8")});
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined,
      args:["--disable-background-networking","--disable-gpu","--disable-sync"]});
  try{
    const ctx=await browser.newContext({offline:true,acceptDownloads:false});
    const p=await ctx.newPage();
    const errors=[];
    p.on("pageerror",e=>errors.push(e.message));
    p.on("console",e=>{if(e.type()==="error")errors.push(e.text())});
    p.on("request",r=>{if(!r.url().startsWith("file:"))errors.push("Nonlocal request")});
    p.setDefaultTimeout(8000);
    const report=()=>p.locator("#cohortOutput");
    const run=()=>p.locator("#runReview").click();
    const text=async()=>(await report().innerText()).replace(/\s+/g," ");
    const first=async()=>p.locator("#studyResults tbody td").allTextContents();
    const file=(k,s=samples[k])=>p.setInputFiles("#read-"+k,asFile(k,s));
    const populate=async()=>{
      await p.fill("#before","7");await p.fill("#after","14");await p.fill("#ampCode","DARK_B");
      for(const k of keys)await file(k);
    };
    const expected=["9","6","6","4","5","4","4","3","3","3","1","1","1","1"];
    const success=async()=>{
      await p.waitForSelector("#studyResults");
      assert.deepEqual(await first(),expected);
      assert.match(await text(),/−2\/9 to 11\/18.*−17\/40 to 3\/4/);
      assert.doesNotMatch(await text(),/canary|DEMO|S1R7|DARK_B|T1R7/);
    };
    const rejected=async()=>{
      await p.waitForSelector("#cohortOutput [role=alert]");
      assert.doesNotMatch(await text(),/canary|Unchanged four|T1R7|DEMO/i);
      assert.deepEqual(await first(),[]);
    };
    await p.goto(pathToFileURL(path.resolve(html)).href);
    await p.click('[data-page="cohort"]');
    await success();
    assert.match(await text(),/FICTIONAL EXAMPLE/);
    const byField=()=>p.locator('[aria-label="Visibility and structural grades"] tbody td').allTextContents();
    const quality=()=>p.locator('[aria-label="Recordability and technical quality"] tbody td').allTextContents();
    assert.deepEqual(await byField(),["6","5 / 6","1","1 / 1","0","—"]);
    await p.locator("#cohortOutput details").first().locator("summary").click();
    await p.selectOption("#coverageGroup","fundus unknown");
    assert.deepEqual(await byField(),["0","—","0","—","1","—"]);
    await p.selectOption("#coverageGroup","without_structure stable");
    assert.deepEqual(await byField(),["4","2 / 4","0","—","0","—"]);
    assert.deepEqual((await quality()).slice(-2),["1","2"]);
    await p.selectOption("#minS","2");
    assert.deepEqual((await first()).slice(4),Array(10).fill("0"));
    await p.fill("#minE","0");
    await rejected();
    await p.selectOption("#source","local");
    assert.equal(await text(),"");
    await run();await rejected();
    await populate();await run();await success();
    assert.match(await text(),/LOCAL RECORDS/);
    // NONE may omit recordings without dropping the existing image review.
    await p.fill("#ampCode","NONE");
    assert.equal(await text(),"");
    await run();await rejected();
    assert.match(await text(),/NONE is only for archives without ERG rows/);
    await file("erg",samples.erg.replaceAll("DARK_B","NONE"));
    await run();await rejected();
    for(const header of [null,samples.erg.split(/\r?\n/)[0],samples.erg.split(/\r?\n/)[0]+",recordability"]){
      if(header===null)await p.setInputFiles("#read-erg",[]);
      else await file("erg",header+"\n");
      await run();await p.waitForSelector("#studyResults");
      assert.deepEqual(await first(),expected.slice(0,-4).concat(["0","0","0","0"]));
    }
    await p.fill("#ampCode","DARK_B");await file("erg");await run();await success();
    for(const width of [320,390,768,1280]){
      await p.setViewportSize({width,height:800});
      await p.locator("#cohortOutput details").evaluateAll(items=>items.forEach(d=>d.open=true));
      assert.match(await text(),/Image keys differ.*Readers disagree.*Poor recording/);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
    const added=samples.erg.trimEnd().split(/\r?\n/).map((line,i)=>line+(i?",measured":",recordability")).join("\n");
    await file("erg",added.replace("T1R14,DARK_B,80,good,measured","T1R14,DARK_B,,good,nonrecordable"));
    await run();await p.waitForSelector("#studyResults");
    assert.deepEqual((await quality()).slice(6,8),["0","1"]);
    const excluded=label=>p.locator('[aria-label="Function assessment"] tr').filter({hasText:label}).locator("td").textContent();
    assert.equal(await excluded("Non-recordable response"),"1");
    await file("erg",added.replace("T1R14,DARK_B,80,good,measured","T1R14,DARK_B,,unknown,unavailable"));
    await run();await p.waitForSelector("#studyResults");
    assert.equal(await excluded("Quality unknown"),"1");
    assert.equal(await excluded("Non-recordable response"),"0");
    assert.deepEqual((await quality()).slice(14,16),["0","1"]);
    assert.deepEqual((await first()).slice(-4),["0","0","0","0"]);
    await file("erg",added.replace("80,good,measured","0,good,nonrecordable"));
    await run();await rejected();
    await file("erg");
    await p.fill("#minE","21");
    assert.equal(await text(),"");
    await run();await p.waitForSelector("#studyResults");
    assert.deepEqual((await first()).slice(-4),["1","1","0","0"]);
    await p.fill("#minE","20");
    for(const bad of ["\ufeff"+samples.roster,samples.roster+"DEMO,M1,R\n",
      samples.roster.replace("M1","<canary>"),"X".repeat(6000001)]){
      await file("roster",bad);await run();await rejected();
    }
    await file("roster");
    await file("erg",samples.erg.replace("T1R14","T1R7"));await run();await rejected();
    await file("erg");await run();await success();
    await p.setInputFiles("#read-views",[]);
    assert.equal(await text(),"");
    await run();await p.waitForSelector("#studyResults");
    assert.deepEqual((await first()).slice(2),Array(12).fill("0"));
    await file("views");await run();await success();
    await p.click("#forget");
    assert.equal(await text(),"");
    for(const k of keys)assert.equal(await p.inputValue("#read-"+k),"");
    // A delayed file read must not restore results after clearing local data.
    await populate();
    await p.evaluate(()=>{
      const initial=File.prototype.arrayBuffer;
      File.prototype.arrayBuffer=function(){
        File.prototype.arrayBuffer=initial;
        return new Promise(resolve=>{window.completeRead=()=>resolve(initial.call(this));});
      };
      document.getElementById("runReview").click();
      document.getElementById("forget").click();
      window.completeRead();
    });
    await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));
    assert.equal(await text(),"");
    await populate();await run();await success();
    await p.click('[data-page="retrieval"]');await p.click('[data-page="cohort"]');
    assert.equal(await text(),"");
    for(const k of keys)assert.equal(await p.inputValue("#read-"+k),"");
    await p.selectOption("#source","sample");await success();
    assert.deepEqual(errors,[]);
    console.log("PASS Offline one-window display and local fictional input, incomplete records, duplicates, format, size, clearing, interrupted read and 4 widths.");
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
