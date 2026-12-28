"use strict";
(() => {
  const el = id => document.getElementById(id);
  const node = (tag, text, cls) => {
    const e = document.createElement(tag);
    if (text !== undefined) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  };
  const val = id => Number(el(id).value);
  const label = (id, text) => {
    const l = node("label", text);
    l.htmlFor = id;
    return l;
  };
  const mice = Object.keys(project.sums);
  const weeks = Array.from({length:12}, (_,i) => i+1);
  const notes = [
    "Both recorded totals are exact. Each eye can score up to 4 for vitreous and 3 for structure. The final week has six eyes at structural grade 3.",
    "Both recorded totals remain exact. Across the archive, one eye at one visit with vitreous grade 2 or higher may have a structural grade one category higher than recorded. The record cannot tell us which one.",
    "An alternative specification allows a recorded structural grade up to 4. It drops the final count of eyes at grade 3. No recording error is assumed."
  ];
  function stats(id, rows) {
    el(id).replaceChildren(...rows.map(([l,v,d]) => {
      const entry = node("div");
      entry.append(node("span",l),node("strong",v),node("small",d));
      return entry;
    }));
  }
  function draw(visits, legend) {
    const th=(s,scope) => {
      const cell=node("th",s);
      cell.scope=scope;
      return cell;
    };
    const table=node("table"), top=table.createTHead().insertRow(), body=table.createTBody();
    table.setAttribute("aria-label","Both eyes of each mouse by week, weeks 1 to 12");
    top.append(th("ID","col"),...weeks.map(w=>th(w,"col")));
    for (const m of mice) {
      const row=body.insertRow();
      row.append(th(m,"row"));
      visits[m].forEach((c,i)=>{
        const [symbol,status]=legend[c];
        const cell=node("td",symbol,"v"+c);
        cell.setAttribute("aria-label",m+" week "+(i+1)+", "+status);
        row.append(cell);
      });
    }
    el("map").replaceChildren(table);
    el("key").replaceChildren(...Object.entries(legend).reverse().map(([c,[symbol,status]])=>{
      const item=node("span");
      item.append(node("i",symbol,"v"+c),status);
      return item;
    }));
  }

  // Show a candidate when any single legal allocation permits it. There is
  // no need for the same hypothetical under-read to explain different rows.
  function states(m,w,mode) {
    const [v,s] = project.sums[m][w-1], cap=mode===2 ? 4 : 3, list=[];
    for(let a=Math.max(0,v-4); a<=Math.min(4,v); a++)
      for(let b=Math.max(0,s-cap); b<=Math.min(cap,s); b++) {
        if (mode!==2 && m==="M6" && w===12 && (b===3 || s-b===3)) continue;
        list.push([[a,b],[v-a,s-b]]);
      }
    return list;
  }
  function possible(first,last,mode) {
    return first.some(([v,s],i)=>{
      const [b,t]=last[i];
      return v>b && (t>s || (mode===1 && t===s && b>=2 && t<4));
    });
  }
  function demo(){
    const mode=val("assume"), p=project.plans[mode];
    const [m,n]=el("deferred").value.split("/"), w=Number(n);
    const options=states(m,w,mode), starts=p.windows[m];
    const neighbors=[w-1,w+1].filter(j=>starts.includes(Math.min(w,j)));
    const fields=neighbors.map(j=>{
      const box=node("div"), select=node("select"), choices=states(m,j,mode);
      select.id="w"+j;
      select.add(new Option("Unknown split",""));
      choices.forEach(([a,b],i)=>select.add(new Option("R ("+a.join(", ")+")   L ("+b.join(", ")+")",i)));
      box.append(label(select.id,"Week "+j+" · (V, S)"),select);
      return {box,select,choices,j};
    });
    function check(){
      const reasons=[];
      for(const {select,choices,j} of fields){
        if(select.value===""){reasons.push("week "+j+" is unknown");continue;}
        const x=choices[Number(select.value)];
        if(options.some(y=>j<w?possible(x,y,mode):possible(y,x,mode)))
          reasons.push("weeks "+Math.min(j,w)+"–"+Math.max(j,w)+" could qualify");
      }
      const start=m+" week "+w;
      const text=reasons.length?"Keep "+start+" because "+reasons.join(" and ")+"."
        :"May omit "+start+". The selected splits rule out the change for both eyes over every relevant adjacent interval.";
      el("verdict").textContent=text;
    }
    for(const field of fields) field.select.onchange=check;
    el("splits").replaceChildren(...fields.map(f=>f.box));
    check();
  }
  function review(){
    const mode=val("assume"), p=project.plans[mode];
    const [count,all,first,peak]=p.counts;
    stats("fullStats",[
      ["Possible intervals",count,"of 66 consecutive pairs"],
      ["Fixed list",all,"of 72 bilateral visits"],
      ["Two-pass review",first+"–"+all,"visits including follow-up"]
    ]);
    draw(p.visits,{0:["·","May omit"],1:["✓","Read first"],2:["?","Depends on adjacent grades"]});
    el("costLabel").textContent=first+" first · "+(all-first)+" conditional · "+(72-all)+" omitted";
    el("assumption").textContent=notes[mode];
    el("interpret").textContent=(mode===1
      ?"The 55 intervals need different possible error locations. No single history permits more than "+peak+" positive intervals. "
      :"A single hypothetical history could contain all "+peak+" intervals. The number observed in individual eyes is unknown. ")+
      "The fixed list avoids "+(72-all)+" visits. It saves time only if checking the totals costs less than those visits.";
    const sel=el("deferred");
    sel.replaceChildren();
    for(const m of mice) for(const w of weeks) if(p.visits[m][w-1]===2) sel.add(new Option(m+" · week "+w,m+"/"+w));
    if (p.visits.M5[5]===2) sel.value="M5/6";
    demo();
  }
  function budget(){
    const plans=project.budgets[el("policy").value], low=Math.min(...Object.keys(plans).map(Number));
    el("limit").min=low;
    const b=val("limit"), [used,missed,covered,represented,examples,anchor,...masks]=plans[b];
    const visits={};
    mice.forEach((m,i)=>{
      visits[m]=weeks.map(w=>masks[i]&(1<<(w-1))?1:0);
    });
    el("budgetLabel").textContent=b+" of 58";
    stats("budgetStats",[
      ["Intervals covered",covered,"of 50 candidates"],
      ["Most eye events missed",missed,"over compatible histories"],
      ["Mice represented",represented,"of 6 mice"]
    ]);
    draw(visits,{0:["·","Outside list"],1:["✓","Retrieve both eyes"]});
    el("costLabel").textContent=used+" visits used · "+low+" minimum under this rule";
    el("interpret").textContent="This covers "+examples+" of 7 bilateral examples. M4 weeks 7–8, the only forced interval, "+
      (anchor?"is included.":"is omitted.")+" A missed event is counted per eye and interval. The bound is a worst case, with no estimated probability.";
  }
  const gradeExamples=[[6,1,3,4],[4,1,4,6],[3,0,1,2]];
  const ergExamples=[["130.98","117.01","181.81","127.11"],["100","100","80","80"],["100","100","140","100"]];
  function inputs(name,headers,labels,ids,choice,examples,refresh){
    const panel=el(name);
    panel.append(node("span",""),...headers.map(t=>node("span",t)));
    for(let i=0;i<4;i++){
      if (i%2===0) panel.append(node("span",labels[i/2]));
      const input=node("input");
      input.id=ids[i];
      input.type="text";
      input.autocomplete="off";
      input.spellcheck=false;
      input.inputMode=choice==="case"?"numeric":"decimal";
      input.setAttribute("aria-label",labels[Math.floor(i/2)]+" "+headers[i%2]);
      input.oninput=()=>{el(choice).value="3";refresh();};
      panel.append(input);
    }
    el(choice).onchange=()=>{
      const example=examples[val(choice)];
      if(example) ids.forEach((id,i)=>{el(id).value=example[i];});
      refresh();
    };
    el(choice).onchange();
  }
  function error(target,message){
    const e=node("p",message);
    e.setAttribute("role","alert");
    el(target).replaceChildren(e);
  }
  function grades(){
    const values=["v0","v1","s0","s1"].map(id=>el(id).value), cap=val("cap");
    const msg="Enter whole bilateral totals. Vitreous accepts 0–8 and structure accepts 0–"+(2*cap)+". All four totals are required.";
    if(!values.every(v=>/^[0-8]$/.test(v)))return error("gradeResult",msg);
    const data=values.map(Number);
    let result;
    try{result=SameEyeMath.grade(...data,cap,val("threshold"));}catch{return error("gradeResult",msg);}
    const [lo,hi,flat]=result;
    const answer=lo===hi?(hi===1?"1 eye":hi+" eyes"):lo+"–"+hi+" eyes";
    const desc=lo>0?"Every allowed split of these sums requires "+(lo===2?"both eyes":"at least one eye")+" to qualify."
      :hi===0?"No allowed split meets both changes in the same eye.":"A qualifying eye is possible. Another allocation produces none.";
    const visible=data[3]<=data[2]?"No rise in the structural total to explain here.":flat?
      "Yes. At least one allocation allows the structural grades to stay flat after accounting for an earlier missed grade.":
      "No. The specified earlier under-reading rule cannot keep both grades flat. Other measurement errors are still possible.";
    el("gradeResult").replaceChildren(node("p","COMPATIBLE SAME-EYE EVENTS","eyebrow"),node("strong",answer,"answer"),
      node("p",desc),node("div","","divider"),node("h2","Could a clearer view explain the full rise?"),node("p",visible),
      node("p","Hypothetical visibility test. The scores do not measure image clarity.","help"));
  }
  function amplitudes(){
    const a=["r0","l0","r1","l1"].map(id=>el(id).value), pct=val("pct");
    let marks;
    try{marks=SameEyeMath.erg(...a,pct);}catch{return error("ampResult","Enter all four positive amplitudes up to 1,000,000. Use a decimal point and at most six decimal places.");}
    const ratios=SameEyeMath.display(...a);
    const table=node("table");
    table.setAttribute("aria-label","Change by comparison and chosen index eye");
    const row=table.createTHead().insertRow(), body=table.createTBody();
    for(const n of ["Compare","Right","Left"]){
      const h=node("th",n);h.scope="col";row.append(h);
    }
    ["Same eye","Fellow eye","Ratio change"].forEach((t,i)=>{
      const tr=body.insertRow(), title=node("th",t);
      title.scope="row";tr.append(title);
      for(let j=0;j<2;j++){
        const hit=marks[j][i];
        const value=ratios[j][i];
        const cell=node("td",(hit?"◆ ":"")+value,hit?"marked":"");
        cell.setAttribute("aria-label",value+(hit?", meets threshold":", does not meet threshold"));
        tr.append(cell);
      }
    });
    const criterion=pct===0?"any strict decrease":"a decrease of at least "+pct+"%";
    const detail=marks.some(([t,f,d])=>t!==f||f!==d)
      ?"The comparisons disagree for at least one eye. A difference from the fellow eye need not indicate a drop from that eye’s own baseline."
      :"Each eye gives the same threshold result across the three comparisons in this example. The comparisons still have different meanings.";
    el("ampResult").replaceChildren(node("p","AMPLITUDE CHANGE","eyebrow"),table,node("p","◆ marks "+criterion+". Values are rounded.","help"),node("h2","Does the comparison matter?"),node("p",detail));
  }
  const buttons=[...document.querySelectorAll("nav button")];
  function show(id){
    for(const btn of buttons){
      const target=btn.dataset.page, active=target===id;
      btn.setAttribute("aria-pressed",String(active));
      el(target).hidden=!active;
    }
    el("planning").hidden=!["retrieval","budget"].includes(id);
    el("planDetails").hidden=el("demo").hidden=id!=="retrieval";
    el("budgetDetails").hidden=id!=="budget";
    if(id==="retrieval")review();
    if(id==="budget")budget();
  }
  for(const b of buttons)b.onclick=()=>show(b.dataset.page);
  inputs("gradeInputs",["Earlier","Later"],["Vitreous","Structure"],["v0","v1","s0","s1"],"case",gradeExamples,grades);
  inputs("ampInputs",["Right (µV)","Left (µV)"],["Earlier","Later"],["r0","l0","r1","l1"],"example",ergExamples,amplitudes);
  el("assume").onchange=review;
  el("deferred").onchange=demo;
  el("policy").onchange=el("limit").oninput=budget;
  el("cap").onchange=el("threshold").onchange=grades;
  el("pct").onchange=amplitudes;
  show("retrieval");
})();
