"use strict";
const SameEyeMath = (() => {
  function grade(v0, v1, s0, s1, cap, k) {
    if (![v0,v1,s0,s1,cap,k].every(Number.isInteger) || ![3,4].includes(cap) ||
        ![1,2].includes(k) || Math.min(v0,v1,s0,s1) < 0 || Math.max(v0,v1)>8 ||
        Math.max(s0,s1)>2*cap) throw new RangeError("Infeasible grade or threshold.");
    let minimum = 3, maximum = -1, canFlat = false;
    const repairs = (ds, oldV, drop) => ds===0 || (ds===1 && oldV>=2 && drop>0);
    for(let a=Math.max(0,v0-4); a<=Math.min(4,v0); a++)
      for(let b=Math.max(0,v1-4); b<=Math.min(4,v1); b++)
        for(let c=Math.max(0,s0-cap); c<=Math.min(cap,s0); c++)
          for(let d=Math.max(0,s1-cap); d<=Math.min(cap,s1); d++){
            const va=a-b, vb=v0-v1-va, sa=d-c, sb=s1-s0-sa;
            const n=Number(va>=k && sa>=k)+Number(vb>=k && sb>=k);
            minimum = Math.min(minimum,n);
            maximum = Math.max(maximum,n);
            if(s1>s0 && repairs(sa,a,va) && repairs(sb,v0-a,vb)) canFlat=true;
          }
    return [minimum,maximum,canFlat];
  }

  function micro(value) {
    if (typeof value!=="string" || !/^[0-9]{1,7}(\.[0-9]{1,6})?$/.test(value) ||
        /[\r\n]/.test(value)) throw new RangeError("Enter a positive decimal, up to six places.");
    const [whole,part=""]=value.split(".");
    const fixed=BigInt(whole)*1000000n + BigInt(part.padEnd(6,"0"));
    if(fixed<=0n || fixed>1000000000000n) throw new RangeError("Enter a positive value up to 1,000,000.");
    return fixed;
  }

  function erg(r0,l0,r1,l1,pct) {
    if(![0,10,20,25,30].includes(pct)) throw new RangeError("Unknown shortfall threshold.");
    const [a,b,c,d]=[r0,l0,r1,l1].map(micro);
    const hit=(x,y)=>pct===0 ? x<y : 100n*x<=BigInt(100-pct)*y;
    return [[hit(c,a), hit(c,d), hit(c*b,d*a)], [hit(d,b), hit(d,c), hit(d*a,c*b)]];
  }
  function percent(n,d) {
    if (n===d) return "0.0%";
    const down=n<d, gap=down?d-n:n-d;
    const tenths = (2000n*gap+d)/(2n*d);
    if(tenths===0n) return (down?"↓":"↑")+" <0.05%";
    if(tenths>=1000000n)return ">99,999%";
    if(down && tenths===1000n)return "↓ >99.9%";
    return (down?"−":"+")+String(tenths/10n)+"."+String(tenths%10n)+"%";
  }
  function display(r0,l0,r1,l1) {
    const [a,b,c,d]=[r0,l0,r1,l1].map(micro);
    return [[percent(c,a),percent(c,d),percent(c*b,d*a)],
            [percent(d,b),percent(d,c),percent(d*a,c*b)]];
  }
  return {grade,erg,display};
})();
if(typeof module!=="undefined" && module.exports) module.exports=SameEyeMath;
