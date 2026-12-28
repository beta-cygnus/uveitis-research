// Numerical smoke test of the trusted, locally generated page. No downloads or private inputs.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const root = path.resolve(process.argv[2] || path.join(__dirname, ".."));
const read = file => fs.readFileSync(path.join(root, file), "utf8").replace(/\r\n/g, "\n");
const page = read("Explore.html");
function rows(file) {
  // These specific reference files contain no quoted fields.
  const csv = read(file).trimEnd();
  assert(!csv.includes('"'));
  const [names, ...body] = csv.split("\n").map(line => line.split(","));
  return body.map(row => {
    assert.equal(row.length, names.length);
    return Object.fromEntries(names.map((name, i) => [name, row[i]]));
  });
}

// Record elements, text and bar widths produced by the page's own input handlers.
// This tiny recorder exercises the arithmetic and labels, not a browser's layout.
class Item {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.style = {};
    this.listeners = {};
  }
  append(child) { this.children.push(child); }
  replaceChildren() { this.children = []; }
  setAttribute() {}
  addEventListener(name, callback) { this.listeners[name] = callback; }
  find(tag) {
    return this.children.flatMap(c => c.tag === tag ? [c] : c.find(tag));
  }
}
const items = new Map();
for (const [,tag,id] of page.matchAll(/<(\w+)\b[^>]*?\sid="([^"]+)"/g)) {
  assert(!items.has(id), "Duplicate ID");
  items.set(id, new Item(tag));
}
const get = id => items.get(id);
const assign = values => Object.entries(values).forEach(([id,v]) => { get(id).value = String(v); });
assign({budget:9, matchWeek:11, matchMouse:1, law:"together", band:5, loss:0, px:2, fund:"none",
        ratio:"repeat", sat:50, slope:1, err:0, share:25, increase:25, startSat:50, power:1, noise:5, other:0});
const document = {
  createElement: tag => new Item(tag),
  createElementNS: (ns,tag) => new Item(tag),
  getElementById: get,
  querySelectorAll: () => []
};
const scripts = [...page.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x => x[1]);
assert.equal(scripts.length, 2);
vm.runInNewContext(scripts.join("\n"), {window:new Item("window"), document, console:undefined});
function render(values) {
  assign(values);
  const controls = Object.keys(values);
  controls.forEach(id => assert.equal(typeof get(id).listeners.input, "function"));
  get(controls[0]).listeners.input();
}
function checkPct(text, value) {
  if (text === "<0.05%") return assert(value > 0 && value < 0.0005);
  if (text === ">99.95%") return assert(value > 0.9995 && value < 1);
  assert(/^\d+(\.\d+)?%$/.test(text), "Expected a percentage");
  assert(Math.abs(parseFloat(text)/100-value) < 0.000500001, "Unexpected displayed percentage");
}
function bars(id, fractions) {
  const tracks = get(id).find("i");
  assert.equal(tracks.length, fractions.length);
  tracks.forEach((t, i) => {
    assert(t.style.width.endsWith("%"));
    assert(Math.abs(parseFloat(t.style.width)/100-fractions[i]) < 1e-8, "Wrong bar width");
  });
}

const matchRows=rows("pairing/relink.csv");
assert.equal(matchRows.length,84);
for(const row of matchRows) {
  render({matchWeek:row.start,matchMouse:row.swap});
  const out=get("matchOutput");
  const cells=out.find("td").map(c=>c.textContent);
  assert.equal(cells.length,6);
  const ratio=(x,y)=>+y?x+"/"+y:"—";
  assert.equal(cells[3],ratio(row.both,row.drops));
  assert.equal(cells[4],ratio(row.rise_without_drop,row.without_drop));
  if(row.difference==="") assert.equal(cells[5],"Unavailable");
  else {
    const [top,bottom=1]=row.difference.split("/").map(Number);
    assert.ok(Math.abs(Number(cells[5].replace("−","-"))-100*top/bottom)<0.005001);
  }
  assert.equal(get("matchTotals").find("strong")[0].textContent,row.rises+" of "+row.intervals);
  const baseline=matchRows.find(r=>r.swap==="0"&&r.start===row.start);
  assert.equal(cells[0],ratio(baseline.both,baseline.drops));
  assert.equal(cells[1],ratio(baseline.rise_without_drop,baseline.without_drop));
}
const cases = rows("model/placement.csv");
const costs = rows("model/costs.csv").filter(r => r.case === "free" && r.cap === "1" && r.cut === "2");
for (const law of ["uniform","together","aligned","balanced"]) {
  for (let budget = 0; budget <= 12; ++budget) {
    render({budget, law});
    const ceiling = Math.max(...costs.filter(r => +r.changed <= budget).map(r => +r.explained));
    assert.equal(get("best").find("strong")[0].textContent, ceiling+" of 7");
    const lines = get("chances").find("tbody")[0].find("tr");
    const averages = [];
    for (const [i,pol] of ["any","high","fall","cross"].entries()) {
      const selected = cases.filter(r => r.style === law && r.placement === pol && +r.misses === budget);
      assert.equal(selected.length, 1);
      const row = selected[0];
      const p = Array.from({length:8}, (_, j) => +row["prob_"+j]);
      const avg = p.reduce((a,v,j) => a+j*v, 0);
      averages.push(avg/7);
      assert.equal(get("means").find("b")[i].textContent, avg.toFixed(2)+" / 7");
      const cells = lines[i].find("td").map(x => x.textContent);
      [p[0], p[1], p.slice(2).reduce((x,y) => x+y, 0)].forEach((v,j) => checkPct(cells[j],v));
    }
    bars("means", averages);
  }
}
assert.equal(cases.length, 208);

const settings = rows("thickness/snapshots.csv").filter(r => r.series === "Reg-2.3" && r.week === "12");
const unique = new Set();
for (const row of settings) {
  for (const fund of ["none","plot","text"]) {
    const controls = {px:row.radius, band:row.band_um, loss:row.deficit_over_uv, fund};
    render(controls);
    unique.add(JSON.stringify(controls));
    const counts = [+row.close_min, +row.deficit_min];
    if (fund !== "none") counts.push(+row["fundus_"+fund+"_min"]);
    const n = Math.max(0, 10-counts.reduce((sum,x) => sum+10-x, 0));
    assert.equal(get("bound").find("p")[0].textContent, n+" of 10");
    assert.equal(get("formula").textContent.split(" = ").at(-1), String(n));
    assert.deepEqual(get("boundmarks").find("b").map(c => c.textContent), counts.map(x => x+" / 10"));
    bars("boundmarks", counts.map(x => x/10));
  }
}
assert.equal(unique.size, 1080);

// Invert the forward curve by bisection, independent of the page's inverse formula.
function requiredLoss(relativeResponse, saturation, slope) {
  let lo = 0, hi = 1;
  for (let i = 0; i < 60; ++i) {
    const mid = (lo+hi)/2, t = mid**slope;
    const value = t / (1-saturation+saturation*t);
    if (value < relativeResponse) lo = mid;
    else hi = mid;
  }
  return 1-(lo+hi)/2;
}
const optical = rows("optics/serial.csv");
let checked = 0, tableRows = 0;
for (const [ratio, key, r] of [["repeat","t1_t2",238/307],["later","t1_t3",238/361],["eg","fictional_20pct",4/5]]) {
  for (let sat = 0; sat <= 95; sat += 5) for (const slope of [.7, 1, 1.3]) {
    for (const err of [0,5,10,20]) {
      render({ratio, sat, slope, err});
      const high = requiredLoss(r*(100-err)/(100+err), sat/100, slope);
      const low = requiredLoss(r*(100+err)/(100-err), sat/100, slope);
      const limits = get("lightResult").find("p")[0].textContent.split("–");
      assert.equal(limits.length, err ? 2 : 1);
      checkPct(limits[0], low);
      checkPct(limits.at(-1), high);
      bars("optBars", [r, 1-requiredLoss(r,sat/100,slope)]);
      const record = optical.find(x => x.example === key && +x.saturation === sat/100 && +x.slope === slope);
      if (record) {
        assert(Math.abs(low-Number(record["min_loss_"+err])) < 5.1e-9);
        assert(Math.abs(high-Number(record["max_loss_"+err])) < 5.1e-9);
        tableRows++;
      }
      checked++;
    }
  }
}
assert.equal(checked, 720);
assert.equal(tableRows, 108);
const regionalRows=rows("spatial/scenarios.csv").filter(r=>r.loss==="1");
for (const row of regionalRows) {
  const pct=x=>Math.round(Number(x)*100);
  render({share:pct(row.w),increase:pct(row.qhi)-100,startSat:pct(row.s),power:row.n,noise:pct(row.e),other:pct(row.c)});
  checkPct(get("maxHidden").find("p")[0].textContent,+row.max_loss_at_one);
  const force=get("force").textContent;
  if(row.min_loss_forced_drop_20==="") assert(force.includes("not guarantee"));
  else checkPct(force.match(/[0-9.]+%/)[0],+row.min_loss_forced_drop_20);
  const ends=get("reverse").textContent.match(/[0-9.]+%/g);
  checkPct(ends[0],+row.ratio_min);checkPct(ends[1],+row.ratio_max);
  assert.equal(get("graphic").find("circle").length,1);
}
assert.equal(regionalRows.length,555);
console.log("PASS 84 eye matches, 208 placement rows, 1080 overlap choices, 720 optical cases including 108 reference intervals, 555 regional settings.");
