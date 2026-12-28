// Invented in-memory case for the local browser library. No data files or dependencies.
const fs = require("node:fs"), vm = require("node:vm"), path = require("node:path");
const assert = require("node:assert/strict");
const root = path.resolve(process.argv[2] || path.join(__dirname,".."));
const source = fs.readFileSync(path.join(root,"webcheck/same-eye.js"),"utf8").replace(/\r\n/g,"\n");
const api = Object.create(null);
vm.runInNewContext(source,{window:api, console:undefined});
const schemas = {sameEyeAudit:"same-eye-v1",sameEyeMissing:"same-eye-missing-v1",
                 sameEyePersistence:"same-eye-persistence-v1",sameEyeUncertainty:"same-eye-uncertainty-v1"};
const keys = Object.keys(schemas);
assert.deepEqual(Object.keys(api).sort(),keys);
const N=5000, schedule="0,7,14,21,28", times=[0,7,14,21,28];
const hdr="animal,eye,visit,vitreous,structure,visibility,reason,erg,erg_quality";
const eye = {
 L:["4,0,clear,none,100,good","3,1,clear,none,80,good","2,1,clear,none,64,good",
    "1,2,clear,none,0,good","0,3,clear,none,0,good"],
 R:["4,0,clear,none,100,good","3,,ungradable,detachment,80,good","2,1,clear,none,64,good",
    "1,1,partial,technical,0,good","0,2,clear,none,,missing"]
};
function fixture() {
  const rows = [hdr];
  for(const j of [2,4,1,3,0]) for(const side of "RL") for(let i=0;i<N;i++){
    const id = "SYNTHETIC_"+String(i).padStart(22,"0");
    const payload = j===1 && side==="R" && i%2===1 ? ",,ungradable,technical,80,good" : eye[side][j];
    rows.push([id,side,times[j],payload].join(","));
  }
  assert.equal(rows.length,50001);
  return rows.join("\r\n")+"\r\n";
}
const raw = fixture();
function checkObject(o, schema) {
  assert.equal(o.schema,schema);
  assert.equal(o.rows,10*N);
  assert.equal(o.animals,N);
  assert.equal(o.eyes,2*N);
  assert.deepEqual(o.schedule,times);
  assert(!JSON.stringify(o).includes("SYNTHETIC_"));
  function verify(x) {
    if (typeof x==="string") assert.equal(x,schema);
    else if(x!==null && typeof x==="object") Object.values(x).forEach(verify);
    else assert(x===null || Number.isSafeInteger(x));
  }
  verify(o);
}
function expect(dict, values){
 for(const [key,value] of Object.entries(values)) assert.deepEqual(dict[key],value,key);
}
const args=[raw,schedule,1,1,20];
function run(name,...params){
 const target=api[name](...args,...params);
 const result=JSON.parse(JSON.stringify(target));
 checkObject(result,schemas[name]);
 return result;
}
const audit=run("sameEyeAudit");
const u=run("sameEyeUncertainty",1,0);
const p=run("sameEyePersistence");
const m=run("sameEyeMissing");
expect(audit.all,{scheduled:[8*N,N],paired:[6*N,N],both:[4*N,N],joint:[2*N,N],erg_drop:[4*N,N],
  v_drop:[6*N,N],ungradable:[2*N,N],erg_missing:[N,N],erg_zero:[N,N],both_unknown:[2*N,N]});
// Every measured pair has a one-point V fall. At V threshold 2 all pairs become
// comparators. Animal counts remain separate across views and windows.
const alternate=JSON.parse(JSON.stringify(api.sameEyeAudit(raw,schedule,2,1,20)));
checkObject(alternate,"same-eye-v1");
for(const [i,window] of audit.by_window_view.entries()){
 assert.equal(window.start, times[i]);
 assert.equal(window.end, times[i+1]);
 const first=window.by_visibility, second=alternate.by_window_view[i].by_visibility;
 const otherView=["unavailable","unavailable","worsened","improved"][i];
 for(const name of ["clear","partial","unavailable","worsened","improved"]){
   const active=name==="clear" || name===otherView;
   const graded=active && name!=="unavailable";
   const rise=(name==="clear" && i!==1) || (name==="improved" && i===3);
   const pair=flag=>flag ? [N,N] : [0,0];
   expect(first[name],{scheduled:pair(active),paired:pair(graded),v_drop:pair(graded),both:pair(rise),
      no_v_drop:[0,0],s_rise_no_v_drop:[0,0]});
   expect(second[name],{scheduled:pair(active),paired:pair(graded),v_drop:[0,0],both:[0,0],
      no_v_drop:pair(graded),s_rise_no_v_drop:pair(rise)});
 }
}
expect(p.all,{clear_both:[3*N,N],eligible:[2*N,N],no_next:[N,N],retained:[2*N,N],next_clear:[2*N,N],
              retained_joint:[2*N,N],retained_upper:[2*N,N],below:[0,0]});
expect(m.all,{scheduled:[8*N,N],v_measured:[7*N,N],v_unavailable:[N,N/2],v_drop:[7*N,N],
   gradable:[6*N,N],ungradable:[N,N/2],ungradable_detachment:[N,N/2],erg_assessable:[5*N,N],
   erg_drop:[5*N,N],erg_unknown:[2*N,N],observed_rise:[4*N,N],observed_joint:[2*N,N],observed_unknown:[2*N,N]});
for(const [key,w,e] of [["rise",9*N/2,2*N],["joint",5*N/2,3*N/2],["unknown",2*N,2*N]]){
 expect(m.bounds[key],{min_windows:w,max_windows:w,min_eyes:e,max_eyes:e,min_animals:N,max_animals:N});
}
for(const [key,a,b,lo,hi,ed,le,he] of [["any_rise",6,4,4,4,0,2,2],["retained_rise",4,4,3,4,1,1,2],
     ["with_erg_drop",4,2,2,3,0,1,2],["retained_with_erg_drop",2,2,2,2,0,1,1]]){
 expect(u.counts[key],{eligible:a*N,recorded:b*N,min_windows:lo*N,max_windows:hi*N,min_changed_at_min:ed*N,
   min_eyes:le*N,max_eyes:he*N,min_animals:N,max_animals:N});
}
const wide=run("sameEyeUncertainty",4,4);
for(const [key,k] of [["any_rise",6],["retained_rise",4],["with_erg_drop",4],["retained_with_erg_drop",2]]){
 expect(wide.counts[key],{min_windows:0,max_windows:k*N,min_eyes:0,min_animals:0,max_animals:N});
}
const over=raw+"SYNTHETIC_EXCESS,L,0,4,0,clear,none,1,good\r\n";
for(const key of keys){
 assert.throws(()=>api[key](over,schedule,1,1,20,1,0),/50,000/);
}
assert.deepEqual(Object.keys(api).sort(),keys);
// Both eyes of one animal, only one V drop. This needs direct distinct counts.
const twoEyes=[hdr, "A,L,0,3,0,clear,none,100,good","A,R,0,3,0,clear,none,100,good",
  "A,L,7,1,2,clear,none,80,good","A,R,7,2,2,clear,none,90,good"].join("\n");
const both=JSON.parse(JSON.stringify(api.sameEyeAudit(twoEyes,"0,7",2,2,20)));
expect(both.by_window_view[0].by_visibility.clear,{paired:[2,1],v_drop:[1,1],no_v_drop:[1,1],
       both:[1,1],s_rise_no_v_drop:[1,1]});
console.log("PASS 50000-row totals, window and visibility comparators at two cutoffs, wide reader ranges, no record strings and four 50001-row rejections.");
