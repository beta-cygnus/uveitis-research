'use strict';
// Group-mean feasibility for positive conventional amplitudes and signed b-a.
// Reduced fractions keep equality, endpoint saturation and zero exact.
const WaveCheck = (() => {
  function q(n,d=1n) {
    if (!d) throw Error('Undefined ratio');
    if (d<0n) { n=-n; d=-d; }
    let a=n<0n?-n:n,b=d;
    while (b) {const prev=b;b=a%b;a=prev;}
    return {n:n/a,d:d/a};
  }
  function parse(s) {
    if((typeof s!=='string' && typeof s!=='number') || (typeof s==='number'&&!Number.isFinite(s))) throw Error('Expected a decimal number.');
    s=String(s).trim();
    if (s.length>32 || !/^(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)$/.test(s))
      throw Error('Use a nonnegative decimal with a period and up to 32 characters.');
    const [i,f='']=s.split('.');
    return q(BigInt(i+f),10n**BigInt(f.length));
  }
  const neg=a=>q(-a.n,a.d), plus=(a,b)=>q(a.n*b.d+b.n*a.d,a.d*b.d);
  const minus=(a,b)=>plus(a,neg(b)), mul=(a,b)=>q(a.n*b.n,a.d*b.d);
  const div=(a,b)=>q(a.n*b.d,a.d*b.n), abs=a=>a.n<0n?neg(a):a;
  const cmp=(a,b)=>{const d=a.n*b.d-b.n*a.d;return d<0n?-1:d>0n?1:0;};
  const max=(a,b)=>cmp(a,b)>0?a:b, min=(a,b)=>cmp(a,b)<0?a:b;
  const fraction=a=>a.d===1n?String(a.n):a.n+'/'+a.d;
  const zero=q(0n),one=q(1n);
  function show(a,places=2) {
    if (!a)return '—';
    const k=10n**BigInt(places);
    const t=(abs(a).n*k*2n+a.d)/(a.d*2n);
    const digits=String(t).padStart(places+1,'0');
    const num=places?digits.slice(0,-places)+'.'+digits.slice(-places):digits;
    if (!t && a.n!==0n){
      const edge=places?'0.'+'0'.repeat(places-1)+'1':'1';
      return a.n<0n?'between −'+edge+' and 0':'<'+edge;
    }
    return (a.n<0n?'−':'')+num;
  }
  function cross(l,r) {
    // a x + b y = c
    const det=minus(mul(l[0],r[1]),mul(r[0],l[1]));
    if(!det.n)return null;
    return [div(minus(mul(l[2],r[1]),mul(r[2],l[1])),det),
            div(minus(mul(l[0],r[2]),mul(r[0],l[2])),det)];
  }
  const evalAt=(line,x,y)=>minus(plus(mul(line[0],x),mul(line[1],y)),line[2]);
  const wave=(r,i)=>minus(r[i+1],r[i]);
  const form=(R,V,i)=>[neg(R[i+2]),V[i+2],minus(V[i],R[i])];
  function inputs(r,v,g) {
    if (!Array.isArray(r)||!Array.isArray(v)||r.length!==4||v.length!==4)
      throw Error('Each group needs four positive wave amplitudes.');
    const R=Array.from(r,parse),V=Array.from(v,parse),G=parse(g);
    if(R.concat(V).some(a=>a.n<=0n))throw Error('Enter positive wave magnitudes in µV.');
    if(cmp(G,one)<0)throw Error('The gain ceiling must be at least 1.');
    return [R,V,G];
  }
  function contrasts(r,v,g) {
    const [R,V]=inputs(r,v,g);
    const a=minus(minus(V[2],V[0]),minus(R[2],R[0]));
    const b=minus(minus(V[3],V[1]),minus(R[3],R[1]));
    return [a,b,minus(b,a)];
  }
  function solve(r,v,g,shared=false) {
    if(typeof shared!=='boolean')throw Error('Expected a Boolean gain mode.');
    const [R,V,G]=inputs(r,v,g),L=div(one,G);
    const lr=min(R[2],R[3]),lv=min(V[2],V[3]);
    const p=[neg(wave(R,2)),wave(V,2),minus(wave(V,0),wave(R,0))];
    const z=form(R,V,1),same=[one,neg(one),zero];
    const edges=[[one,zero,L],[one,zero,G],[zero,one,L],[zero,one,G],
      p,z,same,[minus(z[0],lv),minus(z[1],lv),z[2]],
      [plus(z[0],lr),plus(z[1],lr),z[2]]];
    // Fix signs and the active nonnegative bound. On each resulting piece
    // U is linear-fractional with positive denominator. Check every vertex.
    let best=null;
    for(let i=0;i<edges.length;i++)for(let j=0;j<i;j++) {
      const hit=cross(edges[i],edges[j]); if(!hit)continue;
      const [x,y]=hit;
      if(cmp(min(x,y),L)<0 || cmp(max(x,y),G)>0 ||
         evalAt(p,x,y).n || (shared && cmp(x,y)))continue;
      const m=evalAt(z,x,y);
      let uV=div(m,plus(x,y)),uR=neg(uV);
      if(cmp(uV,lv)>0){uV=lv;uR=div(minus(mul(y,uV),m),x);}
      if(cmp(uR,lr)>0){uR=lr;uV=div(plus(m,mul(x,uR)),y);}
      const U=max(abs(uR),abs(uV));
      if(best && cmp(U,best.U)>=0)continue;
      const delta=[];
      for(let k=0;k<2;k++){
        const rr=mul(x,minus(R[k+2],uR)),vv=mul(y,minus(V[k+2],uV));
        if(rr.n<0n || vv.n<0n || cmp(minus(rr,R[k]),minus(vv,V[k])))
          throw Error('Internal consistency check failed.');
        delta.push(minus(rr,R[k]));
      }
      best={U,uR,uV,gR:div(one,x),gV:div(one,y),delta};
    }
    return best;
  }
  return {solve,parse,show,fraction,cmp,contrasts,minus,plus,mul,div,q,neg,min,max,one,zero,abs};
})();
if(typeof module!=='undefined' && module.exports)module.exports=WaveCheck;
