/* A one-window report. Do not display file paths or individual records. */
(() => {
  "use strict";
  const el=id=>document.getElementById(id);
  function n(tag,text,cls){
    const a=document.createElement(tag);
    if(text!==undefined)a.textContent=text;
    if(cls)a.className=cls;
    return a;
  }
  const cols=["roster","scores","views","erg"];
  for(const [j,name] of cols.entries()){
    const div=n("div"), lab=n("label",["Eye roster","Original scores","Field reviews · optional","ERG records · optional"][j]);
    const input=n("input");
    input.type="file";input.id="read-"+name;input.accept=".csv,text/csv";
    input.autocomplete="off";lab.htmlFor=input.id;
    div.append(lab,input);
    el("labFiles").append(div);
  }
  for(const id of ["minS","minV"])for(let k=1;k<=4;k++)
    el(id).add(new Option(k+(k===1?" grade":" grades"),String(k)));
  function makeTable(title,labels,rows,emphasis=-1){
    const t=n("table");
    t.setAttribute("aria-label",title);
    const h=t.createTHead().insertRow(), body=t.createTBody();
    for(const name of labels){
      const th=n("th",name);th.scope="col";h.append(th);
    }
    rows.forEach(([name,...data],i)=>{
      const tr=body.insertRow(), th=n("th",name);
      th.scope="row";tr.append(th,...data.map(x=>n("td",x)));
      if(i===emphasis)tr.className="highlight";
    });
    if(labels.length===2)t.className="collapsed";
    return t;
  }
  const table=(title,items,i)=>makeTable(title,["Requirement","Eyes","Animals"],items.map(([l,a])=>[l,...a]),i);
  const range=vals=>vals?vals.map(v=>v.replace(/^-/,"−")).join(" to "):"Unavailable";
  const rate=g=>g.n?range([g.lower,g.upper]):"Unavailable";
  const detail=(label,...parts)=>{
    const d=n("details");d.append(n("summary",label),...parts);return d;
  };
  const result=el("cohortOutput");
  function render(d,local){
    const t=d.fundus.stable, v=d.vitreous.fall, s=d.sensitivity;
    const out=n("section",undefined,"paper");
    out.id="studyResults";
    const source=local?"LOCAL RECORDS":"FICTIONAL EXAMPLE";
    out.append(n("p",source+"   /   DAYS "+d.days.join(" → "),"eyebrow"+(local?"":" sample")),
      n("h2","Unchanged four-component total"),
      n("p","The original roster includes "+d.roster[0]+(d.roster[0]===1?" eye":" eyes")+" from "+d.roster[1]+(d.roster[1]===1?" animal.":" animals.")+" Each row adds a requirement. Count an animal once per row.","tagline"),
      table("Successive requirements with an unchanged total",[
        ["Same total at both visits",t.roster],["Also matching clear fields",t.clear_pairs],
        ["Also a structural rise",t.clear_rises],
        ["Also corroborated by both readers",t.corroborated],["Also a vitreous fall",t.also_v_fall],
        ["Also comparable ERG recordings",t.qualified_on_v],["Also an ERG fall at threshold",t.all_three]],3));
    if(t.roster[0])out.append(n("p","Before field checks, "+t.recorded_rise[0]+" of "+t.roster[0]+" stable pairs had higher structural grades. The matched clear subset includes "+t.clear_rises[0]+" such rises among "+t.clear_pairs[0]+" pairs.","help"));
    if(!t.roster[0])out.append(n("p","No eligible stable pair. A zero here cannot be interpreted as evidence of agreement."));
    else if(!t.clear_pairs[0])out.append(n("p","No stable pair has verified matching clear fields. This comparison is unavailable."));
    else if(!t.corroborated[0] && t.recorded_rise[0])out.append(n("p","No recorded rise in this group has full corroboration. Check which views and readings were unavailable."));
    else if(!t.recorded_rise[0])out.append(n("p","No recorded structural rise reached the threshold among eyes with stable totals."));
    else out.append(n("p","A stable total can coexist with a higher structural grade. Check the original matched fields before changing a report. A grade change alone cannot date an injury."));
    const coverage = detail("Did the field become easier to grade?",
      n("p","Compare only matching acquisitions and regions. Impaired means partial or lost. A rise in a newly clear field may reflect improved visibility. A grade on a field independently marked lost needs a source check."));
    const filter=n("label","Select the total and its direction"), scope=n("select"), target=n("div");
    filter.htmlFor=scope.id="coverageGroup";
    for(const [name,label] of [["fundus","Four components"],["without_structure","Without structure"]])
      for(const dir of ["stable","lower","higher","unknown"])
        scope.add(new Option(label+" · "+dir, name+" "+dir));
    target.setAttribute("aria-live","polite");
    function showCoverage(){
      const [name,dir]=scope.value.split(" "), g=d[name][dir];
      const row=(key,label)=>{
        const all=g[key+"_pairs"][0], known=g[key+"_structural_pairs"][0], higher=g[key+"_rises"][0];
        return [label, all, known?higher+" / "+known:"—"];
      };
      const shown=makeTable("Visibility and structural grades",["Field change","Pairs","Rises / graded"],[
        row("clear","Clear at both visits"),row("impaired_to_clear","Impaired to clear"),
        row("clear_to_impaired","Clear to impaired")]);
      shown.className="wideNumbers";
      const covered=g.clear_pairs[0]+g.impaired_to_clear_pairs[0]+g.clear_to_impaired_pairs[0];
      target.replaceChildren(shown,n("p","Of "+g.roster[0]+" eyes in this row, "+(g.roster[0]-covered)+
        " lack one of these three field comparisons. The last column counts recorded rises among eyes with both structural grades. A dash indicates no graded pair. Only two clear views can support masked corroboration.","help"));
    }
    scope.addEventListener("change",showCoverage);
    filter.append(scope);
    coverage.append(filter,target);
    showCoverage();
    const qc=n("section",undefined,"paper"), vER=v.recording_on_corroborated;
    const tested=vER.drop[0]+vER.no_drop[0], all=v.corroboration.yes[0];
    qc.append(n("p","ALL TOTAL DIRECTIONS","eyebrow"),n("h2","How much functional evidence is available?"),
      n("p","This comparison includes higher, lower, stable and unknown totals. A missing recording cannot confirm or rule out a decline."),
      table("Evidence in eyes with a vitreous fall",[
         ["Vitreous fall",v.roster],["Also a recorded structural rise",v.recorded_rise.yes],
         ["Also corroborated",v.corroboration.yes],
         ["Also a qualified ERG fall",vER.drop]]),
      n("p",all?"Comparable ERG pairs were available for "+tested+" of "+all+" qualifying structural changes. The number without a comparable ERG pair was "+(all-tested)+".":"No eye passes both the vitreous and corroborated structural criteria.","note"));
    const sens=n("section",undefined,"paper");
    const clearRate=q=>{
      const tally=q.clear_structural, num=tally.yes[0], total=num+tally.no[0];
      return total?num+" / "+total:"Unavailable";
    };
    sens.append(n("p","SENSITIVITY TO UNRESOLVED REVIEWS","eyebrow"),n("h2","Could the comparison change direction?"),
      makeTable("Complete clear comparisons",["Recorded structural rises in matched clear fields","Eyes with a rise / graded eyes"],[
        ["Vitreous fall",clearRate(v)],["Other measured eyes",clearRate(d.vitreous.other)]]),
      n("p","For corroboration, allow each unresolved structural review to fail or pass. Use all eyes with measured vitreous grades. These fractions describe uncertainty about the records."),
      makeTable("Corroborated structural rises under review uncertainty",["Comparison","Review bounds"],[
        ["With vitreous fall ("+s.fall.n+")",rate(s.fall)],
        ["Other measured eyes ("+s.other.n+")",rate(s.other)],
        ["Difference, fall minus other",range(s.risk_difference)],
        ["Omit one animal at a time",range(s.omit_animal_envelope)]],2));
    let message="The comparison requires measured eyes in both groups.";
    if(s.risk_difference){
      const [lo,hi]=s.risk_difference.map(q=>Number(q.split("/")[0]));
      message=lo<0 && hi>0?"The bounds span both directions. They allow every unresolved review to pass or fail, even if some grades rule that out.":
        lo>0 || hi<0?"The sign holds across these possible review outcomes. Check whether removing one animal changes it.":
        "The range includes a tie. A strict difference is not required.";
    }
    sens.append(n("p",message+" "+d.vitreous.unknown.roster[0]+(d.vitreous.unknown.roster[0]===1?" eye lacks":" eyes lack")+" a vitreous pair. "+s.omit_animal_unavailable+" of "+s.omit_animal_total+" deletions leave an empty group.","note"));
    const allGroups=Object.values(d.vitreous);
    const qcRows=(key,names)=>Object.entries(names).map(([k,label])=>[label,allGroups.reduce((a,g)=>a+g[key][k][0],0)]);
    const reading=detail("Which records could not be compared?",
        n("p","Missing source rows across both dates include "+d.absent_rows.scores+" grade, "+d.absent_rows.views+" view and "+d.absent_rows.erg+" ERG rows. These are visits. Each table below counts eyes."),
        makeTable("Field coverage",["Field assessment","Eyes"],qcRows("views",{
          clear:"Clear matched fields",partial_to_clear:"Partial to clear",clear_to_partial:"Clear to partial",
          both_partial:"Two partial views",lost:"Lost field",mismatched_scan:"Image keys differ",unmatched_field:"Regions unmatched",missing:"Missing view or scan"})),
        makeTable("Reader assessment",["Readers","Eyes"],qcRows("readers",{
          both_rise:"Both see a rise",split:"Readers disagree",neither:"Neither sees a rise",unmasked:"Masking unverified",
          incomplete:"Incomplete assessment",not_comparable:"Fields cannot be used"})),
        makeTable("Function assessment",["ERG comparison","Eyes"],qcRows("recordings",{
          drop:"Qualified fall",no_drop:"Below threshold",poor:"Poor recording",other_endpoint:"Other endpoint",
          quality_unknown:"Quality unknown",nonrecordable:"Non-recordable response",
          zero_baseline:"Zero baseline",missing:"Missing recording"})),
        n("p","Source loss code 5 occurs in "+d.source_code_5[0]+" eyes. The independent view assessment records a loss in "+d.independent_view_loss[0]+". Check the causes in the source. No automatic relabeling is performed."));
    const traces=detail("Was the ERG measured or non-recordable?",
      n("p","Each count is one original recording row at a visit, across all endpoints. Technical quality and recordability are separate. A non-recordable response has no numerical amplitude. It cannot establish a 100% fall."));
    const traceRows=[];
    for(const [status,caption] of [["measured","Measured"],["nonrecordable","Non-recordable"],["unavailable","No verdict"]]){
      for(const [q,label] of [["good","accepted"],["poor","poor quality"],["unknown","unknown quality"]]){
        if(status==="unavailable" && q==="good")continue;
        traceRows.push([caption+" · "+label, ...d.trace_status.map(v=>v[status][q])]);
      }
    }
    traceRows.push(["No recording row",...d.trace_status.map(v=>d.roster[0]-
        Object.values(v).flatMap(t=>Object.values(t)).reduce((a,b)=>a+b,0))]);
    const traceTable=makeTable("Recordability and technical quality",["Recording",...d.days.map(k=>"Day "+k)],traceRows);
    traceTable.className="wideNumbers";
    traces.append(traceTable);
    const cross=detail("Compare all totals and exclude the structural component",
        n("p","Each entry gives corroborated structural rises over all eyes in the row. Removing structure from the sum can move an eye between rows. A dash indicates an empty denominator."),
        makeTable("Component sensitivity",["Direction","Four","Other three"],
        ["lower","stable","higher","unknown"].map(k=>[k.charAt(0).toUpperCase()+k.slice(1),...[d.fundus[k],d.without_structure[k]].map(g=>g.roster[0]?g.corroborated[0]+"/"+g.roster[0]:"—")])));
    const info=n("p","Thresholds require vitreous down "+d.rules.v_drop+", structure up "+d.rules.s_rise+" and ERG down "+d.rules.erg_drop+"%. These settings are exploratory. Keep small counts private.","help");
    result.replaceChildren(out,info,coverage,qc,sens,reading,traces,cross);
  }
  let ticket=0;
  const isLocal=()=>el("source").value==="local";
  function invalidate(){
    ticket++;
    result.replaceChildren();
    el("runReview").disabled=false;
  }
  function fail(text){
    const e=n("p",text);
    e.setAttribute("role","alert");
    result.replaceChildren(e);
  }
  async function run(){
    invalidate();
    const current=ticket, local=isLocal();
    const input=el("minE").value;
    if(!/^(100|[1-9][0-9]?)$/.test(input)){fail("Choose an ERG fall of 1–100%, in whole percent.");return;}
    const days=local?[el("before").value,el("after").value]:["7","14"];
    const files=local?{}:project.sample;
    const endpoint=el("ampCode").value;
    if(local){
      el("runReview").disabled=true;
      try{
        for(const name of cols){
          const f=el("read-"+name).files[0];
          if(!f)continue;
          if(f.size>6000000){fail("One file exceeds 6,000,000 bytes.");return;}
          files[name]=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(await f.arrayBuffer());
          if(current!==ticket)return;
        }
      }catch{
        if(current===ticket)fail("A file could not be read. Use an unquoted ASCII CSV with the exact header.");
        return;
      }finally{
        if(current===ticket)el("runReview").disabled=false;
      }
    }
    if(current!==ticket)return;
    let d;
    try{d=WindowReport.report(files,days,endpoint,Number(el("minV").value),Number(el("minS").value),Number(input));}
    catch(e){fail(e.message);return;}
    render(d,local);
  }
  function reset(){
    invalidate();
    const local=isLocal();
    el("fileArea").hidden=el("dates").hidden=!local;
    for(const name of cols)el("read-"+name).value="";
    el("before").value=el("after").value="";
    el("ampCode").readOnly=!local;
    el("ampCode").value=local?"":"DARK_B";
    el("minV").value=el("minS").value="1";
    el("minE").value="20";
    if(!local)run();
  }
  const change=()=>isLocal()?invalidate():run();
  for(const id of ["minV","minS"])el(id).onchange=change;
  for(const id of ["ampCode","before","after","minE"])el(id).oninput=change;
  for(const name of cols)el("read-"+name).onchange=invalidate;
  el("source").onchange=reset;
  el("forget").onclick=reset;
  el("runReview").onclick=run;
  for(const b of document.querySelectorAll("nav button"))b.addEventListener("click",()=>{
    if(b.dataset.page!=="cohort" && isLocal())reset();
  });
  window.addEventListener("pagehide",()=>{if(isLocal())reset();});
  reset();
})();
