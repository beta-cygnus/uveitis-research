/* Optional, offline acceptance checks. Run with Playwright and a local Chromium. */
const {chromium} = require("playwright");
const {pathToFileURL} = require("url");
const path = require("path");
const assert = require("node:assert/strict");

const file = process.argv[2] || path.join(__dirname, "..", "Explore.html");
const snapshots = process.env.REPORT_SCREENSHOTS;
const textAt = async (p,key) => (await p.locator("#"+key).innerText()).replace(/\s+/g," ");
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined,
   args:["--disable-background-networking","--disable-gpu","--disable-sync"]});
 try{
  const context=await b.newContext({offline:true,acceptDownloads:false});
  const errs=[];
  const p=await context.newPage();
  p.on("pageerror",e=>errs.push(e.message));
  p.on("console",e=>{if(e.type()==="error")errs.push(e.text())});
  p.on("request",r=>{if(!r.url().startsWith("file:"))errs.push("Unexpected request")});
  p.setDefaultTimeout(8000);
  const nav=async v=>p.locator('[data-view="'+v+'"]').click();
  const snap=async name=>{if(snapshots)await p.screenshot({path:path.join(snapshots,name+".png"),fullPage:true})};
  await p.goto(pathToFileURL(path.resolve(file)).href);
  assert.deepEqual(errs,[]);
  assert.match(await textAt(p,"best"),/^7 of 7/);
  assert.match(await textAt(p,"means"),/0\.27 \/ 7/);
  assert.match(await textAt(p,"means"),/0\.91 \/ 7/);
  await p.locator("#budget").focus();
  await p.keyboard.press("Home");
  assert.match(await textAt(p,"best"),/^0 of 7/);
  await p.keyboard.press("End");
  assert.match(await textAt(p,"best"),/^7 of 7/);
  await p.keyboard.press("ArrowLeft");await p.keyboard.press("ArrowLeft");await p.keyboard.press("ArrowLeft");
  for(const q of ["balanced","aligned","uniform","together"])await p.selectOption("#law",q);
  await nav("match");
  assert.match(await textAt(p,"matchOutput"),/Initial 2\/5 1\/7 \+25\.71 M1 exchanged 1\/5 2\/7 −8\.57/);
  assert.match(await textAt(p,"matchOutput"),/direction reverses/);
  await p.locator("#match summary").click();
  assert.match(await textAt(p,"matchGrades"),/M1 B 4→3 2→3 2→2/);
  await p.locator("#match summary").click();
  await p.selectOption("#matchWeek","0");
  assert.match(await textAt(p,"matchOutput"),/\+1\.17 M1 exchanged 8\/37 23\/95 −2\.59/);
  await p.selectOption("#matchWeek","1");
  assert.match(await textAt(p,"matchOutput"),/Unavailable.*group is empty/);
  await p.selectOption("#matchWeek","7");
  await p.selectOption("#matchMouse","4");
  assert.match(await textAt(p,"matchOutput"),/−12\.50 M4 exchanged 1\/4 3\/8 −12\.50/);
  await p.selectOption("#matchMouse","1");await p.selectOption("#matchWeek","11");
  await nav("thick");
  assert.match(await textAt(p,"bound"),/^3 of 10/);
  await p.selectOption("#loss","50");
  await p.selectOption("#fund","text");
  assert.match(await textAt(p,"bound"),/^1 of 10/);
  await p.selectOption("#px","3");
  assert.match(await textAt(p,"bound"),/^0 of 10/);
  await p.selectOption("#fund","none");await p.selectOption("#loss","0");await p.selectOption("#px","2");
  await nav("light");
  assert.match(await textAt(p,"lightResult"),/36\.7%/);
  await p.selectOption("#err","5");
  assert.match(await textAt(p,"lightResult"),/25\.0%–46\.0%/);
  await p.selectOption("#err","0");
  await nav("region");
  assert.match(await textAt(p,"maxHidden"),/74\.3%/);
  await p.selectOption("#share","10");
  await p.selectOption("#noise","0");
  assert.match(await textAt(p,"maxHidden"),/100\.0%/);
  assert.match(await textAt(p,"reverse"),/90\.0% to 100\.0%/);
  await p.selectOption("#share","25");await p.selectOption("#noise","5");
  await nav("audit");
  assert.match(await textAt(p,"answer"),/Still elevated 1 \/ 1/);
  await p.selectOption("#fixture","intervals");
  assert.match(await textAt(p,"answer"),/Across all V falls 6 4 2–4/);
  await p.selectOption("#fixture","archive");
  assert.match(await textAt(p,"answer"),/Both changes and ERG fell 2 \/ 1/);
  await p.selectOption("#fixture","missing");
  assert.match(await textAt(p,"answer"),/Every measured V fall 5 1–2/);
  assert.match(await textAt(p,"answer"),/With measured ERG fall 2 1/);
  await p.selectOption("#fixture","archive");
  assert.match(await textAt(p,"selectedWindow"),/Meets cutoff 2 \/ 2 1 \/ 1/);
  await p.selectOption("#visitPair","1");
  assert.match(await textAt(p,"selectedWindow"),/Below cutoff 2 \/ 2 1 \/ 1/);
  await p.selectOption("#visitView","improved");
  assert.match(await textAt(p,"selectedWindow"),/A comparison group is empty/);
  await p.selectOption("#fixture","own");
  assert.equal(await p.inputValue("#schedule"),"");
  const header="animal,eye,visit,vitreous,structure,visibility,reason,erg,erg_quality";
  const csv=header+"\nSYNTH_TEST,L,0,2,1,clear,none,100,good\nSYNTH_TEST,L,7,1,2,clear,none,80,good\nSYNTH_TEST,L,14,0,3,clear,none,80,good\n";
  const upload=async bytes=>{
    await p.setInputFiles("#csv",{name:"Example.csv",mimeType:"text/csv",buffer:Buffer.from(bytes)});
    await p.click("#compute");
    await p.waitForFunction(()=>!document.getElementById("msg").textContent.startsWith("Checking"));
  };
  await upload(csv);
  assert.match(await textAt(p,"error"),/scheduled visit labels/);
  await p.fill("#schedule","0,7,14");
  for(const valid of [csv,csv.replaceAll("\n","\r\n")]){
   await upload(valid);
   assert.match(await textAt(p,"answer"),/Still elevated with initial ERG fall 1 \/ 1/);
   assert.doesNotMatch(await textAt(p,"answer"),/SYNTH_TEST/);
  }
  await p.fill("#ed","1000");
  await p.click("#compute");
  await p.waitForSelector("#error");
  await p.fill("#ed","21");
  assert.doesNotMatch(await textAt(p,"answer"),/Still elevated/);
  await p.click("#compute");
  await p.waitForFunction(()=>document.getElementById("msg").textContent.startsWith("Checked"));
  assert.match(await textAt(p,"answer"),/Still elevated with initial ERG fall 0 \/ 0/);
  for(const bad of ["\uFEFF"+csv,csv+"\0",csv+"\n",csv.replace("2,1,clear","2,5,clear"),
      csv.replace("L,14","L,7"),Buffer.alloc(5000001,65)]){
    await upload(bad);
    assert.equal(await p.isVisible("#error"),true);
    assert.doesNotMatch(await textAt(p,"answer"),/SYNTH_TEST|Still elevated|records prepared/);
  }
  await p.click("#clear");
  assert.equal(await p.inputValue("#csv"),"");
  assert.equal(await p.isVisible("#error"),false);
  await p.selectOption("#fixture","intervals");
  await p.selectOption("#fixture","persistence");
  for(const w of [1440,1024,768,390,320]){
   await p.setViewportSize({width:w,height:940});
   for(const v of ["vis","match","thick","light","region","audit","guide"]){
    await nav(v);
    const overflow=await p.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]);
    assert.ok(overflow[0]<=overflow[1]+1,v+" "+overflow);
    if([1024,390].includes(w))await snap(v+w);
   }
  }
  assert.deepEqual(errs,[]);
  await p.close();
  console.log("PASS 7 views at 5 widths, offline controls, 4 fictional examples, local LF/CRLF input, byte checks, label 5, stale result clearing, no outside requests.");
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
