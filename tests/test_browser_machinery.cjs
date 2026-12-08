const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/maquinas.html"),"utf8"),script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}}};vm.runInNewContext(script,ctx);
const {capacity,compare,example}=ctx.module.exports,r=compare(example),f=capacity(4,6,75,180);
assert.ok(Math.abs(f.effective_ha_per_hour-1.8)<1e-10);assert.ok(Math.abs(f.required_hours-100)<1e-10);
assert.equal(r.ownership_annual_cost,123400);assert.equal(r.custom_annual_cost,127000);assert.equal(r.equal_cost_hours,464);assert.equal(r.difference_owned_minus_custom,-3600);
assert.equal(compare({...example,annual_hours:800}).ownership_feasible_by_hours,false);
assert.equal(compare({...example,annual_hours:0}).ownership_cost_per_hour,null);
assert.equal(compare({...example,annual_hours:464}).difference_owned_minus_custom,0);
assert.throws(()=>compare({...example,residual_value:400000}));
assert.throws(()=>compare({...example,annual_capital_rate_pct:1001}));
assert.throws(()=>capacity(4,6,0,180));assert.throws(()=>capacity(4,6,101,180));
assert.ok(html.includes("script-src 'sha256-"+crypto.createHash("sha256").update(script,"utf8").digest("base64")+"'"));
assert.ok(html.includes("connect-src 'none'"));assert.ok(html.includes("form-action 'none'"));
assert.ok(!/\b(?:innerHTML|fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
console.log("Machinery: cost comparison, field capacity, crossings, capacity limits and CSP passed.");
console.log("Machinery reference:",JSON.stringify({r,f}));

assert.ok(Math.abs(ctx.module.exports.quoteEquivalent(140,1.8)-252)<1e-10);
assert.throws(()=>ctx.module.exports.quoteEquivalent(140,0));
