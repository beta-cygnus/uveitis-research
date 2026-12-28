// Offline Mouse.html check. Requires installed Playwright and Chromium.
// The reference uses exact integer cross-products from the control profiles.
'use strict';
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const args = process.argv.slice(2);
assert.ok(!args.length || (args.length === 2 && args[0] === '--root'), 'Use --root PROJECT_ROOT');
const root = resolve(args[1] || resolve(__dirname, '../../..'));
const splits = ['lower', 'upper'];
const ids = splits.flatMap(s => ['Hits','N','Matched','Direct','Mice','Both'].map(k => s+k));

function profiles() {
  const rows = readFileSync(resolve(root,'validation/profiles/mouse/profiles.csv'),'ascii')
    .trim().split(/\r?\n/);
  assert.equal(rows.shift(),'panel,rank,side,dark_-3.7,dark_-2.7,dark_-1.7,dark_-0.7,dark_0.3');
  const mice = new Map();
  for (const row of rows) {
    const [panel,rank,side,...cells] = row.split(',');
    if (panel === 'Mdx52') continue;
    assert.ok(['DMDnull','Mdx','Mdx2cv','Mdx5cv'].includes(panel));
    const key = panel+'-'+rank;
    if (!mice.has(key)) mice.set(key, new Map());
    const eyes = mice.get(key);
    assert.ok(['R','L'].includes(side) && !eyes.has(side));
    assert.equal(cells.length,5);
    // A common positive denominator within the eye cancels from every comparison.
    const peaks = cells.map(cell => {
      const [a,b='1'] = cell.split('/');
      assert.ok(BigInt(a)>0n && BigInt(b)>0n);
      return [BigInt(a),BigInt(b)];
    });
    const den = peaks.reduce((d,[,b]) => d*b,1n);
    eyes.set(side,peaks.map(([a,b]) => a*(den/b)));
  }
  assert.equal(mice.size,60);
  assert.ok([...mice.values()].every(eyes => eyes.size === 2));
  return [...mice.values()].map(m => [...m.values()]);
}

function reference(mice, error, direction, loss) {
  const lo = BigInt(100-error), hi = BigInt(100+error), keep = BigInt(100-loss);
  function ordered(seq) {
    for (let j=1;j<seq.length;j++) for (let i=0;i<j;i++)
      if (lo*seq[i] > hi*seq[j]) return false;
    return true;
  }
  return splits.flatMap((_,i) => {
    let hits=0, n=0, matched=0, direct=0, any=0, both=0;
    for (const eyes of mice) {
      let flags=0;
      for (const v of eyes) {
        const [a,b,c,d] = v.slice(i,i+4);
        if (!ordered([a,b,c,d])) continue;
        n++;
        const x = 100n*a, y = keep*b, z = 100n*c, w = keep*d;
        if (lo*z > hi*w) matched++;
        if (5n*w <= 4n*z) direct++;
        // With a 100-fold gap, no intermediate q adds an order.
        // A tie requires both orders and cannot restore a failed pair.
        if (!ordered([x,y,z,w]) &&
            (direction === 'nominal' || !ordered([y,x,w,z]))) flags++;
      }
      hits+=flags;
      if (flags) any++;
      if (flags===2) both++;
    }
    return [hits,n,matched,direct,any,both].map(String);
  });
}

async function check() {
  const mice = profiles();
  const browser = await chromium.launch({
    executablePath:process.env.CHROME_PATH || process.env.OCT_CHROME || undefined,
    headless:true, args:['--disable-gpu','--disable-background-networking']
  });
  try {
    const page = await browser.newPage({offline:true, viewport:{width:1200,height:900}});
    const errors = [], remote = [];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{ if (m.type()==='error') errors.push(m.text()); });
    page.on('request',r=>{ if (!r.url().startsWith('file:')) remote.push(r.url()); });
    await page.goto(pathToFileURL(resolve(root,'Mouse.html')).href);
    const slider = page.locator('input#loss[type=range]');
    assert.equal(await slider.getAttribute('min'),'0');
    assert.equal(await slider.getAttribute('max'),'99');
    for (const error of [0,5,10,20]) for (const direction of ['either','nominal']) {
      const expected = Array.from({length:100},(_,loss)=>reference(mice,error,direction,loss));
      const observed = await page.evaluate(({ids,error,direction})=>{
        const field = id=>document.getElementById(id);
        function set(id,value,event) {
          const control = field(id);
          control.value = String(value);
          if (control.value!==String(value)) throw Error('Unsupported '+id+' '+value);
          control.dispatchEvent(new Event(event,{bubbles:true}));
        }
        set('error',error,'change');
        set('direction',direction,'change');
        return Array.from({length:100},(_,loss)=>{
          set('loss',loss,'input');
          return ids.map(id=>field(id).textContent.trim());
        });
      },{ids,error,direction});
      for (let n=0;n<100;n++) for (let k=0;k<ids.length;k++)
        assert.equal(observed[n][k],expected[n][k],[direction,error,n,ids[k]].join(' / '));
    }
    for (const width of [320,390,760,1200]) {
      await page.setViewportSize({width,height:850});
      await page.selectOption('#error','10');
      await page.selectOption('#direction','either');
      for (const loss of [75,25]) {
        await page.locator('#set'+loss).click();
        assert.equal(await slider.inputValue(),String(loss));
        assert.equal(await page.inputValue('#error'),'10');
        assert.equal(await page.inputValue('#direction'),'either');
        const values = await page.evaluate(async ids=>{
          await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));
          if (document.documentElement.scrollWidth>innerWidth) throw Error('Page overflow at '+innerWidth);
          return ids.map(id=>{
            const el=document.getElementById(id), r=el.getBoundingClientRect();
            if (!r.width || !r.height || r.left < -1 || r.right>innerWidth+1 ||
                getComputedStyle(el).visibility==='hidden') throw Error('Hidden or clipped '+id+' at '+innerWidth);
            return el.textContent.trim();
          });
        },ids);
        assert.deepEqual(values,reference(mice,10,'either',loss));
      }
    }
    assert.deepEqual(remote,[]);
    assert.deepEqual(errors,[]);
    console.log('PASS offline Mouse.html, 800 states, 12 counts per state, both presets, 4 widths, no network.');
  } finally { await browser.close(); }
}
check().catch(e=>{ console.error(e); process.exitCode=1; });
