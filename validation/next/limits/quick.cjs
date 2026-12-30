'use strict';
// Fast enumeration of small convex polygons. Invoked by population.py.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const msg = JSON.parse(fs.readFileSync(0,'utf8'));
const U = msg.errors;
const abs = Math.abs, min = Math.min, max = Math.max;
const NONE = 1e15;
const buf = new Float64Array(64), tmp = new Float64Array(64);

// The coordinates are (lower a, upper a, lower b, upper b) in normalized
// error units. Intersect a polygon with one affine halfspace p[i]<=p[j].
function clip(a,n,b,i,j) {
  let k=0, prev=n-4;
  for (let cur=0;cur<n;cur+=4) {
    const f=a[prev+i]-a[prev+j], s=a[cur+i]-a[cur+j];
    if ((f<0 && s>0)||(f>0 && s<0)) {
      const c = f/(f-s);
      for (let d=0;d<4;d++) b[k++] = a[prev+d]+c*(a[cur+d]-a[prev+d]);
    }
    if (s<=0) for (let d=0;d<4;d++) b[k++]=a[cur+d];
    prev=cur;
  }
  return k;
}

// Over an edge the lower envelope maximum and upper envelope minimum
// change slope only where the two candidates agree. Check those points.
function distance(n) {
  let low=NONE,high=-NONE,prev=n-4;
  for (let cur=0;cur<n;cur+=4) {
    low=min(low,max(buf[cur],buf[cur+2]));
    high=max(high,min(buf[cur+1],buf[cur+3]));
    let d=buf[cur]-buf[cur+2], p=buf[prev]-buf[prev+2];
    if(d*p<0)low=min(low,buf[cur]+d/(d-p)*(buf[prev]-buf[cur]));
    d=buf[cur+1]-buf[cur+3];p=buf[prev+1]-buf[prev+3];
    if(d*p<0)high=max(high,buf[cur+1]+d/(d-p)*(buf[prev+1]-buf[cur+1]));
    prev=cur;
  }
  return max(low,-high); // Negative when zero is in the interior.
}
// Before computing a and b separately, require that zero lies in the
// b-a range within this gain band. Extremes of each affine form occur
// at its vertices. The outer screen is conservative by 1e-9 µV.
function prepare(c) {
  if(!c.bands.length) return;
  let anchor=null,score=Infinity;
  c.fast=c.bands.map(coords=>{
    const list=[];
    for(let i=0;i<coords.length;i+=6){
      const r=coords[i],v=coords[i+1],l=coords[i+4]-coords[i+3],u=coords[i+5]-coords[i+2];
      list.push(r,v,l,u);
      if(r+v<score){anchor=[r,v,l];score=r+v;}
    }
    return [new Float64Array(list),new Float64Array(coords)];
  });
  c.anchor=anchor;
}
function region(c,x,y) {
  const ap=c.anchor;
  // Both final P values are positive, so the lowest unnormalized
  // contrast occurs at largest hR and smallest hV, the leftmost t.
  if (ap[0]*x.p+ap[1]*y.p+ap[2]>1e-9) return NONE;
  let best=NONE;
  for (let f=0; f<c.fast.length; f++) {
    const band=c.fast[f], t=band[0];
    let lo=NONE,hi=-NONE;
    for(let i=0;i<t.length;i+=4){
      const delta=t[i]*x.p+t[i+1]*y.p;
      lo=min(lo,delta+t[i+2]);hi=max(hi,delta+t[i+3]);
    }
    if(lo>1e-9 || hi< -1e-9)continue;
    const coords=band[1];
    let n=0;
    for (let i=0;i<coords.length;i+=6) {
      const w=coords[i],v=coords[i+1],a=w*x.a+v*y.a,b=w*x.b+v*y.b;
      buf[n++]=a+coords[i+2];buf[n++]=a+coords[i+3];
      buf[n++]=b+coords[i+4];buf[n++]=b+coords[i+5];
    }
    n=clip(buf,n,tmp,0,3);
    if(n===0)continue;
    n=clip(tmp,n,buf,2,1);
    if(n)best=min(best,distance(n));
  }
  return best;
}

function nominal(c,x,y,g) {
  const lo=1/g, pr=x.p+c[0],pv=y.p+c[1],dp=y.p-x.p;
  const br=x.b+c[2],bv=y.b+c[3],db=y.b-x.b;
  const L=max(lo,(lo*pv-dp)/pr),H=min(g,(g*pv-dp)/pr);
  if(L>H)return NONE;
  const yl=(dp+L*pr)/pv,yh=(dp+H*pr)/pv;
  const r=(yl*bv-L*br-db)/(yl+L),s=(yh*bv-H*br-db)/(yh+H);
  return max(min(r,s),-max(r,s));
}

function splits(panel) {
  const out=[], a=panel.a,b=panel.b;
  for(let mask=0;mask<(1<<a.length);mask++){
    let q=mask, n=0;
    while(q){n++;q&=q-1;}
    if(n!==5)continue;
    let x=0,y=0;
    for(let i=0;i<a.length;i++) if(mask & (1<<i)){x+=a[i];y+=b[i];}
    out.push({id:mask,a:x/5,b:y/5,p:(y-x)/5});
  }
  return out;
}
function ok(row,x,y,g) {
  return (y/g-g*x+row[0] <= y-x && g*y-x/g+row[1] >= y-x);
}

function count(panel,c) {
  const groups=panel.groups;
  const ctr = [0,0,0,...U.map(()=>0)];
  const q = {n:0, rows:[ctr.slice(),ctr.slice(),ctr.slice()],best:[NONE,null],edge:U.map(()=>[NONE,null]),samples:[]};
  const g=c.g, w=c.w;
  for(let j=msg.index;j<groups.length;j+=msg.workers){
    const x=groups[j];
    for(let k=0;k<groups.length;k++) {
      const y=groups[k];
      if (x.id & y.id)continue;
      q.n++;
      const u=c.px===0?nominal(w[0].nom,x,y,g):region(w[0],x,y);
      const v=c.px===0?nominal(w[1].nom,x,y,g):region(w[1],x,y);
      const maxu=max(u,v);
      const a=ok(w[0].a,x.a,y.a,g) && ok(w[0].b,x.b,y.b,g);
      const b=ok(w[1].a,x.a,y.a,g) && ok(w[1].b,x.b,y.b,g);
      const r=q.rows[0],s=q.rows[1],t=q.rows[2];
      if(u<NONE) r[0]++;
      if(v<NONE) s[0]++;
      if(maxu<NONE)t[0]++;
      if(a) r[1]++;
      if(b) s[1]++;
      if(a && b)t[1]++;
      if(a && u<NONE) r[2]++;
      if(b && v<NONE) s[2]++;
      if(a && b && maxu<NONE)t[2]++;
      if(maxu<q.best[0])q.best=[maxu,[x.id,y.id]];
      for(let f=0;f<U.length;f++){
        const lim=U[f];
        if(u<=lim)r[f+3]++;
        if(v<=lim)s[f+3]++;
        if(maxu<=lim)t[f+3]++;
        const dev=min(abs(u-lim),abs(v-lim));
        if((u<NONE || v<NONE) && dev<q.edge[f][0])q.edge[f]=[dev,[x.id,y.id]];
      }
      if(q.n===1 || q.n===25 || q.n===40000)q.samples.push([x.id,y.id,u,v]);
    }
  }
  return q;
}

for(const c of msg.cases)for(const row of c.w)prepare(row);
const result={};
for (const [label,panel] of Object.entries(msg.panels)) {
  panel.groups=splits(panel);
  for(const x of panel.groups)assert(x.a>90&&x.b>200&&x.p>98);
  result[label]=msg.cases.map(c=>count(panel,c));
}
process.stdout.write(JSON.stringify(result));
