'use strict';
// Exact per-date errors for paired R and V eye profiles. Baseline h = 1.
// E minimizes the peak-only discrepancy. D is sufficient for the chosen h
// before checking corrected amplitude signs. No constrained optimum is implied.
const PeakThreshold = (()=>{
  const node=typeof module!=='undefined' && module.exports;
  const W=node ? require('../core.js') : WaveCheck;
  const Eyes=node ? require('../profiles.js') : EyeCheck;
  const {one,zero,plus,minus,mul,div,neg,abs,cmp,parse}=W;
  function requireCheck(ok){
    if(!ok)throw Error('Peak correction failed its exact consistency check.');
  }

  function assign(blocks,baseline,L,H){
    // Numerator = sum c_j h_j - baseline. If attainable, choose its exact
    // zero by interpolation between minimizing and maximizing assignments.
    let low=neg(baseline), high=neg(baseline);
    for(const b of blocks){
      b.lo=b.c.n===0n ? one : b.c.n>0n ? L : H;
      b.hi=b.c.n===0n ? one : b.c.n>0n ? H : L;
      low=plus(low,mul(b.c,b.lo));
      high=plus(high,mul(b.c,b.hi));
    }
    if(low.n<=0n && high.n>=0n){
      const t=cmp(low,high) ? div(neg(low),minus(high,low)) : zero;
      for(const b of blocks)b.h=plus(b.lo,mul(t,minus(b.hi,b.lo)));
      return zero;
    }

    // Fixed sign. At the minimum ratio r, minimizing numerator - r*denom
    // assigns H exactly where signed c_j/mass_j < r. A tie can stay at L.
    const sign=low.n>0n ? one : neg(one);
    let num=neg(mul(sign,baseline)), den=zero;
    for(const b of blocks){
      b.cost=mul(sign,b.c);
      b.rate=div(b.cost,b.mass);
      num=plus(num,mul(b.cost,L));
      den=plus(den,mul(b.mass,plus(one,L)));
    }
    blocks.sort((a,b)=>cmp(a.rate,b.rate));
    let best=div(num,den), count=0;
    const step=minus(H,L);
    for(let i=0;i<blocks.length;i++){
      const b=blocks[i];
      num=plus(num,mul(b.cost,step));
      den=plus(den,mul(b.mass,step));
      const candidate=div(num,den);
      if(cmp(candidate,best)<0){best=candidate;count=i+1;}
    }
    blocks.forEach((b,i)=>{b.h=i<count ? H : L;});
    return best;
  }

  function solve(prep,G,mode){
    if(!Eyes.MODES.includes(mode) || !prep.arms.R || !prep.arms.V)
      throw Error('Use two groups and a listed gain assignment.');
    if(cmp(G,one)<0)throw Error('Set the gain ceiling to at least 1.');
    const L=div(one,G), index=new Map();
    const rows=prep.data.map(r=>{
      const key={common:'*',group:r.g,animal:r.id,eye:r.eye}[mode];
      if(!index.has(key))index.set(key,{mass:zero,c:zero});
      const block=index.get(key);
      block.mass=plus(block.mass,r.w);
      block.c=plus(block.c,mul(r.signW,r.p));
      return {r,block};
    });
    const E=assign([...index.values()],prep.target[1],L,G);
    let den=zero, peak=zero, depth=zero;
    for(const {r,block:{h}} of rows){
      requireCheck(cmp(h,L)>=0 && cmp(h,G)<=0);
      const [a0,b0,a1]=r.vals;
      den=plus(den,mul(r.w,plus(one,h)));
      peak=plus(peak,mul(r.signW,minus(mul(h,r.p),minus(b0,a0))));
      depth=plus(depth,mul(r.signW,minus(mul(h,a1),a0)));
    }
    const e=div(peak,den), u=div(depth,den), D=abs(u);
    requireCheck(cmp(abs(e),E)===0);
    let positive=true, negativeP=false, residualA=zero, residualB=zero;
    for(const {r,block:{h}} of rows){
      const [a0,b0,a1,b1]=r.vals, w=r.signW;
      const e1=w.n>0n ? e : neg(e), e0=neg(e1);
      const u1=w.n>0n ? u : neg(u), u0=neg(u1);
      // Subtract both errors at their measurement scale before multiplying by h.
      const A0=minus(a0,u0), B0=minus(minus(b0,u0),e0);
      const A1=mul(h,minus(a1,u1)), B1=mul(h,minus(minus(b1,u1),e1));
      if([a0,b0,a1,b1,A0,B0,A1,B1].some(v=>v.n<=0n))positive=false;
      if(cmp(B0,A0)<0 || cmp(B1,A1)<0)negativeP=true;
      residualA=plus(residualA,mul(w,minus(A1,A0)));
      residualB=plus(residualB,mul(w,minus(B1,B0)));
    }
    requireCheck(residualA.n===0n && residualB.n===0n);
    return {E,D,positive,negativeP,verified:true};
  }

  function evaluate(rows,g){
    const prep=Eyes.prepare(rows), G=parse(g);
    return Object.fromEntries(Eyes.MODES.map(mode=>[mode,solve(prep,G,mode)]));
  }
  return {evaluate,solve};
})();
if(typeof module!=='undefined' && module.exports)module.exports=PeakThreshold;
