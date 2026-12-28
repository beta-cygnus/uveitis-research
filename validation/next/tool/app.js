"use strict";
(()=>{
 const el=id=>document.getElementById(id), value=id=>el(id).value;
 const say=(id,msg)=>{el(id).textContent=msg};
 const format=(a,b)=>a===b?String(a):a+"–"+b;
 const round=(x,n=2)=>Number(x).toFixed(n);
 const sum=a=>a.reduce((v,x)=>v+x,0);
 const signed=n=>n>0?"+"+n:String(n).replace("-","−");
 function metric(id,main,unit=""){
   const more=document.createElement("small");
   more.textContent=unit?" "+unit:"";
   el(id).replaceChildren(document.createTextNode(main),more);
 }
 function cells(title,lo,hi,n=10){
   let html='<div class="bar"><div class="label"><span>'+title+'</span><b>'+format(lo,hi)+' / '+n+'</b></div><div class="cells" aria-hidden="true">';
   for(let i=0;i<n;i++) html+='<i class="'+(i<lo?'solid':i<hi?'possible':'neutral')+'"></i>';
   return html+'</div></div>';
 }
 function meter(title,x,n){
   return '<div class="bar"><div class="label"><span>'+title+'</span><b>'+Number(x.toFixed(2))+'</b></div><div class="meter"><i style="width:'+Math.min(100,100*x/n)+'%"></i></div></div>';
 }
 function fill(id,values){
   for(const [label,key] of values) el(id).add(new Option(label,key));
 }
 function on(ids,fn){for(const id of ids.split(" "))el(id).addEventListener("input",fn)}
 function shayan(){
   const g=+value('gap');
   const r=omission(DATA.omissions,value('series'),+value('pixels'),+value('band'),value('weeks'),+value('margin'),g);
   metric("omitted",r.omitted[0]?"At least "+r.omitted[0]:"No positive minimum","of 10 eyes");
   el("bars").innerHTML=cells("In the thickness band",...r.inBand)+cells("Meet the electrical rule",...r.persistent)+cells("Meet both conditions",...r.omitted);
   say("lost","With one unreliable eye link the lower bound is "+r.oneLost+". Rows show counts only. The blocks are not eye identifiers.");
   say("gapval",g+" µV");
   say("strength",r.strength>0?
    "Across the chosen weeks, at least one in-band eye has a plotted loss of at least "+round(r.strength)+" µV at each visit. "+(r.guaranteedOwn>0?"Under this gap limit, at least "+round(r.guaranteedOwn)+" µV remains below its own baseline.":"This gap limit gives no positive own-eye guarantee.")+" This calculation is independent of the chosen loss cutoff.":
    "No strictly positive loss is guaranteed for an in-band eye across these weeks, even before allowing a difference between starting values.");
 }
 function detection(){
   const d=+value('detect'),f=+value('field'), rows=DATA.obs.filter(r=>r.animal===value("eau")).sort((a,b)=>a.day-b.day);
   const a=+rows[0].oct_vitreous,b=+rows[1].oct_vitreous,q=b/a/f,max=a*f*d,scale=Math.max(b,max);
   say("fieldval",round(f)+"×");say("detval",round(d)+"×");
   metric("need",round(q)+"×","later / earlier at the field limit");
   el("eauBars").innerHTML=meter("Earlier mean",a,scale)+meter("Later mean",b,scale)+meter("Stable-burden ceiling",max,scale);
   say("missed",(q>1?"The minimum initially undetected share is approximately "+round(100*(1-1/q),1)+"% at the first visit if burden stayed fixed. ":"The field limit alone allows this rise. ")+(max<b?"At the chosen limits, burden must exceed its earlier level if the model holds. The minimum ratio is approximately "+round(b/max,b/max<1.05?4:2)+"×.":"The limits allow unchanged burden. This is a possibility, not evidence that burden was stable."));
   say("eauNote",rows[1].consolidation==="present"?"The later scan carries a consolidation warning. The counts may not be comparable.":"This is the only numeric pair without a consolidation flag. Unrestricted variation in the sampled field could explain the entire rise.");
 }
 function positions(){
   const r=spatial(DATA.counts,value('eye'),value('layout'));
   const a=sum(r.before),b=sum(r.after),diff=b-a,other=r.otherAfter-r.otherBefore;
   metric("spatialHeadline",r.opposite?"Opposite directions":diff===0||other===0?"At least one tie":"Same direction");
   function row(k,x,y,cls=""){
    return '<tr class="'+cls+'"><th scope="row">'+k+'</th><td>'+x+'</td><td>'+y+'</td><td>'+signed(y-x)+'</td></tr>';
   }
   el("scanTable").innerHTML='<table><thead><tr><th>Position</th><th>Day 0</th><th>Day '+r.day+'</th><th>Change</th></tr></thead><tbody>'+
     r.indices.map((k,i)=>row(k,r.before[i],r.after[i])).join("")+row("Three total",a,b,"sum")+row("Other 18 total",r.otherBefore,r.otherAfter,"sum")+'</tbody></table>';
   say("scanNote",(diff===0?"The three-position sum does not change.":r.keeps?"The three-position direction persists after deleting any one matched index.":"Removing a matched index can erase or reverse the three-position change.")+" "+r.flagged+" of 21 positions fail the trace screen at one or both visits.");
 }
 function repeats(){
   const get=d=>DATA.flags.find(r=>+r.loss_pct===d), r=get(+value("loss")), orig=get(0);
   metric("newFlags",format(+r.new_lo,+r.new_hi),"of 25 eyes");
   el("ratBars").innerHTML=cells("Already flagged",+orig.flag_lo,+orig.flag_hi,25)+cells("All flags after reduction",+r.flag_lo,+r.flag_hi,25)+cells("Newly flagged",+r.new_lo,+r.new_hi,25);
   say("ratText","At the plotted centers, "+orig.flag_center+" eyes already qualify. "+r.new_center+" additional eyes qualify under the selected reduction. The ranges allow the markers to move within the chart reading limits.");
 }
 function table(){
   const local=value("pig")==="local", id=local?"B416":value("pig");
   el("amplitudes").classList.toggle("edit",local);
   const cols=["Earlier a","Earlier b","Later a","Later b"];
   const body=DATA.profiles[id].map((row,i)=>{
     const level=[0.1,0.3,1,3][i];
     return '<tr><th scope="row">'+level+'</th>'+row.map((x,j)=>'<td data-label="'+cols[j]+'">'+(local?
      '<input type="number" inputmode="decimal" autocomplete="off" step="any" min="0" value="'+round(x)+'" aria-label="Step '+level+', '+cols[j]+' in microvolts">':round(x))+'</td>').join("")+'</tr>';
   }).join("");
   el("amplitudes").innerHTML='<table><thead><tr><th>Step</th>'+cols.map(s=>'<th>'+s+'</th>').join("")+'</tr></thead><tbody>'+body+'</tbody></table>';
   say("profileCaption",local?"Local, editable µV. Initialized to B416. Switching profiles resets these inputs.":"Printed magnitudes in µV. Right eye at the two recorded visits.");
   light();
 }
 function light(){
   const err=+value("error")/100,slope=+value("slope"),cap=+value("gain"),id=value("pig");
   const rows=id==="local"?Array.from(el("amplitudes").querySelectorAll("tbody tr"),r=>Array.from(r.querySelectorAll("input"),v=>v.valueAsNumber)):DATA.profiles[id];
   say("errval",value("error")+"%");
   el("qSegments").replaceChildren();
   if(rows.flat().some(v=>!(Number.isFinite(v)&&v>0))){
     metric("qStatus","Check the inputs");
     say("ranges","Each amplitude must be a positive, finite number.");
     say("lightNote","One or more values are missing or invalid. No result is shown.");
     return;
   }
   const parts=feasibleLightRatio(rows,err,slope,cap);
   const one=parts.some(([a,b])=>a<=1&&b>=1);
   const point=x=>50+50*Math.log(x)/Math.log(3);
   for(const [lo,hi] of parts){
     const segment=document.createElement("i");
     segment.className="segment";
     segment.style.left=Math.max(0,point(lo))+"%";
     segment.style.width=Math.max(0,point(hi)-point(lo))+"%";
     el("qSegments").append(segment);
   }
   metric("qStatus",parts.length?(one?"Unchanged input fits":"Input shift required here"):"No compatible input");
   const endpoint=x=>x===1?"1.000":round(x,3)==="1.000"?(x<1?"just below 1":"just above 1"):round(x,3);
   say("ranges",parts.length?parts.map(([a,b])=>a===b?endpoint(a):endpoint(a)+" to "+endpoint(b)).join("  or  ")+" · log scale, rounded":"No ratio fits both waves with these constraints.");
   let msg=!parts.length?"The model fails at these settings. Check assumptions, measurement conventions and the original traces before interpreting disease.":one?"A shift in effective light is unnecessary under these assumptions. Other explanations can still fit.":"This is conditional on the assumed response shapes and error limits. It does not identify the cause.";
   if(id==="B416"&&slope===1&&err===.1&&(cap===1.1||cap===1.15)){
     msg=cap===1.1?"With zero trough movement, raising the gain limit to 1.15 permits unchanged input. At the original 1.10 limit, a separate analysis allowing shifts by strength also permits unchanged or brighter input.":"With zero trough movement a gain cap of 1.10 excludes unchanged input. At 1.15 it fits. Allowing shifts by strength can also change this conclusion.";
   }
   say("lightNote",msg);
 }
 function fail(){
   el("failure").hidden=false;
   say("failure","This calculation could not be verified. Reload the original file in a current browser before using the results.");
   for(const section of document.querySelectorAll("main section"))section.hidden=true;
   for(const b of document.querySelectorAll('nav button'))b.disabled=true;
 }
 window.addEventListener("error",fail);
 for(const k of ["omissions","flags","obs","counts"]){
   const [names,rows]=DATA[k];
   DATA[k]=rows.map(r=>Object.fromEntries(names.map((n,i)=>[n,r[i]])));
 }
 const keys=Object.keys(DATA.profiles).sort();
 fill('pig',keys.map(k=>[k+" · OD",k]).concat([["Local example","local"]]));
 const pos=DATA.counts.filter(r=>r.day==="0").map(r=>[r.mouse+r.eye+" · "+r.panel,r.mouse+r.eye]).sort((a,b)=>a[0].localeCompare(b[0]));
 fill("eye",pos);
 el("eye").value="TX13-A2L";el("pig").value="B416";
 for(const b of document.querySelectorAll('nav button'))b.addEventListener("click",()=>{
   for(const btn of document.querySelectorAll('nav button')){
     btn.setAttribute("aria-pressed",String(btn===b));
     el(btn.getAttribute("aria-controls")).hidden=btn!==b;
   }
 });
 on("series pixels band weeks margin gap",shayan);
 on("field detect eau",detection);
 on("layout eye",positions);
 on("loss",repeats);
 on("pig",table);
 on("gain slope error amplitudes",light);
 shayan();detection();positions();repeats();table();
 // Only packaged synthetic data can be downloaded. An opened CSV stays in this call.
 let revision=0;
 const labelMap={
   coverage:"Coverage",roster:"All eligible eyes",comparable_H:"Comparable horizontal pair",comparable_V:"Comparable vertical pair",both_comparable:"Both pairs comparable",
   missing_images:"Missing lines",H0:"Earlier horizontal",H1:"Later horizontal",V0:"Earlier vertical",V1:"Later vertical",
   horizontal:"Horizontal change",missing:"Missing image",unread:"Not read",inadequate:"Inadequate view",unverified_region:"Unverified field",unmasked:"Masking not verified",uncertain:"Uncertain reading",disagreement:"Readers disagree",different_region:"Different fields",
   visible_to_absent:"Horizontal visible to absent",absent_to_visible:"Absent to visible",visible_both:"Visible both dates",absent_both:"Absent both dates",
   late_V_after_H_loss:"Later vertical call after horizontal disappearance",visible:"Visible",absent:"Absent",exceptions:"Later vertical exceptions",all:"Later vertical positive",comparable_V_pair:"Also has a comparable vertical pair",hyaloid_flagged:"Remnant flagged",hyaloid_unknown:"Remnant status unknown",no_hyaloid_flag:"No remnant flag",
   prior_among_exceptions:"Original decision for exceptions",missed:"Manually confirmed oversight",noted:"Already noted",limited:"No wording change",pending:"Pending",unknown:"No verified decision"
 };
 function totals(rows){
   return '<table><thead><tr><th scope="col">Review step</th><th scope="col">Eyes</th><th scope="col">Mice</th></tr></thead><tbody>'+
    Object.entries(rows).map(([k,r])=>'<tr class="'+(k==="missed"?"sum":"")+'"><th scope="row">'+labelMap[k]+'</th><td>'+r.eyes+'</td><td>'+r.mice+'</td></tr>').join("")+"</tbody></table>";
 }
 function report(r,fake,a,b){
   say("caseLabel",(fake?"Fictional example only":"Local aggregate")+" · days "+a+" and "+b);
   const n=r.prior_among_exceptions.missed.eyes;
   metric("added",String(n),n===1?"confirmed oversight":"confirmed oversights");
   el("pilotTable").innerHTML=totals({roster:r.coverage.roster,comparable_H:r.coverage.comparable_H,
     visible_to_absent:r.horizontal.visible_to_absent,all:r.exceptions.all,...r.prior_among_exceptions});
   el("detailsReport").innerHTML=Object.entries(r).map(([name,rows])=>'<h3>'+labelMap[name]+'</h3>'+totals(rows)).join("");
   el("coverage").hidden=false;
   say("reviewNote",(fake?"Invented example. ":"")+"Rows can share mice. Only the later vertical positives are classified by original decision. Zero verified oversights does not establish absence.");
 }
 function invalidate(){
   revision++;
   el("run").disabled=false;
   say("caseLabel","Local review");
   say("added","No local result");
   for(const id of ["pilotTable","reviewError","reviewNote","detailsReport"])el(id).replaceChildren();
   el("coverage").hidden=true;el("coverage").open=false;
 }
 function mode(){
   const fake=value("mode")==="fiction";
   invalidate();
   el("csv").value="";
   el("filearea").hidden=fake;
   el("early").disabled=el("late").disabled=fake;
   el("early").value=fake?"14":"21";el("late").value=fake?"21":"35";
   say("privacy",fake?"Invented records show the earlier interval. No actual Bristol outcomes are used in this example.":"Use only authorized, coded animal data. The file is checked locally. The page displays counts only. Keep small counts private.");
   if(fake)report(review(DATA.example,14,21),true,14,21);
 }
 el("run").addEventListener("click",async()=>{
   invalidate();
   const token=revision;
   const file=el("csv").files[0];
   if(!file||file.size>6000000){
     say("reviewError","Choose a coded CSV up to 6 MB.");return;
   }
   const days=[value("early"),value("late")];
   if(!days.every(s=>/^(0|[1-9]\d{0,5})$/.test(s))||+days[0]>=+days[1]){
     say("reviewError","Choose two increasing integer days without leading zeros.");return;
   }
   el("run").disabled=true;
   try{
     const bytes=new Uint8Array(await file.arrayBuffer());
     if(token!==revision)return;
     if(bytes.some(n=>n>127)){
       say("reviewError","Use plain ASCII without a byte order mark.");return;
     }
     const text=new TextDecoder("utf-8").decode(bytes);
     const a=+days[0], b=+days[1];
     let out;
     try{out=review(text,a,b)}catch(e){
       say("reviewError","Check the CSV. "+e.message);return;
     }
     report(out,text.includes("\nFICTION_ONLY,"),a,b);
   }catch(e){
     say("reviewError","The file could not be checked. Use the blank header and verify the format.");
   }finally{
     if(token===revision)el("run").disabled=false;
   }
 });
 for(const id of ["blank","example"])el(id).addEventListener("click",()=>{
   const blob=new Blob([DATA[id]],{type:"text/csv;charset=us-ascii"});
   const url=URL.createObjectURL(blob),link=document.createElement("a");
   link.href=url;link.download=id==="blank"?"review-blank.csv":"review-fiction.csv";
   link.click();setTimeout(()=>URL.revokeObjectURL(url),500);
 });
 el("clear").addEventListener("click",()=>{el("csv").value="";invalidate()});
 on("early late csv",invalidate);on("mode",mode);
 window.addEventListener("pagehide",()=>{el("csv").value="";invalidate();if(value("pig")==="local"){el("pig").value="B416";table()}});
 window.addEventListener("pageshow",e=>{if(e.persisted)mode()});
 el("mode").value="fiction";mode();
 document.body.dataset.ready="yes";
})();
