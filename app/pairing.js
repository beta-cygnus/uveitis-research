function eyeMatch() {
    const week=Number(get("matchWeek")), mouse=Number(get("matchMouse"));
    const first=week||1, last=week||11;
    const out=el("matchOutput"), detail=el("matchGrades"), summary=el("matchTotals");
    out.replaceChildren(); detail.replaceChildren(); summary.replaceChildren();
    const split=(t,eye)=>Math.floor((t+eye)/2);
    const rows=[];
    let n=0, d=0, r=0, before=0, after=0;
    for(const [i, [v,s]] of tables.bilateral.entries()) {
      for(let t=first;t<=last;t++) {
        for(const j of [0,1]) {
          const k=(mouse===i+1)?1-j:j;
          const V=split(v[t-1],j), vNext=split(v[t],j);
          const S=split(s[t-1],j), sNext=split(s[t],j);
          const T=split(s[t-1],k), tNext=split(s[t],k);
          const falling=V>vNext;
          n++;
          d+=Number(falling);r+=Number(sNext>S);
          before+=Number(falling&&sNext>S);after+=Number(falling&&tNext>T);
          if((week||i+1===(mouse||1))) rows.push([week?"M"+(i+1)+(j?" B":" A"):t+"–"+(t+1)+(j?" B":" A"),
            V+"→"+vNext,S+"→"+sNext,T+"→"+tNext]);
        }
      }
    }
    att(summary,"strong",r+" of "+n);
    att(summary,"span","eye intervals show a structural rise in either assignment. Both have "+d+" vitreous declines.");
    const comparable=Boolean(d&&n-d), signed=a=>a*n-r*d;
    const delta=a=>{
      if(!comparable)return "Unavailable";
      const v=signed(a);
      return (v>0?"+":v<0?"−":"")+(100*Math.abs(v)/(d*(n-d))).toFixed(2);
    };
    const frac=(a,b)=>b?a+"/"+b:"—";
    const line=(label,a)=>[label,frac(a,d),frac(r-a,n-d),delta(a)];
    const second=mouse?"M"+mouse+" exchanged":"No exchange";
    table(out,["Match","V fell","V did not fall","Difference"],
      [line("Initial",before),line(second,after)],"Rises / eye intervals. Difference in percentage points.");
    const reversal=signed(before)*signed(after)<0;
    const title=!comparable?"One comparison group is empty.":reversal?"The direction reverses.":before===after?
      "The comparison stays the same.":"The comparison changes without reversing direction.";
    const msg=att(out,"p",undefined,"math");
    att(msg,"strong",title);
    att(msg,"span",!comparable?" No difference can be calculated.":before===after?
      " The same number of rises coincide with vitreous declines.":Math.abs(after-before)===1?" One rise moves between groups. The total stays fixed.":" The total stays fixed as rises move between groups.");
    table(detail,["Eye","V","Initial S","Second S"],rows,
      (week?"Six mice":"M"+(mouse||1)+" only, weeks shown first")+". V is vitreous grade. S is fundus structural grade.");
  }
