(() => {
  "use strict";
  const elem = id => document.getElementById(id);
  const text = (id,value) => {elem(id).textContent = value;};
  const pick = id => elem(id).value;
  const panels = document.querySelectorAll("nav button");
  for (const selected of panels) {
    selected.addEventListener("click", () => {
      for (const b of panels) {
        b.setAttribute("aria-pressed",String(selected===b));
        elem(b.getAttribute("aria-controls")).hidden = b!==selected;
      }
    });
  }
  function options(id,values,start) {
    for (const v of values) elem(id).add(new Option(String(v),String(v)));
    elem(id).value = String(start);
  }
  function cell(parent,tag,label,style) {
    const x = document.createElement(tag);
    if (style) x.className = style;
    x.textContent = label;
    parent.appendChild(x);
    return x;
  }
  function roundDown(v) {
    return Math.floor(v*100)/100;
  }
  function ratio() {
    const narrow = pick("radius")==="2";
    const [max8,min10,e] = narrow ? [52.5841,72.4132,"7.677"] : [60.4606,62.0628,"0.624"];
    text("max8","At most "+(Math.ceil(max8*100)/100).toFixed(2)+"%");
    text("min10","At least "+roundDown(min10).toFixed(2)+"%");
    elem("bar8").style.width = max8+"%";
    elem("bar10").style.width = (100-min10)+"%";
    text("extra","±"+e+" µV");
  }
  function drawGrid() {
    const key = ["series","gridPx","sign","order","cap"].map(pick).join("/");
    const values = DATA.grid[key];
    const host = elem("grid");
    host.replaceChildren();
    for (const sub of [DATA.us.slice(0,6),DATA.us.slice(6)]) {
      const div = document.createElement("div");
      div.className = "block";
      cell(div,"span","Limit, µV");
      for (const u of sub) cell(div,"span",u);
      for (const [i,t] of values.entries()) {
        const label = i===0 ? "Separate" : "Linked";
        cell(div,"span",label);
        for (const u of sub) {
          const ok = t!==null && u>=t;
          const dot = cell(div,"span",ok?"✓":"–",ok?"flag ok":"flag");
          dot.setAttribute("role","img");
          dot.setAttribute("aria-label",label+" at "+u+" µV "+(ok?"fits":"fails"));
        }
      }
      host.append(div);
    }
    const minimum = v => v===null ? "no fit through 200 µV" : "first fits at "+v+" µV";
    text("thresholds","On this grid, the separate model "+minimum(values[0])+
         ". The linked model "+minimum(values[1])+".");
  }
  options("cap",DATA.cs,300);
  for (const k of ["series","sign","order","cap"]) elem(k).addEventListener("change",drawGrid);
  for (const k of ["radius","gridPx"]) elem(k).addEventListener("change",()=>{
    elem("radius").value = elem("gridPx").value = pick(k);
    ratio();drawGrid();
  });
  ratio();drawGrid();

  function fmt(r,digits=2) {
    const [n,d="1"] = r.split("/");
    if (n==="0") return "0";
    const value = Number(n)/Number(d);
    if (value===1) return "1";
    if (value<Math.pow(10,-digits)) return "<"+Math.pow(10,-digits).toFixed(digits);
    return value.toFixed(digits);
  }
  const stepBoxes = [...document.querySelectorAll(".choice input")];
  function pig() {
    const e = pick("tolerance"),limit = BigInt(pick("limit"));
    const steps = stepBoxes.filter(x=>x.checked).map(x=>Number(x.value)-3);
    text("pctOut",e+"%");
    const rows = elem("pigRows");
    rows.replaceChildren();
    elem("pairs").hidden = !steps.length;
    if (!steps.length) {
      text("pigSummary","Select at least one recorded strength.");
      return;
    }
    const counts = [0,0,0,0];
    for (const [name,all] of Object.entries(DATA.recordings)) {
      const r = recordingFit(steps.map(i=>all[i]),e);
      const tr = document.createElement("tr");
      cell(tr,"td",name);
      let category = 3;
      if (r) {
        const [num,den=1n] = r.minimum_uv.split("/").map(BigInt);
        category = num===0n ? 0 : num<=den*limit ? 1 : 2;
      }
      counts[category]++;
      cell(tr,"td",r ? fmt(r.minimum_uv,3)+" µV" : "—","num");
      const label = ["Gain alone","Shift within limit","Shift exceeds limit","No common gain"][category];
      cell(tr,"td",label,"phase "+["alone","within","excess","fail"][category]);
      const gain = !r ? "—" : r.at_low===r.at_high ? fmt(r.at_low,3) :
                    fmt(r.at_low,3)+" – "+fmt(r.at_high,3);
      cell(tr,"td",gain,"more");
      rows.append(tr);
    }
    text("pigSummary",(counts[0]+counts[1])+" of 11 eyes fit within the limit. Gain alone "+counts[0]+
      "  ·  Permitted shift "+counts[1]+"  ·  Above limit "+counts[2]+
      "  ·  No common gain "+counts[3]+"."+
      (steps.length===1 ? " One strength alone tests very little." : ""));
  }
  options("limit",[0,5,10,20,25,40,50,60,75,100,150,200,400],20);
  elem("tolerance").addEventListener("input",pig);
  elem("limit").addEventListener("change",pig);
  for (const x of stepBoxes) x.addEventListener("change",pig);
  elem("restore").addEventListener("click",()=>{
    elem("tolerance").value = "10";elem("limit").value = "20";
    for (const x of stepBoxes) x.checked = true;
    pig();
  });
  pig();

  function light() {
    const labels = DATA.inputs[pick("steep")];
    const pos = v=>50+50*Math.log(v)/Math.log(3);
    for (const [i,id] of ["dim","wide"].entries()) {
      const [lo,hi] = labels[i];
      text(id+"Range",lo.toFixed(3)+"–"+hi.toFixed(3)+"×");
      const bar = elem(id+"Bar");
      bar.style.left = pos(lo)+"%";
      bar.style.width = (pos(hi)-pos(lo))+"%";
    }
  }
  function fixed() {
    const block = DATA.fixed[pick("allowance")];
    const rows = elem("fits");rows.replaceChildren();
    for (const [i,label] of ["1.00","1.10","1.15","Any"].entries()) {
      const tr = document.createElement("tr");
      cell(tr,"th",label).scope = "row";
      for (const n of block[i]) cell(tr,"td",n);
      rows.append(tr);
    }
    text("fixedSummary","At the 1.10 gain cap, "+block[1][0]+
      " of 11 fit with no offset. At a 10 µV limit, "+block[1][2]+" of 11 fit.");
  }
  elem("steep").addEventListener("change",light);
  elem("allowance").addEventListener("change",fixed);
  light();fixed();

  const csv = elem("csv");
  let mode = "empty",revision = 0,job = null;
  function resetResult() {
    revision++;
    if (job) job.cancel();
    elem("progress").hidden = true;
    elem("report").hidden = true;
    elem("alert").hidden = true;
    text("localSummary","");text("worst","");text("alert","");text("together","");elem("cycleExplain").hidden=true;
    elem("localRows").replaceChildren();
  }
  function clear() {
    resetResult();mode = "empty";
    csv.value = "";elem("uLocal").value = "";elem("eLocal").value = "";
  }
  function failure(s) {
    elem("alert").hidden = false;
    text("alert",s);
  }
  function show(result) {
    const lines = elem("localRows");
    const labels = {
      total:"Total",gain_only:"Gain alone",shift_within:"Shift within limit",
      shift_exceeds:"Shift exceeds limit",incompatible:"No common gain"
    };
    for (const [key,values] of Object.entries({total:result.total,...result.by_result})) {
      const row = document.createElement("tr");
      cell(row,"td",labels[key]);
      for (const k of ["comparisons","eyes","animals"]) cell(row,"td",values[k],"num");
      lines.append(row);
    }
    const c = result.combined;
        text("together",result.total.eyes===1 ?
        (c.joint_fit ? "This eye fits across all visits." : c.separate_only ?
          "This eye fits each visit separately but no single baseline fits all visits." :
          "This eye fails at least one separate comparison.") :
        c.joint_fit+" of "+result.total.eyes+" eyes fit across all visits. "+
        "Separate fits only "+c.separate_only+"  ·  At least one failed comparison "+c.separate_failure+".");
    elem("cycleExplain").hidden = !(mode==="cycle" && Number(pick("eLocal"))===10 &&
      Number(pick("uLocal"))===10 && c.separate_only===1);
    text("localSummary",(result.fictional ? "Fictional example" : "Local file")+
       " · "+result.steps+(result.steps===1?" strength · ":" strengths · ")+result.later_visits+(result.later_visits===1?" follow-up · ":" follow-ups · ")+
       pick("uLocal")+" µV limit · "+pick("eLocal")+"% allowance."+
       (result.steps===1?" A single strength usually offers little discrimination.":"")+
       (result.error_pct==="0"?" No rounding allowance.":" The first check keeps one starting profile."));
    text("worst",result.max_finite_min_uv===null ?
      "No comparison has a finite required shift." :
      "Largest minimum shift among comparisons with a finite fit, rounded to 0.001 µV, is "+
       fmt(result.max_finite_min_uv,3)+" µV. Cases with no common gain are excluded from this maximum.");
    elem("report").hidden = false;
  }
  // Only the fixed solver functions become code. File text is always a message value.
  function inBackground(input,u,pct) {
    return new Promise((resolve,reject)=>{
      const src = [recordingFit,recordingJoint,recordingAudit].map(f=>f.toString()).join("\n")+
        "\nself.onmessage=e=>{try{const [t,u,p]=e.data;"+
        "self.postMessage(recordingAudit(t,u,p,recordingJoint))}catch{self.postMessage(null)}}";
      const url = URL.createObjectURL(new Blob([src],{type:"text/javascript"}));
      let worker,done = false;
      function finish(result) {
        if (done) return;
        done = true;
        if (worker) worker.terminate();
        URL.revokeObjectURL(url);
        job = null;
        if (result) resolve(result);
        else reject(new Error("No result"));
      }
      try {
        worker = new Worker(url);
        job = {cancel:()=>finish(null)};
        worker.onmessage = e=>finish(e.data);
        worker.onmessageerror = ()=>finish(null);
        worker.onerror = e=>{e.preventDefault();finish(null);};
        worker.postMessage([input,u,pct]);
      } catch { finish(null); }
    });
  }
  async function calculate() {
    resetResult();
    const request = revision, u = pick("uLocal"), pct = pick("eLocal");
    if (mode==="empty") return failure("Choose a local CSV or load the fictional example.");
    if (!u || !pct) return failure("Enter both limits. Use zero only if that is the intended assumption.");
    try {
      let input;
      if (mode==="demo") input = DATA.example;
      else if (mode==="cycle") input = DATA.cycle;
      else {
        const file = csv.files[0];
        if (!file || file.size>200000) return failure("Choose an ASCII CSV up to 200,000 bytes.");
        elem("progress").hidden = false;
        const bytes = new Uint8Array(await file.arrayBuffer());
        if (request!==revision) return;
        if (bytes.some(x=>x>127)) return failure("Use plain ASCII without a byte-order mark.");
        input = new TextDecoder().decode(bytes);
      }
      const result = mode==="file" ? await inBackground(input,u,pct) : recordingAudit(input,u,pct,recordingJoint);
      if (request===revision) show(result);
    } catch {
      if (request===revision) {
        resetResult();
        failure("No conclusion. Check the header, accepted rows, one to three matched follow-ups, positive magnitudes and both limits. If valid, run the offline Python checker for details.");
      }
    } finally {
      if (request===revision) elem("progress").hidden = true;
    }
  }
  function demo() {
    clear();mode = "demo";
    elem("uLocal").value = "5";elem("eLocal").value = "0";
    calculate();
  }
  function download(str,name) {
    const url = URL.createObjectURL(new Blob([str],{type:"text/csv;charset=us-ascii"}));
    const link = document.createElement("a");link.href = url;link.download = name;
    document.body.appendChild(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1500);
  }
  elem("saveBlank").addEventListener("click",()=>download(DATA.example.split("\n")[0]+"\n","blank.csv"));
  elem("useCycle").addEventListener("click",()=>{
    clear();mode = "cycle";elem("uLocal").value = "10";elem("eLocal").value = "10";
    calculate();
  });
  elem("saveCycle").addEventListener("click",()=>download(DATA.cycle,"fictional_cycle.csv"));
  elem("saveDemo").addEventListener("click",()=>download(DATA.example,"fictional.csv"));
  elem("useDemo").addEventListener("click",demo);
  elem("clear").addEventListener("click",clear);
  elem("compute").addEventListener("click",calculate);
  csv.addEventListener("change",()=>{
    resetResult();mode = csv.files.length ? "file" : "empty";
    elem("uLocal").value = "";elem("eLocal").value = "";
  });
  for (const id of ["uLocal","eLocal"]) elem(id).addEventListener("input",resetResult);
  window.addEventListener("pagehide",clear);
  demo();
})();
