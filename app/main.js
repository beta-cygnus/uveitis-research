/* Purely local views. All untrusted file content goes directly to the validated library. */
(function () {
  "use strict";
  const el = id => document.getElementById(id);
  const get = id => el(id).value;
  const set = (id, value) => { el(id).textContent = value; };
  const att = (parent, tag, text, cls) => {
    const item = document.createElement(tag);
    if (cls) item.className = cls;
    if (text !== undefined) item.textContent = text;
    parent.append(item);
    return item;
  };
  const percent = x => (x*100).toFixed(1) + "%";
  const pc = x => x === 0 ? "0%" : x < 0.0005 ? "<0.05%" :
    (x > 0.9995 && x < 1 ? ">99.95%" : percent(x));
  const minmax = (lo,hi) => lo===hi ? String(lo) : lo+"–"+hi;
  const pair = x => x[0]+" / "+x[1];
  function meter(host, label, n, total, tag, cls) {
    const row = att(host, "div", undefined, "metric "+(cls||""));
    const top = att(row,"div");
    att(top,"span",label);
    att(top,"b",tag);
    const track = att(row,"div",undefined,"track");
    track.setAttribute("aria-hidden","true");
    const bar = att(track,"i");
    bar.style.width = 100*n/total+"%";
  }
  function table(host, labels, rows, desc) {
    const scroller = att(host,"div",undefined,"narrow");
    const tbl = att(scroller,"table");
    if (desc) att(tbl,"caption",desc);
    const head = att(att(tbl,"thead"),"tr");
    for (const name of labels) att(head,"th",name).scope = "col";
    const b = att(tbl,"tbody");
    for (const [first, ...cells] of rows) {
      const row = att(b,"tr");
      att(row,"th",first).scope = "row";
      for (const x of cells) att(row,"td",x);
    }
  }
  function note(host, msg) { return att(host,"p",msg,"note"); }
  function metric(host, num, label) {
    att(host, "p",num,"badge");
    att(host, "p",label,"caption");
  }
  for (const s of document.querySelectorAll("select[data-list]")) {
    for (const key of s.dataset.list.split(" ")) {
      const label = (s.dataset.prefix||"")+key+(s.dataset.unit||"");
      s.add(new Option(label, key, key === s.dataset.default, key === s.dataset.default));
    }
  }
  for (const a of document.querySelectorAll("a")) {
    a.target = "_blank";
    a.rel = "noopener noreferrer";
  }

  const choices = [
    ["any","Anywhere · control"],["high","V is at least 2"],
    ["fall","V ≥ 2 and falls next week"],["cross","V ≥ 2 and crosses below 2"]
  ];
  const laws = {
    together:"For each grade, neither eye moves against the other. Weight all such histories equally.",
    uniform:"Include histories where the eyes move in opposite directions. Give each history equal weight.",
    aligned:"No opposing changes. Give fourfold weight to each visit with both higher grades on one side.",
    balanced:"No opposing changes. Halve the weight per category of difference between eyes in either grade."
  };
  function visible() {
    const k = +get("budget"), law = get("law");
    set("missNum",k); set("lawNote",laws[law]);
    const best = el("best");
    best.replaceChildren();
    const possible = tables.costs.filter(n => n<=k).length-1;
    att(best,"strong",possible+" of 7");
    att(best,"p","Maximum explained with up to "+k+" strategically placed "+(k===1?"miss":"misses")+" at V ≥ 2.","caption");
    note(best,"This ceiling uses the full set of histories, independent of the selected weighting rule.");
    const means=el("means"), chances=el("chances");
    means.replaceChildren(); chances.replaceChildren();
    const rows=[];
    for(const [id,label] of choices){
      const [avg,mass,p0,p1,...rest] = tables.distribution[[law,id,k].join("/")];
      meter(means,label,avg,7,avg.toFixed(2)+" / 7",id==="any"?"sky":"");
      rows.push([label,pc(p0),pc(p1),pc(rest.reduce((a,b)=>a+b,0))]);
    }
    table(chances,["Placement","Zero","One","Two or more"],rows,
      "Probabilities within each hypothetical model. Rounded values may not sum to 100%.");
    const weight=tables.distribution[[law,"cross",k].join("/")][1];
    set("weights","The last two rules use a future vitreous change. "+
      (k<=6?"All selected histories have enough eligible visits.":
        "The crossing rule retains "+(weight>0.99999?"over 99.999":(weight*100).toFixed(3))+"% of the selected weight after requiring enough eligible visits.")+
      " These averages depend on assumed histories and error placement.");
  }

  function thickness(){
    const band=get("band"),loss=get("loss"),px=get("px"),fund=get("fund");
    const [a,b,f,t,two,plot,text] = tables.snapshot[[px,band,loss].join("/")];
    const n = fund==="none"?two:fund==="plot"?plot:text;
    const third = fund==="plot"?f:t;
    const bound=el("bound"), marks=el("boundmarks");
    bound.replaceChildren();marks.replaceChildren();
    metric(bound,n+" of 10",n?"Minimum number of eyes meeting the selected criteria.":"No positive overlap is guaranteed for these settings.");
    meter(marks,"Within ±"+band+" µm of baseline",a,10,a+" / 10");
    meter(marks,+loss===0?"ERG below baseline":"ERG loss > "+loss+" µV",b,10,b+" / 10","sky");
    if(fund!=="none")meter(marks,"Positive fundus grade",third,10,third+" / 10","accent");
    set("formula","Lower limit = max(0, "+a+" + "+b+(fund==="none"?" − 10":" + "+third+" − 20")+") = "+n);
  }

  const examples = { repeat:23.8/30.7,later:23.8/36.1,eg:0.8 };
  function light(){
    const r=examples[get("ratio")],s=+get("sat")/100,n=+get("slope"),e=+get("err")/100;
    set("satNum",Math.round(100*s)+"%");
    function loss(ratio){
      const v=Math.min(1,ratio);
      return 1-Math.pow(v*(1-s)/(1-s*v),1/n);
    }
    const lo=loss(r*(1+e)/(1-e)),hi=loss(r*(1-e)/(1+e));
    const bars=el("optBars"), result=el("lightResult");
    bars.replaceChildren();result.replaceChildren();
    metric(result,e?percent(lo)+"–"+percent(hi):percent(lo),
      "Less effective light for a "+percent(1-r)+" smaller recorded response, under this assumption.");
    meter(bars,"Smaller amplitude relative to reference",r,1,percent(r),"sky");
    meter(bars,"Required relative light at zero error",1-loss(r),1,percent(1-loss(r)));
    set("equalError","With unchanged input and a fixed response curve, the minimum worst-case error allowance is approximately ±"+
        percent((1-r)/(1+r))+" per reading. The ranges show compatibility only.");
  }

  /* MATCH */
  /* REGIONAL */
  /* WINDOW */

  function drawAudit(report, bounds, later, missing, source){
    const host=el("answer"), x=report.all, z=report.by_visibility.clear, l=later.all;
    host.replaceChildren();
    set("dataBadge",source==="own"?"Local input":"Fictional example");
    att(host,"h3",source==="own"?"Local record summary":"Fictional record summary");
    note(host,report.animals+" animals · "+report.eyes+" eyes · "+report.rows+" scheduled eye-visits. Counts below are eye-windows / distinct animals. Repeated observations share eyes and animals.");
    comparison(host,report,later);
    att(host,"h4","1. Same-eye changes across all visits");
    table(host,["Scheduled comparisons","All views","Both clear"],[
      ["Windows",pair(x.scheduled),pair(z.scheduled)],
      ["Both grades at both visits",pair(x.paired),pair(z.paired)],
      ["V fell among grade pairs",pair(x.v_drop),pair(z.v_drop)],
      ["V fell and structure rose",pair(x.both),pair(z.both)],
      ["Both changes with usable ERG",pair(x.both_assessable),pair(z.both_assessable)],
      ["Both changes and ERG fell",pair(x.joint),pair(z.joint)]
    ]);
    note(host,"Of "+x.both[0]+" windows with both grade changes, "+x.both_unknown[0]+" lack a usable ERG comparison. "+
      (x.both_assessable[0]?x.joint[0]+" of "+x.both_assessable[0]+" usable pairs also meet the ERG criterion.":"No usable denominator for the three-way comparison."));
    if(!z.paired[0]) att(host,"p","No clear-to-clear pairs with both grades. Do not interpret the empty comparison as zero events.","warning");
    const detail = att(host,"details");
    att(detail,"summary","Visibility and missing measurements");
    const groups=[["clear","Clear → clear"],["partial","Partial → partial"],["improved","Partial → clear"],["worsened","Clear → partial"],["unavailable","Lost or missing"]];
    table(detail,["View","All","Paired","Both","Triple"],groups.map(([id,name])=>{
      const g=report.by_visibility[id];return [name,pair(g.scheduled),pair(g.paired),pair(g.both),pair(g.joint)];
    }),"All counts scheduled comparisons. Paired requires V and S at both visits. Both means both grade changes. Triple adds an ERG fall.");
    note(detail,"From "+x.scheduled[0]+" windows exclude "+x.imaging_missing[0]+" with missing imaging, then "+
      x.ungradable[0]+" ungradable and "+x.v_blank[0]+" missing V. Among "+x.paired[0]+" grade pairs, "+
      x.erg_missing[0]+" have missing ERG, "+x.erg_poor[0]+" poor ERG and "+x.erg_zero[0]+" an earlier zero. Categories use this priority order.");
    table(detail,["Visit labels","Paired","Both","Triple"],report.by_interval.map(row=>[
      row.start+" → "+row.end,pair(row.counts.paired),pair(row.counts.both),pair(row.counts.joint)]));
    att(host,"h4","2. Include measured declines behind lost views");
    const m=missing.all, b=missing.bounds;
    const complete=m.gradable[0], drops=m.v_drop[0];
    note(host,"Of "+m.scheduled[0]+" windows, "+m.v_unavailable[0]+" lack at least one vitreous grade. "+
      drops+" have a measured V fall, including "+m.ungradable[0]+" without a gradable structural pair.");
    if(drops){
      table(host,["Structural rises","Eligible","Result"],[
        ["Both structural grades recorded",complete,complete?m.observed_rise[0]:"Unavailable"],
        ["Every measured V fall",drops,minmax(b.rise.min_windows,b.rise.max_windows)],
        ["With measured ERG fall",m.erg_drop[0],m.erg_drop[0]?minmax(b.joint.min_windows,b.joint.max_windows):"Unavailable"],
        ["With unusable ERG",m.erg_unknown[0],m.erg_unknown[0]?minmax(b.unknown.min_windows,b.unknown.max_windows):"Unavailable"]
      ],"Eye-windows. Only the first row requires two observed structural grades. Each range is separate.");
      note(host,"Allow any single grade from 0 to 4 at an unreadable structural visit. All observed grades stay fixed. If the field or scale is no longer comparable, ignore these ranges. Unusable ERG does not establish a fall.");
      if(m.ungradable_detachment[0]) att(host,"p","At least one lost view involves detachment. The hypothetical grade scale may no longer apply.","warning");
    }else note(host,"No measured V declines. These data give no denominator for this comparison.");
    att(host,"h4","3. Next scheduled view");
    note(host,"Start with clear pairs showing both grade changes. Require the structural grade to remain above its original value by the selected amount at the very next scheduled visit.");
    table(host,["Follow-up after a clear pair","Windows / animals"],[
      ["No later visit scheduled",pair(l.no_next)],["Next visit scheduled",pair(l.eligible)],
      ["Next view clear",pair(l.next_clear)],["Still elevated",pair(l.retained)],
      ["Below criterion",pair(l.below)],["Still elevated with initial ERG fall",pair(l.retained_joint)]
    ]);
    note(host,l.eligible[0]?"Next views missing "+l.next_missing[0]+", ungradable "+l.next_ungradable[0]+", partial "+l.next_partial[0]+". Counting all uncertain next views first negative and then positive gives "+minmax(l.retained[0],l.retained_upper[0])+" of "+l.eligible[0]+" windows. The ERG criterion refers to the first two visits.":"No eligible follow-up. A final-window rise cannot establish persistence.");
    att(host,"h4","4. Reread uncertain grades");
    note(host,"Keep V and ERG fixed. Allow each partial view to conceal up to "+bounds.hidden+" structural categories, with a separate ±"+bounds.reader+" allowance on every recorded structural grade. Reuse one value per visit across adjacent windows.");
    const labels=[["any_rise","Across all V falls"],["retained_rise","At original rises"],["with_erg_drop","V and ERG falls"],["retained_with_erg_drop","At original triples"]];
    table(host,["Scope","Eligible","Seen","Possible"],labels.map(([key,label])=>{
      const row=bounds.counts[key];
      return [label,row.eligible,row.recorded,minmax(row.min_windows,row.max_windows)];
    }),"Window counts only. Each row can require different corrections.");
    const rr=bounds.counts.any_rise;
    note(host,rr.eligible?"The minimum across V falls requires "+rr.min_changed_at_min+" changed eye-visits. Across the possible histories, "+
        minmax(rr.min_animals,rr.max_animals)+" animals contribute. A correction can move an apparent rise into another week.":"No eligible V falls with both imaging grades observed at both visits.");
    if (x.both[1]===1)att(host,"p","One animal accounts for all measured paired grade changes. The records cannot demonstrate replication across animals.","warning");
  }
  let serial=0, first=true;
  function invalidate(msg){
    serial++;
    el("error").hidden=true;
    set("error","");set("msg",msg||"");
    set("dataBadge",get("fixture")==="own"?"Local input":"Fictional");
    el("answer").replaceChildren();
    note(el("answer"),msg||"Choose a source and select Check records.");
  }
  async function checkRecords(){
    invalidate("Checking…");
    const ticket=serial, source=get("fixture");
    const params=["schedule","vd","sr","ed"].map(get);
    let text;
    try{
      if(source==="own"){
        const f=el("csv").files[0];
        if(!f) throw new Error("Select a local CSV first.");
        if(!params[0])throw new Error("Enter the original scheduled visit labels, separated by commas.");
        if(f.size>5000000) throw new Error("The file is larger than 5,000,000 bytes.");
        let bytes;
        try { bytes=new Uint8Array(await f.arrayBuffer()); }
        catch { throw new Error("Could not read the selected file."); }
        if(ticket!==serial) return;
        if(bytes.some(v=>v>127)) throw new Error("Use only ASCII characters, without a byte-order mark.");
        text=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(bytes);
      }else{
        text=tables.example[source];
      }
      const report=window.sameEyeAudit(text,...params);
      const bounds=window.sameEyeUncertainty(text,...params,get("hd"),get("rg"));
      const follow=window.sameEyePersistence(text,...params);
      if(ticket!==serial) return;
      const missing=window.sameEyeMissing(text,...params);
      drawAudit(report,bounds,follow,missing,source);
      set("msg","Checked locally. No file sent.");
    }catch(e){
      if(ticket!==serial) return;
      invalidate("No results. Check the format and settings.");
      set("error",e instanceof Error?e.message:"Input could not be checked.");
      el("error").hidden=false;
    }
  }
  function reset(){
    for(const [id,value] of Object.entries({fixture:"persistence",csv:"",schedule:"0,7,14",vd:"1",sr:"1",ed:"20",hd:"1",rg:"0"})) el(id).value=value;
    el("local").hidden=true;
    first=false;invalidate("Cleared. Choose a source and select Check records.");
  }
  function activate(next){
    for(const b of document.querySelectorAll("nav button")){
      const on=b.dataset.view===next;
      el(b.dataset.view).hidden=!on;
      b.setAttribute("aria-pressed",String(on));
    }
    if(next==="region")regional();
    if(next==="audit"&&first){first=false;checkRecords();}
  }
  for(const b of document.querySelectorAll("nav button")) b.addEventListener("click",()=>activate(b.dataset.view));
  for(const [ids,fn] of [[["budget","law"],visible],[["matchWeek","matchMouse"],eyeMatch],[["band","loss","px","fund"],thickness],
                         [["ratio","sat","slope","err"],light],
                         [["share","increase","startSat","power","noise","other"],regional]]){
    for(const id of ids) el(id).addEventListener("input",fn);
    fn();
  }
  el("compute").addEventListener("click",checkRecords);
  el("clear").addEventListener("click",reset);
  el("fixture").addEventListener("change",()=>{
    const own=get("fixture")==="own";
    el("csv").value="";
    el("local").hidden=!own;
    if(own){el("schedule").value="";invalidate("Choose a local file and enter the original scheduled visits.");}
    else {el("schedule").value="0,7,14";checkRecords();}
  });
  for(const id of ["csv","schedule","vd","sr","ed","hd","rg"]){
    el(id).addEventListener(id==="csv"?"change":"input",()=>invalidate("Inputs changed. Select Check records to recalculate."));
  }
  window.addEventListener("resize",()=>{ if(!el("region").hidden)regional(); });
  window.addEventListener("pagehide",reset);
  activate("vis");
}());
