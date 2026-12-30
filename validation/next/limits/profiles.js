'use strict';
// Two-dimensional support test for a fixed set of measured eye profiles.
const EyeCheck = (()=>{
 const W=typeof module!=='undefined' && module.exports ? require('./core.js') : WaveCheck;
 const {q,parse,abs,minus,plus,mul,div,neg,cmp,min,max,one,zero}=W;
 const MODES=['common','group','animal','eye'];
 const FOUR=['common','background','cohort','cell','animal','eye'];
 const cells=['A0','A1','B0','B1'];
 const header='group,animal,eye,a0,b0,a1,b1';
 const header4='cell,animal,eye,a0,b0,a1,b1';
 function read(text,four=false){
   if(typeof text!=='string'||text.length>200000)throw Error('Use a small plain-text table.');
   const lines=text.replace(/^\uFEFF/,'').trim().split(/\r\n|\r|\n/);
   const sep=lines[0].includes('\t')?'\t':',';
   const fields=lines[0].split(sep).map(s=>s.trim());
   if(fields.length!==7 || (four?header4:header).split(',').some((key,i)=>fields[i]!==key))
     throw Error('Keep the seven column names in the order shown.');
   return lines.slice(1).map(x=>x.split(sep).map(s=>s.trim()));
 }
 function prepare(rows,four=false){
   if(typeof four!=='boolean')throw Error('Select the input design.');
   const groups=four?cells:['R','V'];
   if(!Array.isArray(rows)||rows.length<groups.length||rows.length>256)
     throw Error('Use '+groups.length+' to 256 eye rows with every group represented.');
   const owners=new Map(), identities=new Set(),counts=new Map();
   const n=Object.fromEntries(groups.map(id=>[id,0]));
   const data=rows.map((r,i)=>{
     const issue=s=>{throw Error('Line '+(i+2)+'. '+s);};
     if(!Array.isArray(r)||r.length!==7)issue('Each eye needs exactly seven fields.');
     const [g,id,side,...wave]=r;
     if(!groups.includes(g)||!['L','R'].includes(side))issue(four?'Use A0, A1, B0 or B1, and eye L or R.':'Use group R or V, and eye L or R.');
     if(typeof id!=='string'||!/^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$/.test(id))
       issue('Use a short animal code with letters, digits, hyphens or underscores.');
     const prev=owners.get(id.toUpperCase());
     if(prev && prev.id!==id)issue('Two animal codes differ only by letter case.');
     if(prev && prev.g!==g)issue('An animal cannot be in both groups. Use unique codes.');
     const eye=id+':'+side;
     if(identities.has(eye))issue('Repeated animal and eye. Use one row per eye.');
     identities.add(eye);
     if(!prev)n[g]++;
     owners.set(id.toUpperCase(),{g,id});counts.set(id,(counts.get(id)||0)+1);
     let vals;
     try{vals=wave.map(parse);}catch{issue('Use all four decimal amplitudes in µV.');}
     if(vals.some(x=>x.n<=0n))issue('Every amplitude must be positive.');
     return {g,id,eye,vals};
   });
   if(groups.some(k=>!n[k]))throw Error(four?'Include all four cells. Missing comparators cannot be inferred.':'Both groups must be represented.');
   const arms={};
   for(const g of groups)arms[g]={n:n[g],eyes:0,means:[zero,zero,zero,zero],positive:true};
   const target=[zero,zero];
   for (const row of data){
     const {g,id,vals}=row,arm=arms[g];
     const w=q(1n,BigInt(n[g]*counts.get(id)));
     const signW=['R','A1','B0'].includes(g)?neg(w):w;
     row.w=w;row.signW=signW;arm.eyes++;
     row.p=minus(vals[3],vals[2]);
     if(row.p.n<0n)arm.positive=false;
     for(let j=0;j<4;j++)arm.means[j]=plus(arm.means[j],mul(w,vals[j]));
     target[0]=plus(target[0],mul(signW,vals[0]));
     target[1]=plus(target[1],mul(signW,minus(vals[1],vals[0])));
   }
   for(const [g,arm] of Object.entries(arms)){
     const a=arm.means[2],p=minus(arm.means[3],a);
     arm.D=null;
     if(arm.positive && p.n>0n){
       arm.D=zero;
       for(const r of data)if(r.g===g){
         arm.D=plus(arm.D,mul(r.w,abs(minus(div(r.vals[2],a),div(r.p,p)))));
       }
       arm.D=div(arm.D,q(2n));
     }
   }
   return {data,arms,target,modes:four?FOUR:MODES};
 }
 function blocks(data,U,mode){
   const b=new Map();
   for(const r of data){
     const key={common:'*',group:r.g,background:r.g[0],cohort:r.g[1],cell:r.g,animal:r.id,eye:r.eye}[mode];
     const {vals:[,,a,y],p,signW:w}=r;
     const obj=b.get(key)||{lo:zero,hi:zero,p:zero};
     const l=mul(w,minus(a,min(U,min(a,y)))),h=mul(w,plus(a,U));
     obj.lo=plus(obj.lo,min(l,h));obj.hi=plus(obj.hi,max(l,h));
     obj.p=plus(obj.p,mul(w,p));
     b.set(key,obj);
   }
   return Array.from(b.values());
 }
 // For normal (a,p), support of the sum is the sum of block supports.
 // Both signs are checked. Horizontal edges and through-origin edges
 // include every possible polygon edge, even for segments and points.
 function inside({data,target,modes},G,U,mode){
   if(!modes.includes(mode))throw Error('Unknown gain assignment.');
   if(cmp(G,one)<0 || U.n<0n)throw Error('Check the limits.');
   return supportInteger(blocks(data,U,mode),target,G);
 }
// All signs and equalities are preserved by multiplying vectors by one denominator.
function supportInteger(B,target,G){
  function lcm(x,y){
    if(x%y===0n)return x;
    let a=x,b=y;
    while(b){const t=a%b;a=b;b=t}
    return (x/a)*y;
  }
  let d=lcm(target[0].d,target[1].d);
  for(const b of B){
    d=lcm(d,b.lo.d);d=lcm(d,b.hi.d);d=lcm(d,b.p.d);
  }
  const scale=x=>x.n*(d/x.d),ta=scale(target[0]),tp=scale(target[1]);
  const pieces=B.map(b=>({lo:scale(b.lo),hi:scale(b.hi),p:scale(b.p)}));
  const top=G.n*G.n,bottom=G.d*G.d,denom=G.n*G.d;
  function both(a,p) {
    const goal=(a*ta+p*tp)*denom;
    let minimum=0n,maximum=0n;
    for(const b of pieces){
      const fixed=p*b.p,l=a*(a>=0n?b.lo:b.hi)+fixed,h=a*(a>=0n?b.hi:b.lo)+fixed;
      minimum+=l*(l<0n?top:bottom);
      maximum+=h*(h>0n?top:bottom);
    }
    return minimum<=goal && goal<=maximum;
  }
  if(!both(0n,1n))return 'peak';
  if(!both(1n,0n))return 'over';
  for(const b of pieces)if(b.p!==0n){
    if(!both(b.p,-b.lo) || (b.lo!==b.hi && !both(b.p,-b.hi)))return 'over';
  }
  return 'fits';
}
 function evaluate(rows,g,u,four=false){
   const prep=prepare(rows,four),G=parse(g),U=parse(u);
   if(cmp(G,one)<0)throw Error('Set the gain ceiling to at least 1.');
   const states={};
   let gainFit=false;
   for(const mode of prep.modes){
     // Background and cohort are alternatives, not nested partitions.
     if(!four && gainFit){states[mode]='gain';continue;}
     const z=inside(prep,G,zero,mode);
     gainFit=z==='fits';
     states[mode]=z==='fits'?'gain':(!U.n||z==='peak'?z:inside(prep,G,U,mode));
   }
   return {arms:prep.arms,states};
 }
 function contrast(arms){
   const change=k=>{
     const [a,b,c,d]=arms[k].means;
     const da=minus(c,a),db=minus(d,b);
     return [da,db,minus(db,da)];
   };
   const diff=(x,y)=>x.map((v,j)=>minus(v,y[j]));
   const A=diff(change('A1'),change('A0')),B=diff(change('B1'),change('B0'));
   return {A,B,interaction:diff(B,A)};
 }
 return {MODES,FOUR,cells,header,header4,read,prepare,evaluate,inside,contrast};
})();
if(typeof module!=='undefined' && module.exports)module.exports=EyeCheck;
