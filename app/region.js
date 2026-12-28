function regional(){
    const w=+get("share")/100, q=1+(+get("increase")/100), s=+get("startSat")/100;
    const n=+get("power"), e=+get("noise")/100, outside=+get("other")/100;
    const z=Math.pow(q,n), gain=z/(1-s+s*z);
    const a=(1-w)*outside, lo=(1-e)/(1+e), hi=gain/lo;
    const hidden=Math.max(0,Math.min(1,((hi-1)/hi+a)/w));
    const forced=((hi-.8)/hi+a)/w;
    const low=x=>Math.max(0,lo*(1-w*x-a)), high=x=>hi*(1-w*x+a);
    const panel=el("maxHidden");
    panel.replaceChildren();
    metric(panel,percent(hidden),"Largest modeled regional loss that could still yield the initial whole-eye amplitude.");
    set("force",forced>1+1e-12?
        "Even total loss in this region would not guarantee a 20% global fall.":
        "A local loss of at least about "+percent(Math.min(1,forced))+" guarantees a 20% global fall in this model.");
    set("reverse","At complete local loss the global response could range from "+percent(low(1))+" to "+
        percent(high(1))+" of baseline. "+(low(1)>.8+1e-12?
          "A measured drop of 20% would rule out this entire scenario.":
          "A 20% or larger drop is possible at some settings."));
    const host=el("graphic");
    host.replaceChildren();
    const svg=(parent,name,attrs,label)=>{
      const item=document.createElementNS("http://www.w3.org/2000/svg",name);
      for(const [k,v] of Object.entries(attrs))item.setAttribute(k,String(v));
      if(label!==undefined)item.textContent=label;
      parent.append(item);return item;
    };
    const width=Math.max(225,Math.round(host.clientWidth||480)),gap=width<330?44:50;
    const height=289,x=t=>gap+(width-gap-19)*t;
    const scale=Math.max(1.2,Math.ceil(high(0)*5+0.03)/5);
    const y=t=>29+(height-85)*(1-t/scale);
    const root=svg(host,"svg",{viewBox:"0 0 "+width+" "+height,width:"100%",height,role:"img",
      "aria-label":"Modeled full-field amplitude versus regional loss. Up to "+percent(hidden)+" local loss can yield a flat recording."});
    const addLine=(x0,y0,x1,y1,stroke,wt,dash="")=>{
      svg(root,"line",{x1:x0,y1:y0,x2:x1,y2:y1,stroke,"stroke-width":wt,"stroke-dasharray":dash});
    };
    const label=(u,v,t,anchor="middle",ink="var(--quiet)",size=12)=>
      svg(root,"text",{x:u,y:v,"text-anchor":anchor,fill:ink,"font-size":size},t);
    label(1,15,"Full-field response (% of baseline)","start","var(--quiet)",13);
    for(const i of [0,.4,.8,1,scale]){
      if(i!==1&&i!==.8)addLine(x(0),y(i),x(1),y(i),"var(--rule)",1);
      label(x(0)-8,y(i)+4,Math.round(100*i)+"%","end",i===1?"var(--ink)":"var(--quiet)");
    }
    const tick=width<365?[0,.5,1]:[0,.25,.5,.75,1];
    for(const j of tick)label(x(j),height-35,Math.round(100*j)+"%");
    label((x(0)+x(1))/2,height-6,"Regional loss","middle","var(--quiet)",13);
    const vertices=[[0,low(0)],[1,low(1)],[1,high(1)],[0,high(0)]];
    svg(root,"polygon",{points:vertices.map(([u,v])=>x(u)+","+y(v)).join(" "),fill:"#9fd7ca","fill-opacity":.60});
    for(const f of [low,high])addLine(x(0),y(f(0)),x(1),y(f(1)),"var(--sea)",1.7);
    addLine(x(0),y(1),x(1),y(1),"var(--ink)",1.5);
    addLine(x(0),y(.8),x(1),y(.8),"var(--signal)",1.5,"6 5");
    addLine(x(hidden),y(1),x(hidden),y(0),"var(--ink)",1,"2 4");
    svg(root,"circle",{cx:x(hidden),cy:y(1),r:5.4,fill:"var(--ink)"});
  }
