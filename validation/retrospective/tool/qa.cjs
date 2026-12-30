// Independent arithmetic on deterministic fictional data. The only input program is the project HTML.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const html=fs.readFileSync(path.resolve(__dirname,'../../../Review.html'),'utf8')
const script=html.split('<script id="engine">')[1].split('</script>')[0]
const api=vm.runInNewContext(script+'\n;engine()')
const cases=JSON.parse(fs.readFileSync(path.join(__dirname,'cases.json'),'utf8'))
function check(expect,got,path){
 if(expect!==null&&typeof expect==='object'){
   if(Array.isArray(expect)&&got?.length!==expect.length)throw Error(path+' length')
   for(const k in expect)check(expect[k],got?.[k],path+'.'+k)
 }else{
   const [a,b=1]=String(expect).split('/')
   if(!(expect===got||typeof got==='number'&&expect!==null&&Math.abs(a/b-got)<1e-9))throw Error(path+': wanted '+expect+' got '+got)
 }
}
for(const c of cases.valid)check(c.expected,api.run(c.csv),c.name)
for(const c of cases.invalid){let ok=false;try{api.run(c.csv)}catch(e){ok=true}if(!ok)throw Error('Accepted '+c.name)}
let seed=6619
function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed*n/4294967296)}
function flag(){return [0,1,1,1,1,'?'][rnd(6)]}
function num(v){return rnd(12)?v:null}
const sides=['L','R']
function gen(){
 const out=[]
 for(let g of ['A','B'].slice(0,rnd(2)+1)){
   const n=1+rnd(9)
   for(let k=0;k<n;k++){
     for(let s of sides.slice(rnd(2))){
       const row=[g,g+'u'+rnd(1+Math.floor(k/2)),g+'x'+k,s,num(-rnd(900)/10),num((1+rnd(900))/10),num(-rnd(900)/10),num((1+rnd(900))/10),
          flag(),flag(),num(rnd(4)),num(rnd(4)),num(rnd(5)-2),num(rnd(5)-2),num(rnd(5)-2),flag(),flag(),flag(),flag(),flag(),flag()]
       const first=out.find(r=>r[2]===row[2])
       if(first)row[1]=first[1]
       if(rnd(3)===0)for(let i of [8,9,15,16,17,18,19,20])row[i]=1
       out.push(row)
     }
   }
 }
 return out
}
const n=(xs,p)=>xs.filter(p).length
const unique=(xs,k)=>[...new Set(xs.map(x=>x[k]))]
const valid=(r,...ks)=>ks.every(k=>r[k]!==null)
const knownI=r=>valid(r,10,11)
const knownS=r=>valid(r,12,13)
const paired=r=>r[8]===1&&r[9]===1
const comparable=r=>paired(r)&&r.slice(15,20).every(x=>x===1)
const both=r=>knownI(r)&&knownS(r)
const base=r=>valid(r,4,5,6,7)
const allowed=r=>base(r)&&r[20]!==0
const full=r=>base(r)&&r[20]===1&&comparable(r)&&both(r)
const decline=r=>r[11]<r[10]
const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length
const vectors=xs=>xs.length?[0,1,2].map(i=>mean(xs.map(v=>v[i]))):null
const sub=(a,b)=>a&&b?a.map((v,i)=>v-b[i]):null
function aggregates(xs){
 const groups={}
 for(const g of ['A','B']){
   const rows=xs.filter(r=>r[0]===g)
   const animals=unique(rows,2).map(id=>{
     const eyes=rows.filter(r=>r[2]===id)
     return {unit:eyes[0][1],v:vectors(eyes.map(r=>[r[4]-r[6],r[7]-r[5],(r[6]+r[7])-(r[4]+r[5])]))}
   })
   const units=unique(rows,1).map(id=>vectors(animals.filter(x=>x.unit===id).map(x=>x.v)))
   const span=animals.map(a=>mean(animals.filter(x=>x!==a).map(x=>x.v[2])))
   groups[g]={eyes:rows.length,animals:animals.length,units:units.length,changes:vectors(animals.map(x=>x.v)),unitChanges:vectors(units),
              span:span.length>1?[Math.min(...span),Math.max(...span)]:null}
 }
 const A=groups.A,B=groups.B,candidates=[]
 if(B.changes&&A.changes){
   if(A.span)for(let v of A.span)candidates.push(B.changes[2]-v)
   if(B.span)for(let v of B.span)candidates.push(v-A.changes[2])
 }
 return {A,B,BA:sub(B.changes,A.changes),unitBA:sub(B.unitChanges,A.unitChanges),span:candidates.length?[Math.min(...candidates),Math.max(...candidates)]:null}
}
function expect(xs,direction){
 const greater=(v,z)=>direction==='higher'?v>z:v<z
 const event=r=>greater(r[13],r[12])
 const view=(rows,ref=12)=>{
   const a=rows.filter(both),hit=r=>greater(r[13],r[ref])
   const pair=[0,0,0,0]
   for(const r of a.filter(decline)){
     const other=a.find(t=>t[2]===r[2]&&!decline(t))
     if(other)pair[2*hit(r)+hit(other)]++
   }
   return {n:a.length,animals:unique(a,2).length,pairs:pair,fall:[n(a,r=>hit(r)&&decline(r)),n(a,decline)],
       other:[n(a,r=>hit(r)&&!decline(r)),n(a,r=>!decline(r))],ties:n(a,r=>r[10]===r[11]),sTies:n(a,r=>r[ref]===r[13])}
 }
 let ranges=[]
 for(const fall of [true,false]){
   const a=xs.filter(r=>knownI(r)&&decline(r)===fall)
   ranges.push([n(a,r=>comparable(r)&&knownS(r)&&event(r)),a.length-n(a,r=>comparable(r)&&knownS(r)&&!event(r)),a.length])
 }
 const [x,y]=ranges
 const end=x[2]&&y[2]?[x[0]/x[2]-y[1]/y[2],x[1]/x[2]-y[0]/y[2]]:null
 const a=xs.filter(allowed),b=a.filter(paired),c=a.filter(r=>!paired(r))
 const q=xs.filter(full),o=q.filter(r=>r[7]<r[5]),t=o.filter(r=>decline(r)&&event(r))
 const known=xs.filter(r=>r[14]!==null)
 const byGroup=fn=>Object.fromEntries(['A','B'].map(g=>[g,fn(xs.filter(r=>r[0]===g))]))
 const cross=k=>byGroup(rows=>unique(rows.filter(r=>allowed(r)&&paired(r)),k).filter(id=>c.some(r=>r[k]===id)).length)
 return {n:xs.length,all:aggregates(a),joined:aggregates(b),omitted:aggregates(c),qualified:aggregates(q),
   total:byGroup(r=>({eyes:r.length,animals:unique(r,2).length,units:unique(r,1).length})),
   incomplete:byGroup(r=>n(r,x=>!base(x))),excluded:byGroup(r=>n(r,x=>base(x)&&x[20]===0)),
   traceUnknown:byGroup(r=>n(r,x=>base(x)&&x[20]==='?')),unknownScans:byGroup(r=>n(r,x=>allowed(x)&&x.slice(8,10).includes('?'))),
   sharedAnimals:cross(2),sharedUnits:cross(1),
   fields:{all:view(xs),pairedScans:view(xs.filter(paired)),comparable:view(xs.filter(comparable)),qualified:view(q),
     prior:view(known,14),sameRoster:view(known),missingI:n(xs,r=>!knownI(r)),unresolved:n(xs,r=>knownI(r)&&(!knownS(r)||!comparable(r))),
     counts:{verified:n(xs,comparable),missing:n(xs,r=>!paired(r)),mismatch:n(xs,r=>paired(r)&&r[15]!==1),
       readerGap:n(xs,r=>paired(r)&&r[15]===1&&!comparable(r))},
     overlap:view(o),triple:t.length,tAnimals:unique(t,2).length,bounds:{counts:ranges,end},...byGroup(r=>view(r))}}
}
function dateSwap(r){const t=r.slice(); for(let [i,j] of [[4,6],[5,7],[8,9],[10,11],[12,13],[16,18],[17,19]])[t[i],t[j]]=[t[j],t[i]];return t}
let count=0
for(let k=0;k<220;k++){
 const data=gen()
 for(const table of [data,[...data].reverse().map(dateSwap)]){
   const csv=[api.extended,...table.map(t=>t.join(','))].join('\n')
   for(const direction of ['lower','higher']){
     const actual=api.run(csv,direction)
     check(expect(table,direction),actual,'batch'+k+direction)
     count++
   }
 }
}
console.log(count,'independently checked extended evaluations plus all hand fixtures')

const stable=api.run(api.core+'\nA,U1,M1,L,-10000000.1,1.1,-10000000.2,1.2,1,1\nA,U2,M2,L,-10000000.2,1.2,-10000000.1,1.1,0,1')
for (const k of ['all','joined','omitted'])if(stable[k].A.changes[2]!==0)throw Error('Decimal cancellation')
console.log('PASS decimal cancellation, all three subsets')
