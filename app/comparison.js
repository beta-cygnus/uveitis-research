function comparison(host,report,later){
    att(host,"h4","Compare one scheduled pair");
    note(host,"Choose the prespecified interval and visibility group. Recheck retinal landmarks in the original archive. This page can verify matching labels only.");
    const pick=att(host,"div",undefined,"twocol");
    function choices(id,title,labels){
      const wrap=att(pick,"div");
      att(wrap,"label",title).htmlFor=id;
      const control=att(wrap,"select");
      control.id=id;
      for(const [key,label] of labels)control.add(new Option(label,String(key)));
      return control;
    }
    const visit=choices("visitPair","Visits",report.by_window_view.map((w,i)=>[i,w.start+" → "+w.end]));
    const view=choices("visitView","Visibility",[["clear","Clear → clear"],["improved","Partial → clear"],
      ["partial","Partial → partial"],["worsened","Clear → partial"]]);
    const target=att(host,"div");
    target.id="selectedWindow";
    target.setAttribute("aria-live","polite");
    function describe(){
      target.replaceChildren();
      const i=+visit.value;
      const w=report.by_window_view[i], g=w.by_visibility[view.value];
      const all=report.by_interval[i].counts;
      note(target,"Across all views in this interval, "+all.scheduled[0]+" scheduled, "+
        all.imaging_missing[0]+" missing, "+all.ungradable[0]+" ungradable, "+
        all.v_blank[0]+" lacking V after those exclusions. "+g.paired[0]+" complete pairs in the selected group.");
      table(target,["Measured V fall","Eligible","S rose"],[
        ["Meets cutoff",pair(g.v_drop),pair(g.both)],
        ["Below cutoff",pair(g.no_v_drop),pair(g.s_rise_no_v_drop)]
      ],"Each entry is eye pairs / distinct animals. The second group includes ties, increases and smaller falls.");
      const a=g.v_drop[0],b=g.no_v_drop[0];
      if(!a||!b){
        att(target,"p","A comparison group is empty. No rate comparison is available for these visits and views.","warning");
      }else{
        note(target,"Structural rise among qualifying falls "+g.both[0]+" of "+a+", versus "+
          g.s_rise_no_v_drop[0]+" of "+b+" in the comparison group. Animals can contribute to both groups.");
      }
      if(g.both[0]){
        note(target,"Of "+g.both[0]+" pairs meeting both grade criteria, "+g.both_assessable[0]+
          " have comparable ERGs, "+g.joint[0]+" meet the electrical fall criterion and "+g.both_unknown[0]+" have unusable or missing comparisons.");
      }
      if(view.value==="clear"&&g.both[0]){
        const f=later.by_interval[i], c=f.counts;
        note(target,f.next===null?"No follow-up visit was scheduled for this pair.":
          "Next scheduled visit "+f.next+" among these clear pairs with both changes. "+
          c.retained[0]+" still elevated, "+c.below[0]+" below criterion, "+
          c.next_missing[0]+" missing, "+c.next_ungradable[0]+" ungradable and "+c.next_partial[0]+" partial. "+
          c.retained[1]+" distinct animals had a confirmed elevation.");
      }
    }
    visit.addEventListener("change",describe);
    view.addEventListener("change",describe);
    describe();
  }
