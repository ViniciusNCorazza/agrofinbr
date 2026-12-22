const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/risco.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1],context={module:{exports:{}}};vm.runInNewContext(script,context);
const {generator,compare,toCsv,defaultA,defaultB}=context.module.exports;
const rng=generator(1);assert.deepEqual(Array.from({length:5},()=>rng()*4294967296),[270369,67634689,2647435461,307599695,2398689233]);
const a=compare(defaultA,defaultB,10000,42);
assert.equal(JSON.stringify(a),JSON.stringify(compare(defaultA,defaultB,10000,42)));
assert.equal(compare(defaultA,defaultA,100,42).difference.fraction_zero,1);
const flat={quantity:[1000,1000,1000],price:[120,120,120],variable:[75,75,75],fixed:[20000,20000,20000],coupling:0};
const result=compare(flat,flat,100,42);assert.equal(result.a.mean,25000);assert.equal(result.a.sample_stddev,0);
const near=(x,y,tol=1e-8)=>assert.ok(Math.abs(x-y)<tol,x+" != "+y);
const analytic={quantity:[0,1,2],price:[0,1,2],variable:[0,0,0],fixed:[0,0,0],coupling:1};
near(compare(analytic,{...analytic,coupling:-1},20000,7).a.mean,7/6,.025);
near(compare(analytic,{...analytic,coupling:-1},20000,7).b.mean,5/6,.025);
assert.throws(()=>compare({...flat,quantity:[2,1,3]},flat,100,42));
assert.throws(()=>compare(flat,flat,50001,42));
assert.throws(()=>compare(flat,flat,100,0));
assert.ok(toCsv(a,defaultA,defaultB).includes("execucao;gerador;xorshift32-v1;xorshift32-v1;"));
const hash=crypto.createHash("sha256").update(script,"utf8").digest("base64");
assert.ok(html.includes("script-src 'sha256-"+hash+"'"));
assert.ok(html.includes("connect-src 'none'"));assert.ok(html.includes("form-action 'none'"));
assert.ok(html.includes('name="referrer" content="no-referrer"'));
assert.ok(!/<script[^>]+src=/i.test(html));
assert.ok(!/\b(?:fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
console.log("Monte Carlo: RNG, analytical cases, comparison, CSV and CSP checks passed.");
console.log("Reference default summaries:",JSON.stringify(a));

const fixed=(quantity,price,variable,fixed)=>Object.fromEntries(
 [...Object.entries({quantity,price,variable,fixed}).map(([key,n])=>[key,[n,n,n]]),["coupling",0]]);
const zeroA=fixed(100,.29,.19,10),zeroB=fixed(10,1.1,1,1);
const tied=compare(zeroA,zeroB,100,42);
for(const s of [tied.a,tied.b,tied.difference]){
 assert.equal(s.mean,0);assert.equal(s.fraction_zero,1);assert.equal(s.sample_stddev,0);
}
const tinyPair=compare(fixed(100,.29,.19,10.0000001),fixed(100,.29,.19,9.9999999),100,42);
assert.equal(tinyPair.a.mean,-1e-7);assert.equal(tinyPair.b.mean,1e-7);
assert.equal(tinyPair.difference.fraction_positive,1);
assert.equal(compare(fixed(1,1e-12,0,0),zeroA,100,42).a.fraction_positive,1);
assert.deepEqual(compare(zeroA,defaultB,10000,42).b,a.b);
