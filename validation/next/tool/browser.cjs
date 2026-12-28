// Optional UI smoke and numerical checks. Requires Playwright and Chromium.
const {chromium}=require("playwright");
const {resolve,join}=require("node:path");
const {pathToFileURL}=require("node:url");
const assert=require("node:assert/strict");
const fs=require("node:fs");
(async()=>{
  const executablePath=process.env.OCT_CHROME||undefined;
  const browser=await chromium.launch({headless:true,executablePath,args:["--disable-background-networking","--disable-gpu"]});
  const file=pathToFileURL(resolve(process.argv[2]||join(__dirname,"../../../SameEye.html"))).href;
  const folder=process.argv[3];
  if(folder)fs.mkdirSync(folder,{recursive:true});
  const errors=[], requests=[];
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1260,height:1000}});
    page.setDefaultTimeout(3000);
    page.on("pageerror",e=>errors.push(e.message));
    page.on("console",e=>{if(e.type()==="error")errors.push(e.text())});
    page.on("request",r=>{if(r.url()!==file)requests.push(r.url())});
    await page.goto(file);
    assert.deepEqual(errors,[]);
    assert.equal(await page.getAttribute("body","data-ready"),"yes");
    const show=key=>page.locator('button[aria-controls="'+key+'"]').click();
    const choose=(id,v)=>page.locator("#"+id).selectOption(String(v));
    const see=async(id,re)=>assert.match(await page.innerText("#"+id),re,id);
    const slide=(id,n)=>page.locator("#"+id).evaluate((e,k)=>{
      e.value=k;e.dispatchEvent(new Event("input",{bubbles:true}));
    },n);
    const check=async name=>{
      const issues=await page.evaluate(()=>{
        const problems=[];
        if(document.documentElement.scrollWidth>innerWidth+1)problems.push("horizontal overflow");
        for(const el of document.querySelectorAll("section:not([hidden]) article,section:not([hidden]) td,section:not([hidden]) aside,section:not([hidden]) label,section:not([hidden]) th,nav,main,details:not([hidden])")){
          if(el.scrollWidth>el.clientWidth+2)problems.push(el.tagName+" "+el.textContent.trim().slice(0,60));
        }
        return problems;
      });
      assert.deepEqual(issues,[],name);
    };
    for(const width of [1260,760,540,360,320]){
      await page.setViewportSize({width,height:1000});
      for(const key of ["selection","detection","spatial","repeat","light","pilot"]){
        await show(key);
        assert.equal(await page.locator("main section:visible").count(),1);
        await check(width+" "+key);
        if(folder && [1260,360].includes(width)){
          await page.screenshot({path:join(folder,width+"-"+key+".png"),fullPage:true});
        }
        if(key==="light"){
          await choose("pig","local");await check(width+" local");await choose("pig","B416");
        }
      }
    }
    await page.setViewportSize({width:1260,height:1000});
    await show("selection");
    await see("omitted",/At least 2/);await see("strength",/52\.84.*2\.84/);
    await choose("margin",50);await see("omitted",/At least 1/);
    await choose("pixels",3);await see("omitted",/No positive/);
    await choose("margin",0);await see("omitted",/At least 1/);
    await choose("series","Vit_D-15");await see("omitted",/No positive/);
    await slide("gap",200);await see("gapval",/200/);
    await show("detection");
    await see("need",/15\.50/);await see("missed",/93\.5.*7\.75/);
    await slide("field",3.25);await slide("detect",4.75);await see("missed",/1\.0040/);
    await slide("field",2);await see("need",/7\.75/);
    await slide("detect",8);await see("missed",/allow unchanged/);
    await choose("eau","EAU1");await see("eauNote",/consolidation/);
    await show("spatial");
    await see("spatialHeadline",/Opposite/);await see("scanTable",/\+20/);await see("scanTable",/−19/);
    await choose("layout","spaced");await see("scanTable",/376/);
    await show("repeat");await see("newFlags",/4–7/);
    await choose("loss",0);await see("newFlags",/^0 /);
    await show("light");
    await see("ranges",/0\.459 to 0\.957/);await see("qStatus",/required/);
    await choose("gain","1.15");await see("qStatus",/Unchanged/);
    await choose("pig","B433");await choose("gain","Infinity");await choose("slope",2);
    await slide("error",5);await see("ranges",/ or /);
    assert.equal(await page.locator(".segment").count(),2);
    await choose("pig","local");
    const inputs=page.locator("#amplitudes input");
    assert.equal(await inputs.count(),16);
    await inputs.first().fill("");await see("qStatus",/Check/);
    await inputs.first().fill("-5");await see("qStatus",/Check/);
    for(const box of await inputs.all())await box.fill("100");
    await slide("error",0);await see("qStatus",/Unchanged/);
    await choose("pig","B416");assert.equal(await inputs.count(),0);
    await show("pilot");await see("caseLabel",/Fictional/i);await see("added",/^1 /);
    for(const k of ["blank","example"]){
      const p=page.waitForEvent("download");
      await page.locator("#"+k).click();
      const download=await p;
      const file=await download.path();
      assert.equal(fs.readFileSync(file,"ascii").replace(/\r\n/g,"\n"),fs.readFileSync(join(__dirname,"../pilot/",k==="blank"?"blank.csv":"synthetic.csv"),"ascii").replace(/\r\n/g,"\n"));
    }
    await choose("mode","local");await see("added",/No local/);await check("pilot file dialog");
    const csv=fs.readFileSync(join(__dirname,"../pilot/synthetic.csv"),"ascii").replace(/\r\n/g,"\n");
    const load=async text=>{
      await page.locator("#csv").setInputFiles({name:"coded.csv",mimeType:"text/csv",buffer:Buffer.from(text)});
      await see("added",/No local/);await page.locator("#run").click();
      await page.waitForFunction(()=>!document.getElementById("run").disabled);
    };
    await load(csv);await see("reviewError",/Check/);
    const example=csv.replaceAll(",21,",",35,").replaceAll(",14,",",21,");
    await load(example);await see("caseLabel",/Fictional/i);await see("added",/^1 /);
    await load(example.replaceAll("FICTION_ONLY,","SYNTHETIC_CASE,"));
    await see("caseLabel",/Local/i);await see("added",/^1 /);
    for(const key of ["FAKE1","SYNTHETIC_CASE","EX01","undefined"])assert(!(await page.locator("body").innerText()).includes(key));
    await page.locator("#coverage summary").click();
    await see("detailsReport",/Readers disagree/);
    await page.setViewportSize({width:320,height:740});await check("pilot local 320 px");
    await page.locator("#early").fill("19");await see("added",/No local/);
    await load("\ufeff"+example);await see("reviewError",/ASCII/);
    await page.locator("#clear").click();
    assert.equal(await page.locator("#csv").inputValue(),"");
    await choose("mode","fiction");await see("added",/^1 /);
    assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
    assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
    console.log("PASS offline interactions, disconnected ranges, invalid values, 35 layouts and local file checks, no requests or stored values");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
