/* Real offline browser test. No network, local inputs or other services required. */
"use strict";
const {chromium}=require("playwright");
const {pathToFileURL}=require("url");
const path=require("path");
const fs=require("fs");
const assert=require("node:assert/strict");
const file=path.join(__dirname,"..","Validation.html");
const rows=fs.readFileSync(path.join(__dirname,"..","bridge","cost.csv"),"utf8")
 .trim().split(/\r?\n/).slice(1).map(s=>s.split(",")).filter(a=>Number(a[1])<=58);
const math=require("./math.js");
const eq=assert.deepEqual;
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined,
     args:["--disable-background-networking","--disable-gpu","--disable-sync"]});
 try{
   const ctx=await browser.newContext({offline:true,acceptDownloads:false});
   const errs=[], p=await ctx.newPage();
   p.on("pageerror",e=>errs.push(e.message));
   p.on("console",e=>{if(e.type()==="error")errs.push(e.text())});
   p.on("request",r=>{if(r.url()!==pathToFileURL(file).href)errs.push("Unexpected request")});
   p.setDefaultTimeout(8000);
   const text=async id=>(await p.locator("#"+id).innerText()).replace(/\s+/g," ");
   const count=async sel=>p.locator(sel).count();
   const act=async name=>p.locator('[data-page="'+name+'"]').click();
   const stats=async name=>p.locator("#"+name+" strong").allTextContents();
   await p.goto(pathToFileURL(file).href);
   eq(errs,[]);
   assert.equal(await count("#map td"),72);
   const scenarios=[[50,58,39],[55,65,51],[51,60,41]];
   for(const [i,[countWin,all,first]] of scenarios.entries()){
     await p.selectOption("#assume",String(i));
     eq(await stats("fullStats"),[String(countWin),String(all),first+"–"+all]);
     eq([await count("#map td.v1"),await count("#map td.v2"),await count("#map td.v0")],
        [first,all-first,72-all]);
     eq(await count("#deferred option"),all-first);
   }
   await p.selectOption("#assume","0");
   await p.locator("#demo summary").click();
   assert.match(await text("verdict"),/Keep M5 week 6/);
   eq(await count("#splits select"),2);
   await p.locator('[data-page="budget"]').focus();
   await p.keyboard.press("Enter");
   assert.equal(await p.locator("#retrieval").isVisible(),false);
   const limits=async()=>[await p.inputValue("#limit"),await p.getAttribute("#limit","min")];
   eq(await limits(),["24","14"]);
   eq(await stats("budgetStats"),["18","32","6"]);
   await p.locator("#limit").focus();await p.keyboard.press("Home");
   eq(await stats("budgetStats"),["8","42","6"]);
   await p.selectOption("#policy","unrestricted");
   await p.locator("#limit").focus();await p.keyboard.press("Home");
   eq(await stats("budgetStats"),["0","51","0"]);
   await p.selectOption("#policy","all_mice");
   eq(await limits(),["12","12"]);
   await p.selectOption("#policy","force_M4");
   await p.locator("#limit").focus();await p.keyboard.press("Home");
   eq(await stats("budgetStats"),["1","50","1"]);
   await p.keyboard.press("End");
   eq(await stats("budgetStats"),["50","0","6"]);
   // Compare each effective policy and budget against the independently replayed table.
   assert.equal(rows.length,208);
   const tested=await p.evaluate(data=>data.map(([policy,b])=>{
     const one=q=>document.getElementById(q);
     one("policy").value=policy;
     one("policy").dispatchEvent(new Event("change"));
     one("limit").value=b;
     one("limit").dispatchEvent(new Event("input"));
     const masks=Array.from(one("map").querySelectorAll("tbody tr"),tr=>
       Array.from(tr.querySelectorAll("td"),(td,i)=>td.classList.contains("v1")?i+1:0).filter(Boolean).join("|"));
     return [Array.from(one("budgetStats").querySelectorAll("strong"),n=>n.textContent),
       String(one("map").querySelectorAll("td.v1").length),masks,one("interpret").textContent];
   }),rows);
   rows.forEach((r,i)=>{
     const [stats,used,masks,msg]=tested[i];
     eq(stats,[r[4],r[3],r[8]]);
     eq(used,r[2]);
     eq(masks,r.slice(10));
     assert(msg.includes("covers "+r[9]+" of 7"));
     assert(msg.includes(Number(r[7])?"is included.":"is omitted."));
   });
   await act("grades");
   assert.match(await text("gradeResult"),/1 eye .*Yes\./);
   await p.selectOption("#case","1");
   assert.match(await text("gradeResult"),/0–2 eyes/);
   for(const v of [""," ","1.4","7","1e0","-1","00","<tag>"]){
     await p.fill("#s1",v);
     assert.equal(await count("#gradeResult [role=alert]"),1);
     assert.equal(await count("#gradeResult .answer"),0);
   }
   await p.fill("#s1","7");await p.selectOption("#cap","4");
   assert.equal(await count("#gradeResult .answer"),1);
   await p.selectOption("#threshold","2");
   await p.selectOption("#case","2");
   eq(await p.inputValue("#s0"),"1");
   await act("amplitudes");
   assert.match(await text("ampResult"),/\+8\.6%.*−30\.1%.*−21\.7%/);
   assert.equal(await count("#ampResult td.marked"),2);
   await p.selectOption("#example","1");
   eq(await p.locator("#ampResult .marked").allTextContents(),["◆ −20.0%","◆ −20.0%"]);
   await p.fill("#l1","80.000001");
   assert.equal(await count("#ampResult td.marked"),1);
   await p.selectOption("#pct","0");
   assert.equal(await count("#ampResult td.marked"),4);
   for(const v of ["","0","-2","0.5e1","1.0000001","1000001","NaN","Infinity","1,01"]){
     await p.fill("#l1",v);assert.equal(await count("#ampResult [role=alert]"),1);
     assert.equal(await count("#ampResult td"),0);
   }
   eq(math.display("1","1","1.0005","0.9995").map(r=>r[0]),["+0.1%","−0.1%"]);
   eq(math.display("999999.999999","1000000","999999.999998","999999.999999").map(r=>r[2]),
      ["↓ <0.05%","↑ <0.05%"]);
   eq(math.display("0.000001","1000000","1000000","0.000001").map(r=>r[0]),[">99,999%","↓ >99.9%"]);
   await p.selectOption("#example","0");
   for(const width of [320,480,710,768,1090]){
     await p.setViewportSize({width,height:825});
     for(const n of ["retrieval","budget","grades","amplitudes"]){
       await act(n);
       eq(await count("button[aria-pressed=true]"),1);
       assert(await p.locator("#"+n).isVisible());
       assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
     }
   }
   eq(errs,[]);
   console.log("PASS Offline decision page, three plans, "+rows.length+" budget schedules, keyboard, invalid inputs, exact decimals and five widths.");
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
