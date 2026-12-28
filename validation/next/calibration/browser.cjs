// Optional Playwright regression check. Pass a project or kit directory, or run in this source tree.
const {chromium}=require('playwright');
const {readFileSync}=require('fs');
const {resolve,join}=require("path");
const {pathToFileURL}=require("url");
const assert=require('assert/strict');
(async()=>{
const root=resolve(process.argv[2] || join(__dirname,"../../.."));

const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:["--disable-background-networking","--disable-gpu"]});
try {
 const p=await browser.newPage({offline:true,viewport:{width:1180,height:870}});
 const errors=[];
 p.on("pageerror",e=>errors.push(String(e)));
 p.on("console",msg=>{if(msg.type()==="error")errors.push(msg.text())});
 p.on("request",r=>{if(!r.url().startsWith('file:')&&!r.url().startsWith("blob:"))errors.push(r.url())});
 await p.goto(pathToFileURL(join(root,'Calibration.html')).href);
 p.setDefaultTimeout(5000);
 const txt=s=>p.locator(s).innerText();
 const value=s=>p.locator(s).inputValue();
 const select=(id,v)=>p.selectOption(id,String(v));
 const noErrors=()=>assert.deepEqual(errors,[]);
 noErrors();
 assert.match(await txt("#extra"),/0.624/);
 assert.match(await txt("#thresholds"),/0 µV.*25 µV/);
 assert.equal(await p.locator("#grid .flag").count(),24);
 let layouts=0;
 for (const width of [1180,960,881,880,768,651,650,540,420,375,340,320]) {
  await p.setViewportSize({width,height:870});
  for(const tab of ["Chart","Paired","Input","Local"]){
   await p.click('#go'+tab);
   assert.equal(await p.locator("main>section:visible").count(),1);
   const check=await p.evaluate(()=>[document.documentElement.scrollWidth-window.innerWidth,
     [...document.querySelectorAll("article,section,figure,main,fieldset,table,td,th,nav,button,select,details,pre,aside,.result,.rail,.block,output,.inputs,label,p,h1,h2,h3")].filter(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+2&&x.getBoundingClientRect().width>0).map(x=>[x.nodeName,x.id||x.innerText.slice(0,20),x.scrollWidth-x.clientWidth])]);
   if(check[0]>1||check[1].length) errors.push({width,tab,check});
   layouts++;
  }
 }
 noErrors();
 await p.setViewportSize({width:1080,height:860});
 await p.click('#goChart');
 await select('#radius','2');
 assert.equal(await value('#gridPx'),'2');
 assert.match(await txt('#extra'),/7.677/);
 assert.match(await txt('#thresholds'),/5 µV.*40 µV/);
 const gridChecks=await p.evaluate(()=>{
  let checked=0;
  for(const [key,mins] of Object.entries(DATA.grid)) {
   const [display,pix,pol,order,cap]=key.split('/');
   for(const [id,v] of Object.entries({series:display,gridPx:pix,sign:pol,order,cap}))
     document.getElementById(id).value=v;
   document.getElementById('gridPx').dispatchEvent(new Event('change'));
   const flags=[...document.querySelectorAll('#grid .flag')];
   for (let i=0;i<flags.length;i++) {
    const u=DATA.us[Math.floor(i/12)*6+i%6],minimum=mins[Math.floor(i/6)%2];
    if(flags[i].classList.contains('ok')!==(minimum!==null&&u>=minimum)) throw Error(key);
    checked++;
   }
  }
  return checked;
 });
 assert.equal(gridChecks,5376);
 await p.click('#goPaired');
 assert.equal(await p.locator("#pigRows tr").count(),11);
 assert.match(await txt("#pigSummary"),/9 of 11.*alone 6.*shift 3.*limit 1.*gain 1/);
 await p.locator("#tolerance").fill("0");
 assert.match(await txt("#pigSummary"),/0 of 11.*gain 11/);
 await p.locator("#tolerance").fill("20");
 await p.uncheck('input[value="3"]');
 assert.match(await txt('#pigRows'),/2.574/);
 await p.check('input[value="3"]');
 await p.uncheck('input[value="5"]');
 assert.match(await txt('#pigRows'),/381.854/);
 for (let i=3;i<7;i++) await p.uncheck('input[value="'+i+'"]');
 assert.equal(await p.isVisible("#pairs"),false);
 await p.click('#restore');
 assert.match(await txt("#pigSummary"),/9 of 11/);
 await p.click("#goInput");
 assert.equal(await txt("#dimRange"),"0.459–0.957×");
 assert.equal(await txt("#wideRange"),"0.388–2.614×");
 await select("#steep","0.5");
 assert.equal(await txt("#dimRange"),"0.633–0.915×");
 assert.equal(await txt("#wideRange"),"0.451–2.050×");
 for (const [e,expected] of [[0,"000000"],[5,"022222"],[10,"235667"],[20,"88881010"]]) {
  await select("#allowance",e);
  assert.equal((await p.locator("#fits tr:nth-child(2) td").allTextContents()).join(""),expected);
 }
 await p.click('#goLocal');
 assert.deepEqual(await p.locator('#localRows tr td:nth-child(2)').allTextContents(),["4","1","1","1","1"]);
 await p.click("#useCycle");
 assert.match(await txt("#together"),/no single baseline fits/);
 assert.equal(await p.isVisible("#cycleExplain"),true);
 await p.fill("#eLocal","50"); await p.click("#compute");
 assert.match(await txt("#together"),/fits across all/);
 assert.equal(await p.isVisible("#cycleExplain"),false);
 await p.click("#useDemo");
 const files={};
 for(const [button,expected] of [['saveDemo','fictional.csv'],['saveBlank','blank.csv'],['saveCycle','fictional_cycle.csv']]) {
  const [d] = await Promise.all([p.waitForEvent("download"),p.click("#"+button)]);
  assert.equal(d.suggestedFilename(),expected);
  const raw=readFileSync(await d.path(),'utf8');
  const expectedPath=join(root,'validation/next/calibration/records',expected);
  if (require("fs").existsSync(expectedPath))assert.equal(raw,readFileSync(expectedPath,'utf8').replaceAll('\r\n','\n'));
  files[expected]=raw;
  await d.delete();
 }
 const fake=files["fictional.csv"].replaceAll("DEMO_","STUDY_X");
 const loadFile=async data=>{
  await p.setInputFiles("#csv",{name:"coded.csv",mimeType:"text/csv",buffer:Buffer.from(data)});
  assert.equal(await p.isVisible("#report"),false);
  assert.equal(await value("#uLocal"),"");
  await p.fill("#uLocal","5");await p.fill("#eLocal","0");await p.click("#compute");
  await p.locator("#alert:visible, #report:visible").first().waitFor();
 };
 await loadFile(fake);
 assert.match(await txt("#localSummary"),/Local file/);
 assert(!((await txt("body")).includes("STUDY_X")));
 await p.fill("#uLocal","7");
 assert.equal(await p.isVisible("#report"),false);
 await p.click("#compute");await p.locator("#report").waitFor();
 assert.deepEqual(await p.locator('#localRows tr td:nth-child(2)').allTextContents(),["4","1","2","0","1"]);
 for (const s of ["\ufeff"+fake,fake.replace("yes","no"),fake.replace("STUDY_XA","<b>"),fake+fake.split("\n")[1],fake.slice(0,-40),"a".repeat(200001)]) {
  await loadFile(s);
  assert.equal(await p.isVisible("#report"),false);
  assert.equal(await p.isVisible("#alert"),true);
  assert(!((await txt("body")).includes("STUDY_X")));
 }
 await loadFile(files["fictional_cycle.csv"]);
 await p.fill("#eLocal","10");await p.fill("#uLocal","10");await p.click("#compute");
 await p.locator("#report").waitFor();
 assert.match(await txt("#together"),/no single baseline fits/);
 const large = [files["blank.csv"].trimEnd()];
 for (let eye=1;eye<=32;eye++) for (let v=0;v<4;v++) for (let step=1;step<=16;step++)
   large.push("DEMO_F"+eye+",L,"+v+","+step+","+(50+step+eye)+".532842,"+(130+step*2+eye)+".493248,yes");
 await p.setInputFiles("#csv",{name:"fictional.csv",mimeType:"text/csv",buffer:Buffer.from(large.join("\n"))});
 await p.fill("#uLocal","5.938492");await p.fill("#eLocal","10.324341");
 await p.evaluate(()=>document.getElementById("compute").click());
 await p.locator("#progress").waitFor({state:"visible"});
 await p.click("#clear");
 assert.equal(await p.isVisible("#progress"),false);
 assert.equal(await p.isVisible("#report"),false);
 assert.equal(await p.isVisible("#alert"),false);
 assert.equal(await value("#csv"),"");
 await p.click("#useDemo");
 assert.match(await txt("#localSummary"),/Fictional/);
 assert.deepEqual(await p.evaluate(()=>[localStorage.length,sessionStorage.length]),[0,0]);
 noErrors();
 console.log("PASS",layouts,"layouts,",gridChecks,"display flags, step removal, local templates, load, valid + invalid CSV, joint result, 2048-row cancellation, no online requests/storage or errors");
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
